# Ctrip Multi-Agent Travel Assistant

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=flat-square&logo=python&logoColor=white)
![LangChain](https://img.shields.io/badge/LangChain-LLM%20Framework-1C3C3C?style=flat-square&logo=langchain&logoColor=white)
![Pinia](https://img.shields.io/badge/Pinia-State%20Manage-FFD859?style=flat-square&logo=pinia&logoColor=white)
![MIT License](https://img.shields.io/badge/License-MIT-brightgreen?style=flat-square)

基于 LangGraph 多智能体架构的携程旅行助手，支持航班查询、酒店预订、租车服务和旅行推荐。

## 项目简介

本项目模拟了一个携程风格的旅行客服系统，采用**多 Agent 协作架构**。主助理负责理解用户意图，并将任务智能分派给四个专业子助理完成。系统集成了联网搜索和 RAG 知识库检索能力，能够提供实时信息和公司政策查询。

## 系统架构

```
用户对话
  │
  ▼
┌─────────────────────────────────────┐
│         Primary Assistant           │
│  (主助理 - 意图识别 & 任务分派)       │
│  工具: 联网搜索 / 航班查询 / 政策检索  │
└──────┬──────┬──────┬──────┬─────────┘
       │      │      │      │
       ▼      ▼      ▼      ▼
   ┌──────┐┌──────┐┌──────┐┌──────┐
   │ 航班  ││ 酒店  ││ 租车  ││ 旅行  │
   │ 助理  ││ 助理  ││ 助理  ││ 推荐  │
   └──────┘└──────┘└──────┘└──────┘
```

### 四个专业子助理

| 子助理 | 功能 | 工具 |
|--------|------|------|
| 航班助理 | 航班查询、改签、取消 | search_flights, update_ticket, cancel_ticket |
| 酒店助理 | 酒店搜索、预订、修改、取消 | search_hotels, book/update/cancel_hotel |
| 租车助理 | 租车搜索、预订、修改、取消 | search_car_rentals, book/update/cancel_car |
| 旅行推荐助理 | 旅行推荐、预订、修改、取消 | search_trip_recommendations, book/update/cancel_excursion |

### 核心设计

- **对话状态栈**：子助理完成任务后自动返回主助理，支持多轮对话上下文切换
- **安全/敏感工具分离**：只读查询直接执行，涉及修改的操作需要用户确认（interrupt_before 机制）
- **容错路由**：子助理无法处理时通过 `CompleteOrEscalate` 自动回退到主助理
- **RAG 知识库**：基于向量检索的公司政策查询（ChromaDB）

## 技术栈

### 后端

- **Python** + **FastAPI** — RESTful API 服务
- **LangGraph** — 多 Agent 编排与状态管理
- **LangChain** — LLM 调用与工具链
- **DeepSeek** — 大语言模型（可替换为 OpenAI / GLM 等）
- **Tavily** — 联网搜索工具
- **ChromaDB** — 向量数据库（RAG 政策检索）
- **SQLite** — 航班/酒店/租车数据存储
- **JWT** — 用户认证

### 前端

- **Vue 3** + **TypeScript**
- **Element Plus** — UI 组件库
- **Pinia** — 状态管理
- **Vue Router** — 路由管理
- **Axios** — HTTP 请求
- **Vite** — 构建工具

## 项目结构

```
├── ctrip_assistant_backend/          # 后端
│   ├── api/                          # API 路由层
│   │   ├── graph_api/                # 对话相关接口
│   │   └── system_mgt/              # 用户管理接口
│   ├── config/                       # 配置（日志、数据库等）
│   ├── db/                           # 数据库层
│   │   └── system_mgt/              # 用户表模型与 DAO
│   ├── graph_chat/                   # 核心：多 Agent 编排
│   │   ├── assistant.py             # 主助理定义
│   │   ├── agent_assistant.py       # 四个子助理定义
│   │   ├── build_child_graph.py     # 子工作流构建
│   │   ├── finally_graph.py         # 最终流程图组装
│   │   ├── state.py                 # 状态定义
│   │   ├── llm_tavily.py           # LLM 和搜索工具初始化
│   │   └── base_data_model.py       # 数据模型（路由工具）
│   ├── tools/                        # 工具函数
│   │   ├── flights_tools.py         # 航班工具
│   │   ├── hotels_tools.py          # 酒店工具
│   │   ├── car_tools.py             # 租车工具
│   │   ├── trip_tools.py            # 旅行推荐工具
│   │   ├── retriever_vector.py      # RAG 向量检索
│   │   └── init_db.py              # 数据库初始化
│   ├── utils/                        # 工具类（JWT、CORS、中间件等）
│   └── main.py                       # 启动入口
│
├── ctrip_assistant_fronted/          # 前端
│   ├── src/
│   │   ├── views/                   # 页面
│   │   ├── components/              # 组件
│   │   ├── stores/                  # Pinia 状态
│   │   ├── router/                  # 路由配置
│   │   └── services/               # API 请求封装
│   └── package.json
│
├── .env.example                      # 环境变量模板
├── .gitignore
└── README.md
```

## 快速开始

### 环境要求

- Python >= 3.10
- Node.js >= 18

### 1. 克隆项目

```bash
git clone https://github.com/gdemoni/agent_ctrip_assistant.git
cd ctrip-multi-agent-assistant
```

### 2. 配置环境变量

```bash
cp .env.example .env
```

编辑 `.env` 文件，填入你的 API Key：

```env
LLM_MODEL=deepseek-chat
LLM_API_KEY=your_deepseek_api_key
LLM_BASE_URL=https://api.deepseek.com/v1
TAVILY_API_KEY=your_tavily_api_key
```

### 3. 启动后端

```bash
cd ctrip_assistant_backend
pip install -r requirements.txt
python main.py
```

后端默认运行在 `http://localhost:8000`

### 4. 启动前端

```bash
cd ctrip_assistant_fronted
npm install
npm run dev
```

前端默认运行在 `http://localhost:5173`

## 环境变量说明

| 变量名 | 说明 | 默认值 |
|--------|------|--------|
| `LLM_MODEL` | LLM 模型名称 | `deepseek-chat` |
| `LLM_API_KEY` | LLM API Key | 无（必填） |
| `LLM_BASE_URL` | LLM API 地址 | `https://api.deepseek.com/v1` |
| `TAVILY_API_KEY` | Tavily 搜索 API Key | 无（必填） |

## 对话流程示例

```
用户: 我想订一张从北京到上海的机票
主助理: [调用 search_flights] → 展示航班信息
用户: 帮我订第一张
主助理: [识别意图 → 分派给航班助理]
航班助理: [调用 book_ticket] → 请用户确认 → 完成预订
用户: 再帮我订个附近的酒店
主助理: [识别意图 → 分派给酒店助理]
酒店助理: [调用 search_hotels] → 展示酒店列表 → 等待选择
```

## License

MIT
