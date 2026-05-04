# 企业知识库 — 技术规划与实施路线

> 版本：v1.0  
> 交付对象：互联网产品经理  
> 目标：基于 RAG 的企业内部知识库系统，知识检索准确率 >= 90%  
> 关键词：RAG / LLM / 向量检索 / 混合检索 / Reranker / HyDE

---

## 1. 项目目标

| 维度 | 目标 |
|------|------|
| 核心能力 | 基于 RAG 的企业知识问答，用户上传文档，系统自动理解、索引、检索并生成回答 |
| 准确率 | 端到端检索准确率 >= 90%（以 top-5 recall + answer faithfulness 综合衡量） |
| 文档支持 | PDF、Word、Excel、Markdown、TXT、HTML、代码片段 |
| 用户规模 | 初期 100~500 人，目标支持 5000+ 并发查询 |
| 部署方式 | 支持私有化部署（企业数据不外传） |
| 扩展性 | 模块化设计，可接入多数据源、多 LLM 后端 |

---

## 2. 需求拆解（P0 / P1 / P2）

### P0 — MVP 必须交付

| 需求 | 说明 |
|------|------|
| 文档上传与解析 | 支持 PDF / Word / Markdown / TXT 上传，自动文本提取 |
| 文档分块（Chunking） | 智能分块策略，保留段落/标题上下文 |
| 向量化 + 存储 | Embedding 模型文本向量化，写入向量数据库 |
| 语义检索 | 基于向量的相似度搜索，返回 Top-K 相关文档块 |
| LLM 生成回答 | 基于检索结果 + Prompt 生成自然语言回答 |
| 基础 Web UI | 上传页面 + 对话页面 |
| 用户认证 | 邮箱/SSO 登录，权限控制 |

### P1 — 核心体验增强（上线后 2 周内）

| 需求 | 说明 |
|------|------|
| 混合检索（Hybrid Search） | 向量检索 + BM25 关键词检索 + 权重融合 |
| Reranker 重排序 | 交叉编码器（Cross-Encoder）对初筛结果重排，提升准确率 |
| 查询改写（Query Rewriting） | 将用户 query 改写为更匹配知识库的表述 |
| HyDE 假设文档检索 | 先生成假设答案，再用假设答案做检索 |
| 文档管理后台 | 查看、删除、重新索引文档 |
| 数据源连接器 | 接入 Confluence / Notion / SharePoint / GitLab Wiki |

### P2 — 企业级能力（持续迭代）

| 需求 | 说明 |
|------|------|
| 多模态支持 | 图片 OCR、表格结构化提取 |
| 增量更新 | 文档变更后只重新索引变更部分 |
| 用户反馈回路 | 用户点击"有用/无用"，数据回传用于评估 |
| 多租户 | 不同部门/团队数据隔离 |
| 审计日志 | 记录所有 query 和回答 |
| 性能仪表盘 | 检索耗时、准确率监控、Token 用量统计 |

---

## 3. 技术选型

### 3.1 总体架构

```
[用户] → [Nginx] → [FastAPI 后端] → [向量数据库] → [Reranker] → [LLM]
                     ↓
              [PostgreSQL] (元数据 + 用户 + 缓存)
```

### 3.2 选型清单

| 模块 | 选型 | 版本建议 |
|------|------|----------|
| **前端框架** | React + Vite + Ant Design / Shadcn UI | React 18+ / Vite 5+ |
| **后端框架** | FastAPI (Python) | FastAPI 0.110+ |
| **主要语言** | Python 3.11+ | 3.11~3.12 |
| **关系数据库** | PostgreSQL 16 + pgvector | 自托管 / RDS |
| **向量数据库** | pgvector（PostgreSQL 插件） | 初期足矣，后期可切 Milvus |
| **Embedding 模型** | BAAI/bge-large-zh-v1.5 (1024d) 或 text-embedding-3-small | 国产首选 bge |
| **Reranker 模型** | BAAI/bge-reranker-v2-m3 | 交叉编码器重排 |
| **LLM** | DeepSeek-V3 / Qwen2.5-72B / GPT-4o-mini | 企业私有可部署本地 |
| **RAG 框架** | **LangChain 编排层（0.3.x）** + 自建核心 Chunker/Reranker/HyDE/QueryRewriter | 见 4.1 节 |
| **任务编排** | 自建轻量 pipeline / Prefect (可选) | — |
| **部署** | Docker Compose + GitHub Actions | — |
| **前端部署** | Nginx + Docker | — |
| **OCR** | PaddleOCR / Surya | 表格+图片 |

### 3.3 备选方案对照

| 场景 | 方案 A（推荐） | 方案 B | 方案 C |
|------|----------------|--------|--------|
| 向量数据库 | pgvector | Milvus | Qdrant |
| LLM | DeepSeek-V3 (API) | Qwen2.5-72B (本地) | GPT-4o-mini (API) |
| 前端 | React + Vite | Next.js | Vue 3 + Nuxt |
| 部署 | Docker Compose | Kubernetes | AWS ECS |
|

### 3.4 各选型详细理由

#### 前端框架：React + Vite + Ant Design

**选择理由：**
- React 生态最为成熟，企业级组件库（Ant Design）的 Table、Form、Upload 组件直接覆盖本项目 80% 的 UI 需求。
- Vite 开发体验优于 Webpack：HMR 毫秒级热更新，构建速度快 10x+，TypeScript 开箱即用。
- Ant Design 对企业级中后台场景覆盖全面（数据表格、复杂表单、文件上传、权限管理），相比 Shadcn UI 更适合本项目场景。
- 团队 React 经验占优，招聘市场供给充足。

**为什么不选 Next.js：** 本项目是纯中后台 SPA 形态，SSR/SSG 完全不需要。Next.js 引入 Node.js 服务端增加了部署复杂度（需维护 Node.js 运行时），而收益为零。Vite + React Router 即可满足所有路由需求，构建产物直接由 Nginx 托管，运维更简单。

**为什么不选 Vue 3 + Nuxt：** Vue 在企业级市场同样成熟，但 AI/LLM 工具链生态中 React 的第三方库支持更丰富（如 Vercel AI SDK 的 React 版本先行）。功能上 Vue 与 React 无本质差异，选型基于团队技术栈一致性与招聘市场供给。

---

#### 后端框架：FastAPI (Python)

**选择理由：**
- Python 生态在 AI/LLM/NLP 领域无可替代。Embedding 模型（Sentence-Transformers）、Reranker 模型、LLM SDK（OpenAI-compatible）的 Python SDK 最为成熟，一行代码即可加载 bge 系列模型。
- FastAPI 原生异步支持，基于 Starlette + Uvicorn 的 async worker 模型在 I/O 密集型场景（数据库查询、LLM 调用、文件解析）下性能接近 Go 的 80%，而开发效率是 Go 的 3x 以上。
- Pydantic v2 + 自动 OpenAPI 文档，前后端联调效率提升 30%+，类型安全在 CI 阶段即可拦截大量生产级错误。
- 招聘市场：Python + FastAPI 是后端开发核心技能，候选人池远大于 Go/Rust 后端。

**为什么不选 Flask：** Flask 是同步框架，高并发场景需额外配置 async worker（Quart / gevent），且缺乏 Pydantic 原生集成，类型校验需手动实现——这在多人协作的 RAG pipeline 项目中是显著的维护成本。

**为什么不选 Django：** 过于厚重。Django ORM 对 pgvector 的向量查询支持不如 SQLAlchemy 灵活，且 Django 的「有电池」哲学（Admin、Forms、Templates）在本项目中大部分用不上，反而增加了框架耦合度。

**为什么不选 Go / Rust：** AI/LLM 生态的 Go/Rust 库远不如 Python 成熟。如果后续发现性能瓶颈，可将 RAG 核心用 Rust（PyO3）重写为 Python 扩展模块，无需整体重构。

---

#### 数据库：PostgreSQL 16 + pgvector

**选择理由：**
- 一套数据库同时管理业务数据（用户、文档、元数据、会话）和向量数据，零额外运维成本，避免跨数据库事务一致性问题。
- pgvector 已纳入 PostgreSQL 核心扩展生态，社区活跃，版本迭代快。HNSW + IVFFlat 索引在 100 万级向量上的 P99 延迟 < 50ms。
- SQL 级过滤能力：可同时按部门、文档类型、时间范围 + 向量相似度做混合过滤查询（`WHERE department='engineering' ORDER BY embedding <=> query_vec LIMIT 10`），独立向量数据库很难实现这种灵活组合。
- 企业 IT 团队普遍有 PostgreSQL 运维经验，引入新的状态系统（如 Milvus / Qdrant）意味着新增一套需 7x24 维护的分布式基础设施。

**为什么不选 MySQL + 向量方案：** MySQL 的向量支持依赖第三方插件（如 heatwave），远不如 pgvector 成熟。PostgreSQL 在向量检索领域已是事实标准。

---

#### Embedding 模型：BAAI/bge-large-zh-v1.5

**选择理由：**
- C-MTEB 中文排行榜长期 Top 3，1024 维度在检索精度与存储成本之间取得最佳平衡。
- 完全开源（MIT License），本地 GPU 部署，企业数据无需外传——这是金融/医疗等行业的合规刚需。
- 相比 text-embedding-3-small：自部署边际成本趋近于零，月均 100 万次 Embedding 调用零费用；API 方案需 $0.02/1k tokens，月费约 $200。
- 相比 multilingual-e5-large：中文场景精度更高；512 维度也适合作为轻量备选，但 1024 维度在检索 recall 上优势显著。
- 相比 M3E（moka-ai/m3e-base）：MTEB 中文得分高 3-5 分，在企业级知识检索场景中差距足以影响准确率达标。

---

#### Reranker 模型：BAAI/bge-reranker-v2-m3

**选择理由：**
- Cross-Encoder 架构的 Reranker 是达成 90%+ 准确率最关键的单一优化措施。纯向量检索通常准确率在 75-85%，加入 Reranker 后可提升至 88-93%。
- bge-reranker-v2-m3 支持多语言，中英文混合查询无需切换模型。与同系列的 bge-large-zh-v1.5 Embedding 模型在评分分布上天然一致。
- 本地部署，单张 T4 GPU 上对 Top-20 结果重排总延迟约 600ms，在端到端 P95 < 5s 的目标范围内。
- 对比 Cohere Rerank v3：Cohere 为 API 调用，数据需出境且按量计费（月均 $50-200 额外成本）；自部署方案零运营成本且数据不跨境。

---

#### LLM：DeepSeek-V3（主力 API）+ Qwen2.5-72B（本地部署备选）

**选择理由：**
- 中文能力：DeepSeek-V3 在 SuperCLUE、C-Eval、CMMLU 等中文权威评测中得分与 GPT-4o 持平或超越，但价格仅为 GPT-4o 的约 1/10（输入 $0.27 vs $2.50/M tokens）。
- 月费估算（1000 万 tokens）：DeepSeek 约 $270 vs GPT-4o 约 $2,500。对企业财务而言这是不需要犹豫的成本差距。
- 本地部署选项：Qwen2.5-72B 完全开源（Apache 2.0），可部署于企业内网 GPU 集群，适合金融、军工等高合规行业。
- 供应商锁定规避：通过统一 OpenAI API 接口封装，DeepSeek / Qwen / GPT 三者可在代码层面无感切换，一行配置变更即可完成 LLM 后端切换。
- GPT-4o-mini 作为兜底降级方案：当主力 LLM 不可用或查询量突增时，以 $0.15/M tokens 的价格作为降级预案。

---

#### RAG 框架：LangChain 编排层 + 自建核心组件

**选择理由（详见 4.1 节）：**
- LangChain 提供 700+ 企业数据源集成（Confluence、Notion、SharePoint、PDF、Word...）和 LangSmith 生产可观测性—这些自建成本 > 2 人月。
- 核心 RAG 组件（Chunk 策略、Reranker 逻辑、Prompt 模板、HyDE/Query Rewriting）自建，这些是企业知识库差异化竞争力的核心，框架不应触碰。
- 锁定 `langchain==0.3.x` 版本，核心逻辑通过 `BaseRetriever` / Runnable 封装，框架可替换，核心逻辑不动。

---

#### 部署：Docker Compose + GitHub Actions

**选择理由：**
- Docker Compose 单机部署即可支撑 500 用户并发，无需引入 Kubernetes 复杂编排。一台 4C8G 服务器就可运行全部组件。
- GitHub Actions 零费用，CI/CD 配置简单，社区 Action 生态丰富，与项目仓库天然集成。
- 生产环境与开发环境配置一致（Docker Compose 保证），减少「我本地没问题」的联调问题。
- 对比 Kubernetes：K8s 需要 3+ 节点集群 + 专业 DevOps 人力，在 MVP 阶段是过度投资。当用户量 > 2000 / 需要多区域部署时再评估迁移。

---

## 4. AI / RAG 判断
### 4.1 是否需要 LangChain / LlamaIndex？

**结论：采用 LangChain 作为编排层，自建核心 RAG 组件。LlamaIndex 不采用。**

| 维度 | 判断 | 理由 |
|------|------|------|
| LangChain 编排层 | ✅ 采用 | 700+ 企业数据源集成（Confluence/Notion/SharePoint）、LangSmith 可观测性、团队招聘友好 |
| 核心 RAG 组件 | ✅ 自建 | Chunker、Reranker、HyDE、Query Rewriter 是企业知识库的差异化竞争力，框架抽象层不应触碰这些 |
| LlamaIndex | ❌ 不采用 | 偏向文档索引场景，Index 抽象（VectorIndex / SummaryIndex）在企业知识库中大部分用不上，社区碎片化 |

**我方策略**：LangChain（编排层）+ 自建核心（差异化组件），具体为：

```
✅ LangChain 负责：Document Loader、Chat Model 抽象、LCEL 管线、LangSmith 追踪、Retriever 接口
🏗️ 自建负责：Chunker（分块策略）、Reranker 集成、Prompt 模板、HyDE / Query Rewriting

       doc → [LangChain Loader] → [EnterpriseChunker] → [Embedder] → [pgvector]
                        ↓
query → [QueryRewriter] → [Embedder] → [MixedRetriever] → [Reranker] → [LLM] → answer
        ↑ 自建           ↑ LangChain     ↑ 自建              ↑ 自建       ↑ LangChain
```

**版本策略**：锁定 `langchain==0.3.x`，核心 RAG 逻辑通过 `BaseRetriever` 子类 / 自定义 Runnable 封装，框架层变动不影响业务代码。框架可替换，核心逻辑不动。

### 4.2 是否需要向量数据库？

**结论：是，必须。** 选择 pgvector（初期）或 Milvus（后期）。

- pgvector 优势：零额外运维，复用 PostgreSQL，支持 SQL 级过滤
- 当向量数量 > 100 万时，考虑迁移至 Milvus 以获得更高性能

### 4.3 是否需要多 Agent？

**结论：初期不需要。** 企业知识库本质是单一 RAG 流水线。多 Agent（如多个子检索器 + 规划器）复杂度过高，建议在 v2 用户量 > 5000 时再引入。

### 4.4 是否需要 RAG 评估框架？

**结论：需要。** 推荐 RAGAS（开源），用于自动化评估：

- Context Precision / Recall
- Answer Relevancy
- Faithfulness
- 自定义评估 pipeline

---

## 5. 选型理由 — 逐模块深度分析

### 5.1 前端模块

| 方案 | 类型 | 优点 | 缺点 |
|------|------|------|------|
| **React + Vite + Ant Design** | SPA 框架 | 生态最大、组件最全、开发体验优秀 | SSR 不支持（无需） |
| Next.js | React SSR 框架 | SSR/SSG 开箱即用、SEO 好 | 部署复杂、本项目不需要 SSR |
| Vue 3 + Nuxt + Element Plus | SPA/SSR 框架 | 中文文档好、上手快 | AI 生态 SDK 支持不如 React |

**推荐方案**：React + Vite + Ant Design

**决策原因**：
1. React 生态在中后台领域无可争议——Ant Design 的 Table、Form、Upload 组件直接覆盖本项目 80% 的 UI 需求。
2. Vite 的 HMR 速度比 Webpack 快 10x，团队迭代效率提升显著。
3. 本项目是纯中后台工具，SEO 和 SSR 完全不重要，Next.js 的核心能力没有用武之地。
4. Ant Design 的 ProComponents（ProTable、ProLayout）可进一步加速企业级页面开发。

---

### 5.2 后端模块

| 方案 | 类型 | 优点 | 缺点 |
|------|------|------|------|
| **FastAPI (Python)** | 异步 Web 框架 | 原生异步、Pydantic 校验、OpenAPI 自动生成 | Python 性能上限低于 Go/Rust |
| Flask (Python) | 同步 Web 框架 | 轻量灵活、学习成本低 | 需 async 胶水代码、类型校验手动 |
| Django (Python) | 全栈 Web 框架 | ORM 强大、Admin 后台 | 对 pgvector 支持不灵活、框架过重 |
| Gin / Fiber (Go) | 高性能框架 | 性能极佳 | AI 生态库缺失、需大量自研 |

**推荐方案**：FastAPI (Python 3.11+)

**决策原因**：
1. **生态锁定**：RAG 核心的 Embedding、Reranker、LLM SDK 全部是 Python 一等公民。用 Go/Node.js 实现 RAG 等于放弃 AI 生态。
2. **异步性能**：FastAPI + Uvicorn 的 async worker 在 I/O 密集型场景（DB 查询、LLM 调用）下性能接近 Go 的 80%，而开发效率是 Go 的 3x+。
3. **类型安全**：Pydantic v2 + mypy strict 模式在 CI 阶段即可拦截大量类型错误，多人协作时尤为重要。
4. **可测试**：FastAPI TestClient 基于 httpx，异步测试开箱即用。

---

### 5.3 数据库模块（PostgreSQL）

| 方案 | 优点 | 缺点 |
|------|------|------|
| **PostgreSQL 16 + pgvector** | 一套数据库管所有、SQL 级过滤、事务 ACID、运维极简 | 千万级向量后性能下降 |
| MySQL 8 + 向量插件 | 社区大、云服务便宜 | 向量支持不如 pgvector 成熟 |
| SQLite + vector 方案 | 零运维、适合本地 | 并发写入差、不适用于多用户 |

**推荐方案**：PostgreSQL 16 + pgvector

**决策原因**：
1. **统一存储**：用户、文档、元数据、向量在同一数据库，避免跨数据库事务一致性问题。
2. **混合查询**：SQL 层面可同时做 `WHERE department='engineering' ORDER BY embedding <=> query_vec LIMIT 10`，独立向量数据库很难实现。
3. **企业友好**：IT 团队普遍有 PostgreSQL 运维经验。引入独立向量数据库意味着新增一套需 7x24 维护的状态系统。
4. **成熟度**：pgvector 已获大规模验证（Notion AI、Supabase 等），HNSW 索引在 100 万级向量上 P99 < 50ms。

---

### 5.4 向量库模块

| 方案 | 类型 | 优点 | 缺点 |
|------|------|------|------|
| **pgvector** | PostgreSQL 插件 | 零额外运维、SQL 过滤、事务 ACID | 单表 1000 万+ 性能下降 |
| Milvus | 独立向量数据库 | 分布式、10 亿级、GPU 加速 | 运维复杂（etcd+MinIO+Pulsar）、部署资源高 |
| Qdrant | 独立向量数据库 | Rust 实现、性能好、Docker 部署简单 | 社区较小、企业特性不如 Milvus |
| Pinecone | 托管向量数据库 | 全托管、零运维 | 数据出域、国内访问延迟、供应商锁定 |

**推荐方案**：pgvector（初期）→ Milvus（后期扩容）

**决策原因**：
1. **初期（0-50 万向量）**：pgvector 零额外成本，与业务库共用 PostgreSQL，开发/运维复杂度最低。
2. **中期（50 万-500 万向量）**：pgvector + HNSW 索引 + 分区表仍可支撑，必要时增加只读副本。
3. **后期（>500 万向量）**：迁移至 Milvus 或 Qdrant。此时业务已验证，团队有能力运维分布式系统。
4. **为什么不一开始用 Milvus**：Milvus 依赖 etcd + MinIO + Pulsar 三个外部组件，生产部署至少 4 个节点——MVP 阶段引入此复杂度是严重的反模式。

---

### 5.5 Embedding 模型

| 方案 | 维度 | 语言 | MTEB 中文 | 部署 | 成本 |
|------|------|------|-----------|------|------|
| **bge-large-zh-v1.5** | 1024 | 中文 | Top 3 | 本地 GPU/CPU | 免费开源 |
| bge-base-zh-v1.5 | 768 | 中文 | Top 5 | 本地 GPU/CPU | 免费开源 |
| text-embedding-3-small | 1536 | 多语言 | Top 10 | API 调用 | $0.02/1k tokens |
| text-embedding-3-large | 3072 | 多语言 | Top 3 | API 调用 | $0.13/1k tokens |
| M3E (moka-ai/m3e-base) | 768 | 中文 | Top 15 | 本地 | 免费开源 |
| multilingual-e5-large | 1024 | 多语言 | Top 5 | 本地 GPU | 免费开源 |

**推荐方案**：bge-large-zh-v1.5（本地部署主力）

**决策原因**：
1. **中文场景 SOTA**：C-MTEB 检索任务得分显著优于 M3E 和 text-embedding-3-small。
2. **数据安全**：本地部署，文档向量化无需出域，满足企业合规刚需。
3. **成本**：自部署边际成本趋近于零（GPU 一次性投入）；API 方案月均 100 万次查询约 $200/月。
4. **维度权衡**：1024 维在精度和存储/查询性能间取得最佳平衡。1536 维精度更高但存储和查询成本增加 50%。
5. **备选策略**：多语言场景切换到 multilingual-e5-large；SaaS 场景切换到 text-embedding-3-small。

---

### 5.6 Reranker 模型

| 方案 | 架构 | 语言 | 部署 | 延迟 |
|------|------|------|------|------|
| **bge-reranker-v2-m3** | Cross-Encoder | 多语言 | 本地 GPU | ~30ms/对 |
| bge-reranker-v2-gemma | Cross-Encoder | 多语言 | 本地 GPU | ~50ms/对 |
| Cohere Rerank v3 | API | 多语言 | API 调用 | ~200ms（+网络） |
| Jina Reranker v2 | API | 多语言 | API 调用 | ~150ms（+网络） |

**推荐方案**：bge-reranker-v2-m3

**决策原因**：
1. **准确率提升最关键的一环**：纯向量检索准确率通常 75-85%；加入 Reranker 后可提升至 88-93%。Reranker 是达成 90%+ 目标的必要条件。
2. **BAAI 生态一致**：与 bge-large-zh-v1.5 Embedding 模型同属 BAAI bge 系列，评分分布天然一致，端到端效果经过训练优化。
3. **本地部署 vs API**：Cohere/Jina Reranker API：(a) 数据需出境，不合规；(b) 每次查询增加 100-300ms 网络延迟；(c) 按量付费月均 $50-200 额外成本。
4. **性能**：单张 T4 GPU 对 Top-20 结果重排总延迟约 600ms，在端到端 P95 < 5s 目标内。

---

### 5.7 LLM 模块

| 方案 | 部署 | 中文能力 | 价格（输入/M tokens） | 上下文 | 开源 |
|------|------|----------|----------------------|--------|------|
| **DeepSeek-V3 (API)** | API | ⭐⭐⭐⭐⭐ | $0.27 | 128K | ✗ |
| **Qwen2.5-72B (本地)** | 本地 | ⭐⭐⭐⭐⭐ | $0（硬件折旧） | 128K | ✓ |
| GPT-4o (API) | API | ⭐⭐⭐⭐ | $2.50 | 128K | ✗ |
| GPT-4o-mini (API) | API | ⭐⭐⭐⭐ | $0.15 | 128K | ✗ |
| Claude 3.5 Sonnet (API) | API | ⭐⭐⭐ | $3.00 | 200K | ✗ |
| Llama 3.1-70B (本地) | 本地 | ⭐⭐⭐ | $0（硬件折旧） | 128K | ✓ |
| Yi-Lightning (API) | API | ⭐⭐⭐⭐⭐ | $0.14 | 16K | ✗ |

**推荐方案**：DeepSeek-V3（主力 API）+ Qwen2.5-72B（本地部署备选）

**决策原因**：
1. **中文能力 — DeepSeek-V3 是最优选**：在 SuperCLUE、C-Eval、CMMLU 等中文权威评测中，DeepSeek-V3 综合得分与 GPT-4o 持平甚至超越，但价格仅为 GPT-4o 的约 1/10（输入 $0.27 vs $2.50/M tokens）。每月 1000 万 tokens 场景下，DeepSeek 约 $270 vs GPT-4o 约 $2,500。
2. **本地部署 — Qwen2.5-72B**：对于金融、医疗、军工等高合规行业，Qwen2.5-72B 完全开源（Apache 2.0），可部署于企业内网 GPU 集群。每台 A100-80G 可支撑 5-10 并发查询。
3. **兜底降级 — GPT-4o-mini**：当 DeepSeek API 不可用或查询量突增时，GPT-4o-mini 以 $0.15/M tokens 的价格作为降级预案。
4. **供应商锁定规避**：通过统一 OpenAI API 接口封装，三者可在代码层面无感切换，一行配置即可切换 LLM 后端。
5. **为什么不选 Claude**：中文能力明显弱于 DeepSeek/Qwen，价格更高（$3.00/M tokens）。但其 200K 上下文在处理超长文档时有独特优势，可作为 >10 万 tokens 文档的补充方案。

---

### 5.8 RAG 框架模块

| 方案 | 企业适用性 | 集成生态 | 调试难度 | 定制灵活性 | 维护成本 |
|------|-----------|----------|----------|-----------|---------|
| **LangChain + 自建核心（推荐）** | ✅ 企业级 | ✅ 700+ 集成，企业数据源覆盖广 | ⚠️ 中等（LCEL 可调试） | ✅ 核心组件自建，框架只做编排 | ⚠️ 需跟进版本升级 |
| 纯自建核心 | ⚠️ 需大量自研 Connector | ❌ 需自建文档解析/存储接入 | ✅ 低 | ✅ 完全掌控 | ⚠️ 长期维护成本高 |
| LangChain（全框架依赖） | ⚠️ 快速原型 | ✅ 700+ 集成 | ❌ 抽象层深 | ❌ 定制受限 | ⚠️ 版本断裂风险 |
| LlamaIndex | ⚠️ 文档索引场景 | ✅ 数据源集成好 | ❌ 中等 | ⚠️ Index 抽象限制 | ⚠️ 社区碎片化 |

**推荐方案**：LangChain 做编排层 + 自建核心组件（差异化部分自研）

**决策原因（修正版，基于企业级项目实际考量）：**

1. **企业级项目需要 700+ 集成开箱即用** — LangChain 的 Document Loader 覆盖 Confluence、Notion、SharePoint、OneDrive、Google Drive、Slack 等常见企业数据源。纯自建需要为每种数据源写 Connector（每个至少 2-3 天），成本远超使用框架。

2. **LangSmith 解决企业可观测性需求** — 生产环境需要：调用链路追踪、Token 用量监控、响应延迟分析、bad case 回放。自建这套可观测性基础设施的工程投入 > 2 人月。

3. **团队协作的现实** — 新工程师加入时大概率已了解 LangChain 基础，学习曲线短。纯自建框架需要全员学习内部 DSL，文档维护不当即成部落知识风险。

4. **正确的使用姿势：框架做框架该做的事，核心差异自建** — 
   - ✅ 用 LangChain 的：**Document Loader**（多数据源接入）、**LCEL**（声明式管线）、**Callbacks / LangSmith**（追踪）、**Chat Model 抽象**（统一多 LLM）、**Retriever 接口抽象**
   - 🏗️ 自建的：**Chunker**（分块策略是知识库核心差异）、**Reranker 集成**（自有业务逻辑）、**Prompt 模板**（领域知识注入）、**HyDE / Query Rewriting 模块**（检索优化）

5. **版本风险的应对** — LangChain v0.1→v0.3 API 确实有断裂，但企业项目应锁定 `langchain==0.3.x` 版本（不跟随 main 分支），核心 RAG 逻辑通过自定义组件（`lc_runnable` / `BaseRetriever` 子类）封装，框架层变动不影响业务代码。

6. **具体实现策略**：
   ```python
   # 框架做编排 —— 不碰核心逻辑
   from langchain_core.runnables import RunnableParallel, RunnablePassthrough
   
   # 自建核心 —— 企业知识的差异化竞争力
   class EnterpriseChunker: ...    # 自定义分块策略
   class EnterpriseRetriever(BaseRetriever): ...  # 混合检索 + Reranker
   class QueryRewriter: ...        # 查询改写 + HyDE
   
   # LCEL 仅仅做串联
   chain = {"context": retriever | reranker, "question": RunnablePassthrough()} \
           | prompt_template \
           | llm \
           | output_parser
   ```
   核心 RAG 逻辑全部在自定义类中，LCEL 只做管线串联。LangChain 可以随时替换，核心逻辑不受影响。

7. **结论**：纯自建适合技术驱动的小团队快速试错，**企业级知识库**需要快速集成企业数据源和可观测性，LangChain（作为编排层）+ 自建核心组件是正确选择。

---

### 5.9 成本估算汇总

| 项目 | 估算（月） | 说明 |
|------|-----------|------|
| LLM API（DeepSeek-V3） | $100~500 | 取决于查询量，1000 万 tokens 约 $270 |
| 服务器（4C8G + GPU T4） | $150（自建）/ $200（云） | Embedding + Reranker 共用一个 GPU |
| Embedding 模型推理 | 免费 | bge 开源，自部署 |
| Reranker 推理 | 免费 | bge-reranker 开源，自部署 |
| PostgreSQL / pgvector | 免费开源 | 自托管 |
| **总计** | **$250~700/月** | 完全本地部署可降至 ~$100/月 |

### 5.10 招聘通用性

| 技能 | 市场覆盖率 | 说明 |
|------|-----------|------|
| Python + FastAPI | 极高 | 后端招聘核心技能 |
| React | 极高 | 前端招聘核心技能 |
| PostgreSQL | 极高 | DBA/后端必备 |
| Embedding / Vector DB | 中高 | RAG 时代必备技能 |
| LangChain | 高但非必须 | 了解即可，不依赖 |

---

## 6. 为什么不选？— 被排除技术的详细说明

本项目对所有主流技术选项进行了系统性评估。以下是明确不采用的技术及其核心理由。

### 6.1 LangChain 的使用边界

**结论：采用 LangChain 作为编排层，不采用全框架依赖模式。**

LangChain 不是「用或不用」的二元选择，而是「用多少、用在哪儿」的策略问题：

| 使用方式 | 适合场景 | 本项目策略 |
|----------|---------|-----------|
| **编排层模式（推荐）** | 企业级项目 | ✅ **采用** — 用 Document Loader、LCEL、LangSmith，核心逻辑自建 |
| 全框架依赖模式 | 快速 PoC | ❌ 不采用 — 核心逻辑被框架绑架，定制受限 |
| 完全不使用 | 技术驱动小团队 | ❌ 不采用 — 需自建 700+ 数据源集成，成本过高 |

**编排层模式的具体边界：**

```
✅ 放心用：
  - LangChain Document Loaders（Confluence、Notion、SharePoint、PDF、Word...）
  - LangChain Chat Model 抽象（统一 DeepSeek / Qwen / GPT-4o 接口）
  - LCEL 声明式管线（串联组件）
  - LangSmith 追踪 + 评估（生产可观测性）
  - BaseRetriever 接口（让自定义 Retriever 兼容 LangChain 生态）

🏗️ 自建（框架不碰）：
  - Chunk 策略（分块大小、重叠、标题感知）
  - Reranker 业务逻辑（召回分数融合规则）
  - Prompt 模板（领域知识注入、来源标注格式）
  - HyDE / Query Rewriting（检索优化策略）
```

**版本风险管理**：
- 锁定 `langchain==0.3.x` 大版本，不跟踪 main 分支
- 核心 RAG 逻辑通过 `BaseRetriever` / 自定义 Runnable 封装
- 框架层升级时只改编排代码，业务逻辑不受影响

---

### 6.2 为什么不选 LlamaIndex？

**结论：不采用。不是因为 LlamaIndex 不好，而是它的核心能力已被 LangChain + 自建覆盖，叠加两个框架是负收益。**

LlamaIndex 本身是一个优秀的产品，尤其在**文档索引和数据接入**场景有独特优势。但在这个项目里，它的价值已经被其他选择覆盖了：

**先搞清楚 LlamaIndex 擅长什么、不擅长什么：**

| 维度 | LlamaIndex 的表现 | 本项目是否用得上？ |
|------|------------------|-------------------|
| 文档解析 & 数据接入（PDF/HTML/DB/API） | ⭐⭐⭐⭐⭐ 强项，70+ 数据连接器 | ✅ 重要，但 LangChain 有 700+ 连接器，覆盖更广 |
| 文档分块策略（Sentence Splitter / Token Splitter） | ⭐⭐⭐⭐ 好 | ❌ 我们要自建 Chunker（差异化竞争力） |
| 索引管理（VectorIndex / SummaryIndex / KeywordIndex） | ⭐⭐⭐ 核心设计 | ❌ 我们只需要一个统一的向量检索接口，不需要多种索引类型 |
| RAG Query Engine（检索 + 生成的默认管线） | ⭐⭐⭐ 开箱即用 | ❌ 我们要自建 Reranker / HyDE / Query Rewrite，框架默认行为反而要拆解 |
| 企业可观测性（调用链追踪、评估、监控） | ⭐⭐ Callbacks 支持，但无独立平台 | ✅ LangSmith 在这方面明显更强 |
| 团队招聘友好度 | ⭐⭐⭐ 认知度中等 | ✅ LangChain 市场认知度更高，招聘优势更大 |

**为什么选 LangChain 而不是 LlamaIndex 作为编排层：**

| 对比维度 | LangChain | LlamaIndex |
|---------|-----------|------------|
| 数据源集成 | 700+ Document Loaders（Confluence/Notion/SharePoint/GDrive/Slack...） | ~150+ 数据连接器，以文档格式为主 |
| 可观测性 | LangSmith（专用平台，追踪 + 评估 + 监控） | 仅有 Callbacks，无独立平台 |
| LLM 抽象 | ✅ 统一接口，切换模型一行代码 | ✅ 同样支持 |
| Agent / Tool 生态 | ✅ 丰富（API 工具、代码执行等） | ❌ Agent 能力较弱 |
| 社区活跃度 | ✅ GitHub 95k+ stars，Stack Overflow 问答量大 | ⚠️ GitHub 40k+ stars，社区相对小 |
| 版本稳定性 | ⚠️ v0.1→v0.3 有断裂，锁定大版本可控制 | ⚠️ 同样存在版本迁移成本 |

**最关键的判断：两个一起用反而是最差的选择。**

有些团队会「LangChain 做编排 + LlamaIndex 做索引」，结果引入两套抽象层、两套调用链、两套文档规范：

```
用户 query → LangChain Chain → LlamaIndex QueryEngine → LangChain Retriever ...
                                 ↑ 两套抽象叠加，调试成本翻倍
```

**本项目结论：LangChain（编排层）+ 自建核心（差异化组件），不叠加 LlamaIndex。**

LlamaIndex 的设计在很多知识库场景中确实很强，但在这个项目里——我们已有 LangChain 覆盖数据源集成和编排，又有自建核心覆盖差异化——再加入 LlamaIndex 只会引入多余的抽象层，没有增量价值。

---

### 6.3 为什么不选 Milvus（初期）？

**结论：初期不选，保留后期迁移选项。**

Milvus 是优秀的分布式向量数据库，但其架构复杂度对 MVP 阶段是致命的：

| 组件 | Milvus 2.x 依赖 | 运维难度 |
|------|----------------|----------|
| 元数据存储 | etcd | 中等（需集群） |
| 对象存储 | MinIO / S3 | 中等 |
| 消息队列 | Pulsar / Kafka | 高 |
| 查询节点 | Milvus QueryNode | 中高 |
| 索引节点 | Milvus IndexNode | 中高 |

**Milvus 最小生产部署需要 4 个独立组件 + 至少 3 台服务器。** 而 pgvector 只需要 1 个 PostgreSQL 实例。

**什么时候切换到 Milvus？** 当满足以下条件时：
1. 向量数量超过 500 万
2. 查询延迟 P99 超过 200ms
3. 团队有专职运维人员
4. 产品已验证 PMF，值得投入分布式基础设施

---

### 6.4 为什么不选 Next.js？

**结论：不采用。React + Vite 更适合本项目。**

| 维度 | React + Vite | Next.js |
|------|-------------|---------|
| 部署方式 | 静态文件 → Nginx | Node.js Server / Vercel |
| SSR 需求 | ❌ 本项目不需要 | ✅ 但功能完全溢出 |
| 开发体验 | HMR 毫秒级 | Turbopack 尚在 Beta |
| 构建复杂度 | Vite 零配置 | 需配置 SSR/API Routes/Middleware |
| SEO | ❌ 中后台不需要 | ✅ 好但用不上 |
| 企业部署 | ✅ Docker + Nginx 即可 | ❌ 需 Node.js 运行时环境 |

**核心判据**：企业知识库是中后台 SPA 应用，用户登录后使用，不需要搜索引擎索引。Next.js 的 SSR、API Routes、ISR 等核心特性全部无用。选择 Next.js 等于引入不必要的运维复杂度（Node.js 服务端、Vercel vendor lock-in），收益为零。

---

### 6.5 为什么不选 GPT-4o 作为主力 LLM？

**结论：不选为主力，保留为兜底。**

| 方案 | 中文能力 | 价格（输入/M tokens） | 月费估算（1000 万 tokens） | 数据隐私 |
|------|----------|----------------------|--------------------------|----------|
| DeepSeek-V3 | ⭐⭐⭐⭐⭐ | $0.27 | $270 | API（出境） |
| Qwen2.5-72B | ⭐⭐⭐⭐⭐ | $0（硬件折旧） | 硬件折旧 | ✅ 本地 |
| GPT-4o | ⭐⭐⭐⭐ | $2.50 | $2,500 | API（出境） |
| GPT-4o-mini | ⭐⭐⭐⭐ | $0.15 | $150 | API（出境） |

**核心判据**：GPT-4o 的中文能力在 DeepSeek-V3 面前没有显著优势，但价格是 DeepSeek-V3 的 **9 倍**。每月 1000 万 tokens 的场景下，DeepSeek $270 vs GPT-4o $2,500——这个差距让企业财务不需要犹豫。

**保留 GPT-4o-mini 作为兜底**：当 DeepSeek API 出现稳定性问题或需要英文能力验证时，GPT-4o-mini 以更低价格（$0.15/M tokens）作为降级方案。

---

### 6.6 为什么不选 Kubernetes？

**结论：初期不选，500 用户以下 Docker Compose 足矣。**

| 维度 | Docker Compose | Kubernetes |
|------|---------------|------------|
| 学习成本 | 低（2 天） | 高（2 周+） |
| 运维成本 | 低（1 台服务器） | 高（3+ 节点集群） |
| 高可用 | ❌ 单机 | ✅ 多节点 |
| 自动扩缩 | ❌ 手动 | ✅ HPA |
| 企业 IT 接受度 | ✅ 高 | ❌ 需专业 DevOps |

**核心判据**：MVP 阶段（500 用户以内）的流量负荷，一台 4C8G 服务器 + Docker Compose 即可轻松应对。引入 K8s 需要至少 3 台服务器 + 专业 DevOps 人力，在 PMF 验证之前是过度投资。

**什么时候上 K8s**：用户量 > 2000 / 多区域部署 / 需 99.99% SLA。

---

### 6.7 为什么不选 Pinecone / Weaviate / Chroma？

| 向量库 | 部署 | 数据主权 | 成本 | 延迟 |
|--------|------|----------|------|------|
| pgvector | 自托管 | ✅ 完全控制 | 免费 | 毫秒级 |
| Pinecone | 托管 SaaS | ❌ 数据出域 | $70+/月 | 低（含网络） |
| Weaviate | 自托管/SaaS | ⚠️ 混合 | 免费/商务 | 中 |
| Chroma | 嵌入式 | ✅ 完全控制 | 免费 | 中 |

**Pinecone**：性能优秀但数据必须存储于 Pinecone 云端，对企业数据隐私不可接受。月 $70 起步对 MVP 是额外负担。

**Weaviate**：自托管与 pgvector 类似，但需额外维护 Go 服务进程。GraphQL API 学习成本高于 SQL，而企业 IT 团队普遍熟悉 SQL。

**Chroma**：轻量但底层依赖 DuckDB + HNSWlib，高并发查询支持不佳。更适合原型验证而非生产环境。

---

### 6.8 为什么不选 Elasticsearch 作为向量数据库？

**结论：不选。ES 的优势是全文检索（BM25），向量检索是其辅助功能，非核心场景。**

- ES 的向量检索（dense_vector + HNSW）性能与 pgvector 相当，但 ES 集群运维成本（JVM 堆内存、分片管理）远高于 PostgreSQL。
- ES 的资源消耗远高于 PostgreSQL，同等硬件下可承载的向量数量更少。
- 如果项目需要深度全文检索 + 向量检索整合，ES 是合理选择。但 pgvector + 数据库内 BM25 已可满足本项目混合检索需求，无需引入 ES。

---

### 6.9 为什么不选 Redis 作为主向量存储？

**结论：Redis 仅用于缓存层，不作为主向量存储。**

Redis Stack 的 RediSearch 模块提供向量搜索能力，但其定位是缓存/会话存储，而非持久化向量数据库。Redis 向量查询不支持 HNSW 索引持久化到磁盘，重启需重建索引——不符合企业级持久化要求。

本项目使用 Redis（如引入）仅用于：
- LLM 响应的缓存
- Embedding 结果的缓存
- 会话状态管理

---

### 6.10 为什么不选多 Agent 架构？

**结论：初期不需要，v2 阶段再评估。**

企业知识库本质是单一 RAG 流水线（检索→重排→生成）。多 Agent 架构（多个子检索器 + 规划器 + 路由）复杂度呈指数级增长，在用户量 < 5000 / 知识库规模 < 10 万文档时，收益远小于引入的复杂度。

当以下条件满足时考虑多 Agent：
1. 知识库覆盖多个独立领域（如法务、财务、技术），需领域路由
2. 查询类型多样化（总结、对比、推理），超出单一 RAG pipeline 能力
3. 团队有成熟的可观测性基础设施

---

### 6.11 附录：关键技术决策日志

| 日期 | 决策 | 核心理由 |
|------|------|----------|
| v1.0 | LangChain 编排层 + 自建核心 RAG 组件 | 企业需要 700+ 数据源集成和可观测性，核心 RAG 逻辑自建保持差异化控制力 |
| v1.0 | 使用 pgvector 而非 Milvus | 运维成本低，初期数据量小，零额外基础设施 |
| v1.0 | 前端使用 React + Vite 而非 Next.js | SSR 非必需，Vite 构建简单，Nginx 部署更可控 |
| v1.0 | LLM 主力选 DeepSeek-V3 而非 GPT-4o | 中文能力相当，价格仅 1/10，性价比最优 |
| v1.0 | 部署方式为 Docker Compose 而非 K8s | 简单可靠，适配多数企业 IT 环境，500 用户内足够 |
| v1.0 | Reranker 自部署 bge-reranker 而非 Cohere API | 数据不出域，零运营成本，延迟更低 |
| v1.0 | 不采用多 Agent 架构 | 单一 RAG 流水线已满足需求，v2 再评估 |

---

## 7. 项目结构

```
enterprise-knowledge-base/
├── README.md
├── docker-compose.yml
├── .env.example
├── .github/
│   └── workflows/
│       └── deploy.yml
│
├── backend/
│   ├── Dockerfile
│   ├── pyproject.toml           # 依赖管理（Poetry / uv）
│   ├── alembic/                 # 数据库迁移
│   │   ├── alembic.ini
│   │   └── versions/
│   ├── app/
│   │   ├── main.py              # FastAPI 入口
│   │   ├── config.py            # 配置管理（Pydantic Settings）
│   │   ├── api/
│   │   │   ├── __init__.py
│   │   │   ├── router_v1.py     # API 路由
│   │   │   └── deps.py          # 依赖注入（DB session, auth）
│   │   ├── core/
│   │   │   ├── auth.py          # JWT / SSO 认证
│   │   │   ├── permissions.py   # 权限模型
│   │   │   └── exceptions.py    # 统一异常处理
│   │   ├── rag/
│   │   │   ├── __init__.py
│   │   │   ├── chunker.py       # 文档分块策略
│   │   │   ├── embedder.py      # Embedding 封装
│   │   │   ├── retriever.py     # 混合检索 + Reranker
│   │   │   ├── reranker.py      # Cross-Encoder 重排
│   │   │   ├── hyde.py          # HyDE 实现
│   │   │   ├── query_rewriter.py # 查询改写
│   │   │   └── generator.py     # LLM 生成封装
│   │   ├── models/
│   │   │   ├── __init__.py
│   │   │   ├── document.py      # 文档模型
│   │   │   ├── chunk.py         # 文档块模型
│   │   │   └── user.py          # 用户模型
│   │   ├── schemas/
│   │   │   ├── __init__.py
│   │   │   ├── document.py      # Pydantic schemas
│   │   │   └── chat.py
│   │   ├── services/
│   │   │   ├── __init__.py
│   │   │   ├── document_service.py  # 文档处理服务
│   │   │   ├── indexing_service.py  # 索引服务
│   │   │   └── chat_service.py      # 对话服务
│   │   └── db/
│   │       ├── __init__.py
│   │       ├── session.py       # 数据库 Session
│   │       └── base.py          # SQLAlchemy Base
│   └── tests/
│       ├── test_chunker.py
│       ├── test_retriever.py
│       └── test_generator.py
│
├── frontend/
│   ├── Dockerfile
│   ├── package.json
│   ├── vite.config.ts
│   ├── tsconfig.json
│   ├── src/
│   │   ├── main.tsx
│   │   ├── App.tsx
│   │   ├── routes/
│   │   │   ├── index.tsx
│   │   │   └── chat.tsx
│   │   ├── components/
│   │   │   ├── Layout.tsx
│   │   │   ├── ChatWindow.tsx
│   │   │   ├── FileUpload.tsx
│   │   │   ├── DocumentList.tsx
│   │   │   └── SearchBar.tsx
│   │   ├── hooks/
│   │   │   ├── useAuth.ts
│   │   │   └── useChat.ts
│   │   ├── api/
│   │   │   └── client.ts        # Axios 封装
│   │   └── styles/
│   │       └── globals.css
│   └── nginx.conf
│
├── shared/
│   ├── schemas/                 # 前后端共享的类型定义
│   └── prompts/
│       └── templates.py         # LLM Prompt 模板
│
└── scripts/
    ├── init_db.sh               # 数据库初始化
    ├── seed_docs.py             # 测试文档导入
    └── eval_rag.py              # RAGAS 评估脚本
```

---

## 8. 开发里程碑

### Week 1 — 项目初始化 & 基础设施

| 任务 | 产出 |
|------|------|
| 搭建后端项目骨架，FastAPI + Poetry + Docker | 可 `docker-compose up` 启动后端 |
| 配置 PostgreSQL + pgvector | 数据库可用 |
| 用户认证（JWT / Session） | 登录/注册 API |
| 前端项目初始化（React + Vite + Router） | 页面路由正常 |
| CI/CD 流水线（GitHub Actions） | `lint → test → build → deploy` |

### Week 2 — 文档处理管线

| 任务 | 产出 |
|------|------|
| 文件上传 API + 存储（本地 / S3） | 上传接口可工作 |
| 文档解析器（PDFPlumber + python-docx + markdown） | 支持主流格式 |
| 文档分块模块 | 智能 Chunking（段落感知 + 滑动窗口） |
| 元数据提取（标题、章节、页码） | 每个 chunk 带元数据标签 |
| 单元测试覆盖 | 解析 + 分块测试通过 |

### Week 3 — 向量索引 & 检索

| 任务 | 产出 |
|------|------|
| Embedding 模型集成（bge-large-zh-v1.5） | 向量化 API |
| pgvector 向量存储 + HNSW 索引 | 索引建立 + 查询 |
| 基础语义检索（Top-K cosine similarity） | 检索 API 可用 |
| 批量索引 Pipeline | 上传文档自动索引 |
| 性能基线测试 | 检索延迟 <= 200ms |

### Week 4 — LLM 生成 & 对话

| 任务 | 产出 |
|------|------|
| LLM API 集成（DeepSeek-V3） | 流式对话接口 |
| Prompt 模板工程 | QA Prompt、Source Attribution |
| RAG 完整流水线（检索 → Prompt → 生成） | 端到端问答 |
| 流式输出（SSE / WebSocket） | 对话体验流畅 |
| 上下文管理（History 窗口） | 多轮对话 |

### Week 5 — 准确率优化（关键冲刺）

| 任务 | 产出 |
|------|------|
| 混合检索实现（向量 + BM25 + RRF 融合） | 检索 recall 提升 |
| Reranker 集成（bge-reranker-v2-m3） | Top-10 → Top-3 重排 |
| 查询改写模块 | 用户 Query 自动优化 |
| HyDE 实现 | 假设文档检索通道 |
| RAGAS 评估 Pipeline | 自动化准确率测试 |

**目标：Week 5 结束时准确率达到 90%+。**

### Week 6 — 前端 & 用户体验

| 任务 | 产出 |
|------|------|
| 对话界面完善（消息列表、引用来源展示） | 可用 |
| 文档管理页面 | 上传、列表、删除 |
| 知识库仪表盘 | 文档数量、索引状态 |
| 错误处理 & 空状态 | 所有边界情况覆盖 |
| 移动端适配 | 基础响应式 |

### Week 7 — 测试 & 安全 & 文档

| 任务 | 产出 |
|------|------|
| 集成测试（端到端流水线） | 通过率 100% |
| 负载测试（Locust / k6） | 并发 100 用户，P99 < 2s |
| 安全审计（XSS、SQL 注入、速率限制） | 修复所有高危 |
| 数据加密（传输 TLS + 存储加密） | 合规 |
| 部署文档 & 运维手册 | README 完整 |

### Week 8 — 部署 & 上线

| 任务 | 产出 |
|------|------|
| Docker Compose 生产镜像优化 | 镜像瘦身 + 多阶段构建 |
| 生产环境部署（自建 / AWS） | 服务可访问 |
| HTTPS + 域名配置 | SSL 证书 |
| 监控搭建（Prometheus + Grafana） | 基础指标面板 |
| 上线核对清单 + 灰度发布 | 正式上线 |

---

## 9. 风险提示

### 8.1 技术债

| 风险 | 说明 | 缓解策略 |
|------|------|----------|
| 自建 RAG 核心 | 初期成本高，需验证各组件正确性 | Week 1-3 采用组件级测试，每周集成验证 |
| Chunk 策略未通用化 | 不同文档格式分块效果差异大 | 预留分块策略配置接口，支持按文档类型切换 |
| 缺乏成熟的 Observability | 排查问题依赖日志 | 第 4 周接入结构化日志（structlog） |
| Prompt 硬编码 | 修改 Prompt 需要重新部署 | Prompt 使用模板文件 + 配置中心，支持热加载 |

### 8.2 性能瓶颈

| 瓶颈 | 预期场景 | 缓解策略 |
|------|----------|----------|
| Embedding 高延迟 | 首次文档批量索引 | 使用 GPU 推理 / 批处理 + 异步队列（Celery / ARQ） |
| LLM 生成延迟 | 高并发查询 | 流式响应、模型量化（AWQ / GPTQ）、请求缓存 |
| 向量查询变慢 | 文档量 > 50 万 | 使用 HNSW 索引、IVFFlat 降采样、分区表 |
| 并发连接数 | > 500 用户 | Uvicorn Workers + Nginx 反向代理 + 连接池 |

### 8.3 安全问题

| 风险 | 说明 | 缓解策略 |
|------|------|----------|
| 数据泄露 | 知识库内容可能包含敏感企业数据 | 全链路 TLS、存储加密、访问审计日志 |
| Prompt 注入 | 用户通过 query 注入恶意指令 | Input 过滤 + 系统 Prompt 加固 + output 校验 |
| SSRF | LLM 后端请求内部服务 | API 白名单、禁止内网地址 |
| 未授权访问 | 用户越权查看文档 | RBAC 权限模型 + 文档级别 ACL |
| 依赖漏洞 | Python / npm 包漏洞 | Dependabot 自动扫描 + SCA 工具 |

---

## 10. CI/CD 设计

### 9.1 GitHub Actions 流水线

```yaml
# .github/workflows/deploy.yml

name: CI/CD Pipeline

on:
  push:
    branches: [main, develop]
  pull_request:
    branches: [main]

jobs:
  lint:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - name: Python lint
        run: |
          pip install ruff mypy
          ruff check backend/
          mypy backend/
      - name: TypeScript lint
        run: |
          cd frontend
          npm ci
          npm run lint

  test:
    runs-on: ubuntu-latest
    services:
      postgres:
        image: pgvector/pgvector:pg16
        env:
          POSTGRES_DB: testdb
          POSTGRES_PASSWORD: testpass
        ports: [5432:5432]
    steps:
      - uses: actions/checkout@v4
      - name: Run backend tests
        run: |
          cd backend
          pip install -e ".[dev]"
          pytest tests/ --cov=app --cov-report=term

  build-and-deploy:
    needs: [lint, test]
    if: github.ref == 'refs/heads/main'
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - name: Build Docker images
        run: docker compose -f docker-compose.prod.yml build
      - name: Push to registry
        run: |
          docker tag kb-backend ${{ secrets.DOCKER_REGISTRY }}/kb-backend:latest
          docker push ${{ secrets.DOCKER_REGISTRY }}/kb-backend:latest
      - name: Deploy via SSH
        uses: appleboy/ssh-action@v1.0.3
        with:
          host: ${{ secrets.DEPLOY_HOST }}
          username: ${{ secrets.DEPLOY_USER }}
          key: ${{ secrets.DEPLOY_KEY }}
          script: |
            cd /opt/enterprise-knowledge-base
            docker compose pull
            docker compose up -d --force-recreate
```

### 9.2 Docker Compose 设计

```yaml
# docker-compose.yml
version: "3.9"

services:
  postgres:
    image: pgvector/pgvector:pg16
    volumes:
      - pgdata:/var/lib/postgresql/data
    environment:
      POSTGRES_DB: kb
      POSTGRES_USER: kb_user
      POSTGRES_PASSWORD: ${DB_PASSWORD}
    ports:
      - "5432:5432"

  backend:
    build: ./backend
    depends_on: [postgres]
    environment:
      DATABASE_URL: postgresql://kb_user:${DB_PASSWORD}@postgres:5432/kb
      EMBEDDING_MODEL: BAAI/bge-large-zh-v1.5
      LLM_API_KEY: ${LLM_API_KEY}
      LLM_BASE_URL: ${LLM_BASE_URL}
    ports:
      - "8000:8000"
    volumes:
      - ./backend/app:/app/app  # 开发热重载

  frontend:
    build: ./frontend
    depends_on: [backend]
    ports:
      - "3000:80"

volumes:
  pgdata:
```

---

## 11. 部署方案

### 10.1 方案 A（推荐）：自建服务器 + Docker Compose

**适用**：中小型企业（500 人以内），内网或云服务器

| 资源 | 规格 | 月成本估算 |
|------|------|-----------|
| 应用服务器 | 4C8G + 100GB SSD | ~$80 |
| GPU（可选） | T4 / RTX 3060（用于 Embedding + Reranker） | ~$100 |
| PostgreSQL | 同服务器 | 0 |
| LLM | DeepSeek API / 本地 Qwen | ~$50~200 |
| **总计** | — | **~$130~380/月** |

**命令**：

```bash
# 服务器上执行
git clone https://github.com/your-org/enterprise-knowledge-base.git
cd enterprise-knowledge-base
cp .env.example .env   # 填入密钥
docker compose -f docker-compose.prod.yml up -d
```

### 10.2 方案 B：AWS 部署

| 组件 | AWS 服务 |
|------|----------|
| 应用 | ECS Fargate (2x 2vCPU 4GB) |
| 数据库 | RDS PostgreSQL + pgvector |
| 向量存储 | RDS pgvector 或 OpenSearch Serverless |
| LLM | Bedrock (Claude) / SageMaker (Qwen) |
| 前端 | CloudFront + S3 / ECS |
| CI/CD | CodePipeline / GitHub Actions |
| **月估算** | **~$500~1500** |

### 10.3 方案 C：Vercel + 轻量后端

**仅适用于 PoC / 原型验证**。

- 前端：Vercel（免费）
- 后端：Railway / Fly.io（~$20/月）
- 数据库：Neon Serverless PostgreSQL + pgvector（免费额度）
- LLM：OpenAI API / DeepSeek API

---

## 12. 项目初始化命令

以下命令可直接在终端中执行，用于初始化完整的项目骨架：

```bash
# ==========================================
# 1. 创建项目目录
# ==========================================
mkdir -p enterprise-knowledge-base
cd enterprise-knowledge-base

# ==========================================
# 2. 后端初始化
# ==========================================
mkdir -p backend/app/{api,core,rag,models,schemas,services,db}
mkdir -p backend/tests
mkdir -p backend/alembic/versions

cat > backend/pyproject.toml << 'EOF'
[project]
name = "enterprise-knowledge-base"
version = "0.1.0"
requires-python = ">=3.11"
dependencies = [
    "fastapi>=0.110",
    "uvicorn[standard]",
    "sqlalchemy>=2.0",
    "asyncpg",
    "alembic",
    "pydantic-settings",
    "python-multipart",
    "pgvector",
    "sentence-transformers",
    "pdfplumber",
    "python-docx",
    "markdown",
    "httpx",
    "structlog",
    "python-jose[cryptography]",
    "passlib[bcrypt]",
    "openai",                # 用于兼容 OpenAI API 格式的 LLM
]

[project.optional-dependencies]
dev = [
    "pytest>=8",
    "pytest-asyncio",
    "pytest-cov",
    "ruff",
    "mypy",
    "ragas",                 # RAG 评估
    "locust",                # 负载测试
]
EOF

# ==========================================
# 3. 前端初始化
# ==========================================
npm create vite@latest frontend -- --template react-ts
cd frontend
npm install antd @ant-design/icons axios react-router-dom zustand
cd ..

# ==========================================
# 4. Docker 配置
# ==========================================
cat > docker-compose.yml << 'DOCKEREOF'
version: "3.9"

services:
  postgres:
    image: pgvector/pgvector:pg16
    volumes:
      - pgdata:/var/lib/postgresql/data
    environment:
      POSTGRES_DB: kb
      POSTGRES_USER: kb_user
      POSTGRES_PASSWORD: changeme
    ports:
      - "5432:5432"
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U kb_user -d kb"]
      interval: 5s
      timeout: 5s
      retries: 5

  backend:
    build:
      context: ./backend
      dockerfile: Dockerfile
    depends_on:
      postgres:
        condition: service_healthy
    environment:
      DATABASE_URL: postgresql://kb_user:changeme@postgres:5432/kb
      EMBEDDING_MODEL: BAAI/bge-large-zh-v1.5
      LLM_API_KEY: ""
      LLM_BASE_URL: https://api.deepseek.com/v1
      LLM_MODEL: deepseek-chat
    ports:
      - "8000:8000"
    volumes:
      - ./backend/app:/app/app

  frontend:
    build:
      context: ./frontend
      dockerfile: Dockerfile
    depends_on: [backend]
    ports:
      - "3000:80"

volumes:
  pgdata:
DOCKEREOF

# ==========================================
# 5. Git 初始化 & 首次提交
# ==========================================
cat > .gitignore << 'GITIGNORE'
__pycache__/
*.py[cod]
.env
.pytest_cache/
node_modules/
dist/
*.egg-info/
*~
.DS_Store
GITIGNORE

git init
git add -A
git commit -m "chore: initial project scaffold"

echo ""
echo "=========================================="
echo "  项目初始化完成！"
echo ""
echo "  启动开发环境："
echo "    cd enterprise-knowledge-base"
echo "    docker compose up"
echo ""
echo "  后端: http://localhost:8000"
echo "  前端: http://localhost:3000"
echo "  API 文档: http://localhost:8000/docs"
echo "=========================================="
```

---

## 13. 90%+ 准确率 RAG 优化策略

### 12.1 Chunk 策略

| 策略 | 说明 | 推荐场景 |
|------|------|----------|
| **语义分块**（Semantic Chunking） | 基于句子嵌入的相似度断点，动态决定边界 | **主推**：通用文档 |
| **固定大小 + 重叠**（Fixed + Overlap） | 256/512 tokens，重叠 10-20% | 兼容性最佳，基线方案 |
| **文档结构感知**（Title-based） | 按 Markdown 标题 / PDF 章节分割 | 技术文档、手册 |
| **递归字符分割**（RecursiveCharacter） | LangChain 模式，按层级分隔符切分 | 代码、结构化文本 |
| **LLM 辅助分块** | 用 LLM 判断自然段落边界 | 长文本、复杂文档 |

**推荐组合**：

```
if doc 有结构标题 → 标题感知分块 (chunk_size=512, overlap=64)
elif doc 是技术文档 → 语义分块 (threshold=0.25)
else → 固定大小 + 重叠 (chunk_size=384, overlap=64)
```

### 12.2 Embedding 选择

| 模型 | 维度 | 语言 | 在 MTEB 中文排名 | 推荐 |
|------|------|------|-------------------|------|
| **BAAI/bge-large-zh-v1.5** | 1024 | 中文优先 | Top 3 | ⭐ **首选** |
| BAAI/bge-base-zh-v1.5 | 768 | 中文优先 | Top 5 | 轻量方案 |
| text-embedding-3-small | 512/1536 | 多语言 | Top 10 | 仅 API 场景 |
| M3E (moka-ai/m3e-base) | 768 | 中文 | Top 15 | 免费易用 |
| multilingual-e5-large | 1024 | 多语言 | Top 5 | 企业国际化 |

**选择建议**：

- **本地部署**：bge-large-zh-v1.5（性价比最优，开源，中文场景 SOTA）
- **API 服务**：text-embedding-3-small（维度可调，价格低）
- **多语言**：multilingual-e5-large

### 12.3 Reranker（最关键的一环）

Reranker 是 90%+ 准确率的核心保证。没有 Reranker，纯向量检索通常准确率在 75~85%。

| 方案 | 类型 | 推荐 |
|------|------|------|
| **bge-reranker-v2-m3** | Cross-Encoder | ⭐ **首选**（中文 SOTA，支持多语言） |
| Cohere Rerank v3 | API | 备选（API 调用，有免费额度） |
| 自训练/微调 | 针对特定领域 | 用户量 > 1 万 / 准确率 > 95% 时考虑 |

**流程**：

```
向量检索 Top-K (K=20) → Reranker 重排 → Top-N (N=3~5)
```

### 12.4 HyDE（假设文档检索）

**原理**：先用 LLM 根据用户 query 生成一个"假设的理想文档片段"，再用这个片段去做向量检索。

**适用场景**：
- 用户 query 非常简短（< 5 个词）
- 用户 query 使用口语化表达与知识库风格不匹配
- 冷启动阶段，向量库覆盖不足

**实现**：

```python
async def hyde_retrieve(query: str, llm, embedder, retriever, top_k: int = 20):
    # Step 1: 用 LLM 生成假设文档
    hyde_prompt = f"""用户提问: {query}

请生成一段假设的知识库文档片段，该片段应该包含能够回答上述问题的关键信息。
保持专业、客观、信息密集的风格。
直接输出文档内容，不要加额外说明。"""
    
    hypothetical_doc = await llm.generate(hyde_prompt)
    
    # Step 2: 用假设文档检索
    query_vector = embedder.embed(hypothetical_doc)
    results = await retriever.vector_search(query_vector, top_k=top_k)
    
    return results
```

**注意**：HyDE 会增加一次 LLM 调用和一次 Embedding，延迟增加约 500ms~1s。

### 12.5 查询改写

| 策略 | 说明 | 示例 |
|------|------|------|
| **Query 扩写** | 增加同义词和相关概念 | "报销流程" → "企业内部报销审批流程与标准" |
| **Query 去口语化** | 去除冗余语气词，转换为关键词 | "那个...我想问问报销咋弄？" → "报销流程" |
| **Query 分解** | 将复杂问题分解为子问题 | "医保报销和出差报销有啥区别" → ["医保报销流程", "出差报销流程"] |
| **Query 翻译** | 中英文术语统一 | "how to apply for leave" → "请假申请流程" |

**实现**：使用 LLM 进行轻量转换，Prompt 如下：

```python
QUERY_REWRITE_PROMPT = """将用户的问题改写成更适合知识库检索的形式：
- 去除口语化表达
- 增加关键业务术语
- 保持语义不变
- 使用正式、简洁的语言

用户问题：{query}
改写结果："""
```

### 12.6 混合检索权重

```
最终得分 = α × 向量相似度 + (1-α) × BM25 得分

α 动态调整策略：
- 短查询（<=3 词）：α = 0.3（更依赖关键词）
- 中等查询（4-15 词）：α = 0.5（均衡）
- 长查询（>15 词）：α = 0.7（更依赖语义）
```

RRF（Reciprocal Rank Fusion）可作为替代方案：

```
score(d) = Σ(1 / (k + rank_i(d)))
```

### 12.7 评估指标与工具

| 指标 | 说明 | 目标值 |
|------|------|--------|
| **Context Precision** | 检索结果中相关文档占比 | >= 0.85 |
| **Context Recall** | 所有相关文档中，被检索出的占比 | >= 0.90 |
| **Answer Faithfulness** | 生成的回答是否忠实于检索结果 | >= 0.90 |
| **Answer Relevancy** | 回答与问题的相关性 | >= 0.85 |
| **检索延迟 P50** | 检索耗时中位数 | <= 200ms |
| **端到端延迟 P95** | 从提问到回答的延迟 | <= 5s |

**评估工具**：RAGAS（开源），每周自动评估一次。

### 12.8 端到端优化 Checklist

确保达到 90%+ 准确率的完整检查清单：

```
□ 混合检索（向量 + BM25）已启用
□ Reranker（Cross-Encoder）已集成
□ Query 改写已启用
□ Chunk 策略已适配主要文档类型
□ 语义分块 + 标题感知
□ Embedding 模型为 bge-large-zh-v1.5 或更优
□ HyDE 已实现（长尾查询场景备用）
□ RAGAS 评估 pipeline 已部署
□ 检索 Top-K 设置为 20
□ 重排后 Top-N 设置为 3~5
□ Prompt 明确要求"仅基于检索结果回答"
□ 引用来源（Source Attribution）已展示
□ 用户反馈回路已建立
□ 每周一次准确率回归测试
```

---

## 附录 A：技术债务跟踪表

| 债项 | 预期成本 | 偿还计划 |
|------|----------|----------|
| 无正式异步任务队列 | 文档索引阻塞主进程 | Week 6 引入 ARQ / Celery |
| Prompt 硬编码 | 修改需重启服务 | Week 5 迁移至配置文件 |
| 缺少集成测试 | 回归风险 | Week 7 集中补齐 |
| 没有 CDN 缓存 | 前端加载慢 | Week 8 引入 Nginx 缓存 |

## 附录 B：关键决策日志

| 日期 | 决策 | 理由 |
|------|------|------|
| v1.0 | 不使用 LangChain / LlamaIndex | 自建 RAG 核心更灵活、可维护 |
| v1.0 | 使用 pgvector 而非 Milvus | 运维成本低，初期数据量小 |
| v1.0 | 前端使用 React + Vite 而非 Next.js | SSR 非必需，Vite 构建简单 |
| v1.0 | LLM 默认 DeepSeek-V3 API | 中文能力优秀，价格远低于 GPT-4o |
| v1.0 | 部署方式为 Docker Compose | 简单可靠，适配多数企业 IT 环境 |
