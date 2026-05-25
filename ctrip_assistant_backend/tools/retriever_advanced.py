"""
四合一 RAG 检索器：混合检索 + 父文档映射 + LLM 重排序 + 长上下文重排
依赖：numpy, langchain_community, openai (DeepSeek)
零额外 pip 依赖，BM25 纯 NumPy 实现
"""
import re
import os
from pathlib import Path

from dotenv import load_dotenv
import numpy as np
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_core.tools import tool
from openai import OpenAI

# ============================================================
# 0. 配置
# ============================================================
basic_dir = Path(__file__).resolve().parent.parent

# 加载项目根目录的 .env（与 llm_tavily.py 一致）
env_path = basic_dir.parent / ".env"
load_dotenv(dotenv_path=env_path)

# DeepSeek 客户端（用于重排序）
_llm_client = OpenAI(
    api_key=os.getenv("LLM_API_KEY"),
    base_url=os.getenv("LLM_BASE_URL"),
)

# BGE 嵌入模型（与原来一致）
_embeddings_model = HuggingFaceEmbeddings(
    model_name="BAAI/bge-small-zh-v1.5",
    model_kwargs={"device": "cpu"},
    encode_kwargs={"normalize_embeddings": True},
)

# ============================================================
# 1. 文档预处理：父文档 + 子文档
# ============================================================

def _load_and_chunk():
    """加载 order_faq.md，构建父文档 & 子文档"""
    with open(f'{basic_dir}/order_faq.md', encoding='utf8') as f:
        faq_text = f.read()

    # 父文档：按 ## 切分，每个完整的章节
    parent_docs = [t.strip() for t in re.split(r"\n(?=## )", faq_text) if t.strip()]

    # 子文档：每个章节再按段落切分
    child_docs = []
    child_parent_map = []  # child_index → parent_index

    for parent_id, parent_text in enumerate(parent_docs):
        # 按双换行切段落，保留所属父文档 ID
        paragraphs = [p.strip() for p in parent_text.split("\n\n") if p.strip()]
        for para in paragraphs:
            child_docs.append(para)
            child_parent_map.append(parent_id)

    return parent_docs, child_docs, child_parent_map


_parent_docs, _child_docs, _child_parent_map = _load_and_chunk()


# ============================================================
# 2. 中文分词（零依赖，正则 + 字符级）
# ============================================================

def _tokenize(text: str) -> list[str]:
    """简单中文分词：数字/英文连在一起，中文逐字切"""
    tokens = re.findall(r'[a-zA-Z0-9]+|[\u4e00-\u9fff]|[^\s]', text)
    return tokens


# ============================================================
# 3. BM25 关键词检索（纯 NumPy 实现）
# ============================================================

class BM25Retriever:
    """
    BM25 算法：
    score(d, q) = Σ IDF(t) * (tf*(k1+1)) / (tf + k1*(1-b + b*|d|/avgdl))
    """

    def __init__(self, docs: list[str], k1: float = 1.5, b: float = 0.75):
        self.k1 = k1
        self.b = b
        self.docs = docs

        # 分词
        self._tokenized = [_tokenize(d) for d in docs]
        self._doc_lens = np.array([len(t) for t in self._tokenized])
        self._avgdl = np.mean(self._doc_lens)

        # 构建词表 & IDF
        vocab = {}
        self._doc_freq = {}
        for tokens in self._tokenized:
            seen = set()
            for t in tokens:
                if t not in seen:
                    self._doc_freq[t] = self._doc_freq.get(t, 0) + 1
                    seen.add(t)
                if t not in vocab:
                    vocab[t] = len(vocab)

        self._vocab = vocab
        N = len(docs)

        # 构建词 → 文档频率 的 IDF 向量
        self._idf = np.zeros(len(vocab))
        for word, idx in vocab.items():
            df = self._doc_freq.get(word, 0)
            self._idf[idx] = np.log((N - df + 0.5) / (df + 0.5) + 1.0)

    def search(self, query: str, top_k: int = 15) -> list[tuple[int, float]]:
        """返回 [(doc_index, score), ...]，按分数降序"""
        qt = _tokenize(query)
        scores = np.zeros(len(self.docs))

        for t in qt:
            if t not in self._vocab:
                continue
            idx = self._vocab[t]
            idf = self._idf[idx]

            # 计算每个文档中该词的 TF
            for di, tokens in enumerate(self._tokenized):
                tf = tokens.count(t)
                if tf == 0:
                    continue
                denom = tf + self.k1 * (1 - self.b + self.b * self._doc_lens[di] / self._avgdl)
                scores[di] += idf * (tf * (self.k1 + 1)) / denom

        # Top-K
        top_indices = np.argsort(-scores)[:top_k]
        return [(int(i), float(scores[i])) for i in top_indices if scores[i] > 0]


# 全局 BM25 实例
_bm25 = BM25Retriever(_child_docs)


# ============================================================
# 4. BGE 向量检索
# ============================================================

class VectorRetriever:
    """与原来一致的向量检索器"""

    def __init__(self, docs: list[str]):
        self._docs = docs
        self._vectors = np.array(_embeddings_model.embed_documents(docs))

    def search(self, query: str, top_k: int = 15) -> list[tuple[int, float]]:
        qv = np.array(_embeddings_model.embed_query(query))
        scores = qv @ self._vectors.T
        top_indices = np.argsort(-scores)[:top_k]
        return [(int(i), float(scores[i])) for i in top_indices if scores[i] > 0]


_vector_retriever = VectorRetriever(_child_docs)


# ============================================================
# 5. RRF 混合融合
# ============================================================

def _rrf_fuse(
    bm25_results: list[tuple[int, float]],
    vector_results: list[tuple[int, float]],
    k: int = 60,
    top_k: int = 15,
) -> list[int]:
    """
    RRF 融合公式: score(d) = Σ 1/(k + rank)
    k=60 是经验值
    """
    rrf_scores = {}

    for rank, (doc_id, _) in enumerate(bm25_results):
        rrf_scores[doc_id] = rrf_scores.get(doc_id, 0) + 1.0 / (k + rank + 1)

    for rank, (doc_id, _) in enumerate(vector_results):
        rrf_scores[doc_id] = rrf_scores.get(doc_id, 0) + 1.0 / (k + rank + 1)

    sorted_docs = sorted(rrf_scores.items(), key=lambda x: -x[1])
    return [doc_id for doc_id, _ in sorted_docs[:top_k]]


# ============================================================
# 6. 父文档上下文映射
# ============================================================

def _map_to_parents(child_indices: list[int]) -> list[tuple[int, str]]:
    """
    将子文档索引映射到父文档，去重，返回 [(parent_id, parent_content), ...]
    """
    seen = set()
    result = []
    for ci in child_indices:
        pi = _child_parent_map[ci]
        if pi not in seen:
            seen.add(pi)
            result.append((pi, _parent_docs[pi]))
    return result


# ============================================================
# 7. DeepSeek LLM 重排序
# ============================================================

_RERANK_PROMPT = """你是搜索质量评估专家。请评估以下文档与用户问题的相关性。

用户问题: {query}

文档内容:
{doc}

请只输出一个 1-10 的整数分数，表示该文档对回答用户问题有多大的帮助。
1=完全不相关，10=完全匹配、直接能回答。
只输出数字，不要任何解释。"""


def _llm_rerank(query: str, parent_results: list[tuple[int, str]], top_k: int = 5) -> list[tuple[int, str, float]]:
    """用 DeepSeek 对父文档逐个打分，返回 Top-K"""
    if len(parent_results) <= top_k:
        # 不够 Top-K，直接全返回（附带占位分数）
        return [(pi, pc, 0.0) for pi, pc in parent_results]

    scored = []
    for pi, pc in parent_results:
        # 截断过长文档（节约 token）
        doc_text = pc[:1500]
        try:
            resp = _llm_client.chat.completions.create(
                model=os.getenv("LLM_MODEL", "deepseek-chat"),
                messages=[{"role": "user", "content": _RERANK_PROMPT.format(query=query, doc=doc_text)}],
                temperature=0,
                max_tokens=5,
            )
            raw = resp.choices[0].message.content.strip()
            score = float(re.search(r'\d+', raw).group())
            score = min(max(score, 1), 10)  # 钳到 1-10
        except Exception:
            score = 1.0  # 失败给最低分
        scored.append((pi, pc, score))

    # 按分数降序，取 Top-K
    scored.sort(key=lambda x: -x[2])
    return scored[:top_k]


# ============================================================
# 8. 长上下文重排序
# ============================================================

def _long_context_reorder(ranked: list[tuple[int, str, float]]) -> list[tuple[int, str, float]]:
    """
    解决 Lost in the Middle 问题：
    [最相关, 次相关, ..., 最不相关, ..., 第二相关]
    即首尾放最重要的，中间放次要的
    """
    if len(ranked) <= 2:
        return ranked

    reordered = []
    for i in range(len(ranked)):
        if i % 2 == 0:
            reordered.append(ranked[i // 2])  # 从前面取
        else:
            reordered.append(ranked[-(i // 2 + 1)])  # 从后面取
    return reordered


# ============================================================
# 9. 统一检索入口
# ============================================================

def advanced_retrieve(query: str) -> str:
    """
    四合一检索管线：
      混合检索 → 父文档映射 → DeepSeek 重排序 → 长上下文重排 → 拼接返回
    """
    # ① 混合检索
    bm25_results = _bm25.search(query, top_k=15)
    vector_results = _vector_retriever.search(query, top_k=15)
    fused_indices = _rrf_fuse(bm25_results, vector_results, top_k=15)

    # ② 父文档映射
    parent_results = _map_to_parents(fused_indices)

    # ③ DeepSeek 重排序
    ranked_parents = _llm_rerank(query, parent_results, top_k=5)

    # ④ 长上下文重排序
    final_docs = _long_context_reorder(ranked_parents)

    return "\n\n---\n\n".join([doc for _, doc, _ in final_docs])


# ============================================================
# 10. lookup_policy 工具（接口不变）
# ============================================================

@tool
def lookup_policy(query: str) -> str:
    """查询公司政策，检查某些选项是否允许。
    在进行航班变更或其他'写'操作之前使用此函数。
    
    内部使用混合检索 + LLM重排序，确保返回最相关的政策内容。"""
    return advanced_retrieve(query)


# ============================================================
# 测试
# ============================================================
if __name__ == '__main__':
    test_queries = [
        "怎么才能退票呢？",
        "可以改签吗",
        "行李额度是多少",
    ]
    for q in test_queries:
        print(f"\n{'='*60}")
        print(f"查询: {q}")
        print(f"{'='*60}")
        result = lookup_policy.invoke({"query": q})
        print(result[:500])
        print(f"...(共 {len(result)} 字符)")
