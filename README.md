# 知问 KnowQuery — 企业智能知识库

> **把企业知识装进一个 AI 大脑——上传一次，全员可用，随问随答。**

知问（KnowQuery）是一个面向 B2B 企业的 AI 驱动内部知识库平台。员工通过自然语言对话式搜索，秒级获取企业文档中的准确答案。核心技术栈基于 RAG（检索增强生成），支持私有化部署，中文场景深度优化。

---

## 技术栈概览

| 层级 | 技术选型 | 说明 |
|------|---------|------|
| **后端框架** | FastAPI + Python 3.11 | 高性能异步 Web 框架 |
| **数据库** | PostgreSQL 16 + pgvector | 关系型数据库 + 向量检索扩展 |
| **RAG 引擎** | LangChain 0.3.x | 检索增强生成编排框架 |
| **LLM** | DeepSeek-V3（OpenAI 兼容接口） | 中文优化的语言模型 |
| **Embedding** | BAAI/bge-large-zh-v1.5 | 1024 维中文向量模型（本地加载） |
| **Reranker** | BAAI/bge-reranker-v2-m3 | Cross-Encoder 重排序（本地加载） |
| **前端框架** | React 18 + TypeScript | 组件化 UI 开发 |
| **构建工具** | Vite 5 | 快速开发与构建 |
| **UI 组件库** | Ant Design 5 | 企业级设计语言 |
| **反向代理** | Nginx | 路由、SSL 终止、负载均衡 |
| **容器化** | Docker / Docker Compose | 一键部署 |

---

## 项目结构

```
企业知识库/
├── docker-compose.yml          # Docker 编排（4 个服务）
├── nginx.conf                   # Nginx 反向代理配置
├── .env.example                 # 环境变量模板
├── .env                         # 环境变量（已忽略，请自行创建）
├── README.md                    # 本文件
├── prd.md                       # 产品需求文档
├── planner.md                   # 研发排期计划
│
├── backend/                     # 后端服务（FastAPI）
│   ├── Dockerfile               # 后端 Docker 镜像构建
│   ├── requirements.txt         # Python 依赖清单
│   ├── app/
│   │   ├── main.py              # 应用入口（FastAPI 实例）
│   │   ├── config.py            # 配置管理（Pydantic Settings）
│   │   ├── api/                 # API 路由层
│   │   │   ├── router_v1.py     # v1 路由注册
│   │   │   ├── auth.py          # 认证接口
│   │   │   ├── chat.py          # 对话接口（SSE 流式）
│   │   │   ├── documents.py     # 文档管理接口
│   │   │   ├── search.py        # 搜索接口
│   │   │   └── deps.py          # 依赖注入
│   │   ├── core/                # 核心模块
│   │   │   ├── auth.py          # JWT 鉴权逻辑
│   │   │   ├── exceptions.py    # 自定义异常
│   │   │   └── permissions.py   # 权限检查
│   │   ├── db/                  # 数据库层
│   │   │   ├── base.py          # 声明基类
│   │   │   └── session.py       # 异步 Session 管理
│   │   ├── models/              # SQLAlchemy 数据模型
│   │   │   ├── user.py          # 用户模型
│   │   │   ├── document.py      # 文档模型
│   │   │   ├── chunk.py         # 文档块模型
│   │   │   └── chat.py          # 对话模型
│   │   ├── schemas/             # Pydantic Schema
│   │   ├── services/            # 业务逻辑层
│   │   │   ├── document_service.py
│   │   │   ├── chat_service.py
│   │   │   └── indexing_service.py
│   │   └── rag/                 # RAG 核心引擎
│   │       ├── chunker.py       # 文档分块器
│   │       ├── embedder.py      # 向量化模块
│   │       ├── retriever.py     # 混合检索器（向量 + BM25 + RRF）
│   │       ├── reranker.py      # Cross-Encoder 重排序
│   │       ├── hyde.py          # 假设文档检索
│   │       ├── query_rewriter.py# 查询改写
│   │       └── generator.py     # LLM 回答生成
│   └── tests/                   # 单元测试
│       ├── __init__.py
│       ├── test_chunker.py      # 分块器测试
│       └── test_retriever.py    # 检索器测试（Mock）
│
└── frontend/                    # 前端服务（React + Vite）
    ├── Dockerfile               # 前端 Docker 镜像构建
    ├── package.json             # 依赖与脚本
    ├── vite.config.ts           # Vite 配置（含 API 代理）
    ├── tsconfig.json            # TypeScript 配置
    ├── index.html               # HTML 入口
    └── src/
        ├── main.tsx             # 应用入口
        ├── App.tsx              # 路由配置
        ├── api/client.ts        # Axios API 客户端
        ├── hooks/               # 自定义 Hooks
        │   ├── useAuth.ts
        │   └── useChat.ts
        ├── routes/              # 页面组件
        │   ├── LoginPage.tsx
        │   ├── RegisterPage.tsx
        │   ├── ChatPage.tsx
        │   ├── KnowledgePage.tsx
        │   ├── UploadPage.tsx
        │   ├── SearchPage.tsx
        │   └── SettingsPage.tsx
        ├── components/          # 通用组件
        │   └── Layout.tsx
        └── styles/              # 样式文件
            └── globals.css
```

---

## 快速启动（Docker Compose）

确保已安装 Docker 和 Docker Compose v2（推荐 Docker Desktop 或 Docker Engine 24+）。

### 1. 克隆项目

```bash
git clone <仓库地址> 企业知识库
cd 企业知识库
```

### 2. 配置环境变量

```bash
cp .env.example .env
# 编辑 .env，填写 DEEPSEEK_API_KEY 和 JWT_SECRET
```

### 3. 启动所有服务

```bash
docker compose up -d
```

首次启动会自动下载模型文件（bge-large-zh-v1.5 约 1.3GB，bge-reranker-v2-m3 约 2.2GB），请耐心等待。

### 4. 访问服务

| 服务 | 地址 | 说明 |
|------|------|------|
| **统一入口** | http://localhost | Nginx 反向代理，自动路由 |
| **前端页面** | http://localhost:3000 | 直接访问前端 |
| **API 文档** | http://localhost/api/docs | Swagger UI |
| **API 文档（备选）** | http://localhost/api/redoc | ReDoc |
| **健康检查** | http://localhost/api/health | 后端健康状态 |

### 5. 查看日志

```bash
docker compose logs -f
```

### 6. 停止服务

```bash
docker compose down
# 如需同时删除数据卷（清空数据库）
docker compose down -v
```

---

## 开发指南

### 前提条件

- Python 3.11+
- Node.js 20+
- PostgreSQL 16 + pgvector 扩展
- Docker（可选，用于容器化开发）

### 后端开发

```bash
cd backend

# 创建虚拟环境
python -m venv .venv
source .venv/bin/activate  # Linux/Mac
# 或 .venv\Scripts\activate  # Windows

# 安装依赖
pip install -r requirements.txt

# 配置环境变量
cp ../.env.example .env
# 修改 .env 中的 DATABASE_URL 为本地 PostgreSQL 地址

# 启动开发服务器（热重载）
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### 前端开发

```bash
cd frontend

# 安装依赖
npm install

# 启动开发服务器（默认端口 5173，API 自动代理到 8000）
npm run dev
```

### 运行测试

```bash
cd backend
python -m pytest tests/ -v
```

---

## 环境变量说明

| 变量名 | 必填 | 默认值 | 说明 |
|--------|------|--------|------|
| `DATABASE_URL` | ✅ | `postgresql+asyncpg://kb_user:password@postgres:5432/kb` | PostgreSQL 连接串 |
| `POSTGRES_PASSWORD` | ✅ | `password` | PostgreSQL 密码 |
| `DEEPSEEK_API_KEY` | ✅ | — | DeepSeek API Key |
| `DEEPSEEK_API_BASE` | ❌ | `https://api.deepseek.com/v1` | LLM API 地址 |
| `JWT_SECRET` | ✅ | — | JWT 签名密钥（`openssl rand -hex 32`） |
| `EMBEDDING_MODEL` | ❌ | `BAAI/bge-large-zh-v1.5` | Embedding 模型名称 |
| `RERANKER_MODEL` | ❌ | `BAAI/bge-reranker-v2-m3` | Reranker 模型名称 |
| `LANGCHAIN_TRACING_V2` | ❌ | `false` | 是否启用 LangSmith 追踪 |
| `LANGCHAIN_API_KEY` | ❌ | — | LangSmith API Key |
| `LOG_LEVEL` | ❌ | `INFO` | 日志级别（DEBUG/INFO/WARNING/ERROR） |

---

## 核心功能

- **📄 文档上传与解析**：支持 PDF、Word、Markdown、TXT 格式，自动提取文本和元数据
- **🧩 智能分块**：标题感知分块 + 固定大小重叠分块，自适应文档类型
- **🔍 混合检索**：向量语义检索 + BM25 关键词检索 + RRF 融合排序
- **🎯 Reranker 重排**：Cross-Encoder 对初筛结果精排，准确率 90%+
- **💬 对话式问答**：基于 RAG 的多轮对话，流式输出，来源引用
- **🔐 用户认证**：JWT Token 鉴权，密码 bcrypt 加密存储
- **📊 文档管理**：上传记录、索引状态、删除管理

---

## 许可证

本项目仅供内部使用。详细许可条款请咨询项目负责人。
