# 使用AI大模型

import os
from pathlib import Path

from dotenv import load_dotenv
from langchain_community.tools import TavilySearchResults
from langchain_openai import ChatOpenAI

# 加载 .env 文件（项目根目录）
env_path = Path(__file__).resolve().parent.parent.parent / ".env"
load_dotenv(dotenv_path=env_path)

llm = ChatOpenAI(
    temperature=0,
    model=os.getenv("LLM_MODEL", "deepseek-chat"),
    api_key=os.getenv("LLM_API_KEY"),
    base_url=os.getenv("LLM_BASE_URL", "https://api.deepseek.com/v1"),
)

# 初始化搜索工具，限制结果数量为1
os.environ["TAVILY_API_KEY"] = os.getenv("TAVILY_API_KEY", "")
tavily_tool = TavilySearchResults(max_results=1)