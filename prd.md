# 企业知识库 PRD — 产品需求文档

> **文档版本**：v1.0  
> **编写角色**：资深产品经理（Senior PM）  
> **交付对象**：Code Agent / 研发团队  
> **状态**：✅ 定稿，可交付研发  
> **更新日期**：2026-05-04

---

## 目录

1. [产品概述](#1-产品概述)
2. [市场调研](#2-市场调研)
3. [竞品分析](#3-竞品分析)
4. [MVP定义](#4-mvp定义最小可行产品)
5. [功能详细设计](#5-功能详细设计)
6. [用户流程](#6-用户流程user-flow)
7. [页面结构设计](#7-页面结构设计)
8. [前端页面原型（HTML Mock）](#8-前端页面原型html-mock)
9. [数据结构设计](#9-数据结构设计)
10. [技术依赖说明](#10-技术依赖说明)
11. [风险分析](#11-风险分析)
12. [商业化设计](#12-商业化设计)
13. [指标体系（KPI）](#13-指标体系kpi)
14. [与研发协作说明](#14-与研发协作说明)

---

## 1. 产品概述

### 产品名称
**知问（KnowQuery）** — 企业内部智能知识库

备选名：企智库 / 知源 / KnowLink。建议使用「知问」，兼顾中文辨识度与产品定位（知识+问答）。

### 产品定位（一句话）
面向 B2B 企业的 AI 驱动内部知识库平台，员工通过自然语言对话式搜索，秒级获取企业文档中的准确答案。

### 目标用户
| 用户角色 | 说明 | 人数估算（MVP） |
|---------|------|----------------|
| 企业员工（知识消费者） | 日常查询制度、流程、技术文档、项目资料 | 100~500 人 |
| 文档管理员/知识库运营 | 上传文档、管理索引、查看统计 | 每部门 1~2 人 |
| 企业 IT 管理员 | 系统部署、用户管理、权限配置 | 1~3 人 |

### 用户核心痛点

| 痛点 | 场景 | 严重程度 |
|------|------|---------|
| **知识查找困难** | 企业内部数百份 PDF/Word 散落各处，员工花 30%+ 时间找文件 | 🔴 高 |
| **信息孤岛** | 不同部门的文档存储在 Confluence/SharePoint/本地，无法统一检索 | 🔴 高 |
| **问答效率低** | 新员工通过微信群/邮件反复提问，老员工重复回答 | 🔴 高 |
| **知识流失** | 核心员工离职后，其积累的业务知识无法传承 | 🟡 中 |
| **文档版本混乱** | 同一制度多版本共存，无法确定最新版 | 🟡 中 |

### 核心价值主张
> **「把企业知识装进一个 AI 大脑——上传一次，全员可用，随问随答。」**

---

## 2. 市场调研

### 当前市场现状（行业背景）
- **全球企业知识管理市场规模**：2025 年约 680 亿美元，年复合增长率 16.3%（Gartner）。
- **AI 驱动的知识管理**：从传统 Wiki/文档库向 AI 问答型转变。传统工具（Confluence、SharePoint）的搜索体验已无法满足用户对「即时精准答案」的期望。
- **RAG 技术成熟度**：2024~2025 年，RAG（Retrieval-Augmented Generation）技术从实验室走向企业生产环境。LangChain、LlamaIndex 等框架生态趋于成熟，向量数据库（pgvector、Milvus）已在行业验证。
- **中国市场特殊性**：
  - 政策合规要求数据不出境，纯 SaaS 方案受限
  - 企业对「可私有化部署」的诉求强烈
  - 中文文档处理（PDF/Word 中文解析、中英文混合检索）有特殊难点

### 用户需求趋势
| 趋势 | 具体表现 | 对本产品影响 |
|------|---------|-------------|
| 从「搜索」到「问答」 | 用户期望直接给答案而非文档链接 | 核心功能必须基于 RAG |
| 从「统一入口」到「多渠道嵌入」 | 员工希望在飞书/企微/钉钉中直接使用知识库 | P2 能力，需预留 API 接口 |
| 从「全量索引」到「增量实时」 | 文档变更后立即生效，无需等待重新索引 | P2 增量更新 |
| 从「通用模型」到「领域适配」 | 企业需要适配自身业务术语的模型 | Prompt 工程 + 领域微调 |

### 机会点分析
1. **市场空白**：国内企业级 RAG 知识库产品目前以互联网大厂自建为主，中小企业缺乏低成本私有化方案。本产品定位 100~500 人企业，填补市场空白。
2. **成本优势**：基于开源模型（bge + DeepSeek-V3 API），月均运营成本 $250~700，远低于竞品 SaaS 订阅费用。
3. **私有化部署**：核心技术栈全部开源可自部署，满足金融、医疗、政务等行业的合规要求。
4. **中文优化**：针对性选择 bge-large-zh-v1.5 中文 Embedding 模型和 DeepSeek-V3 中文 LLM，在中文场景下准确率优于通用方案。

---

## 3. 竞品分析

### 竞品 1：Notion AI
| 维度 | 内容 |
|------|------|
| **产品名称** | Notion AI |
| **优点** | ✅ 文档编辑与 AI 问答一体化体验流畅；✅ 知识库与项目管理天然整合；✅ 多模态支持（表格、图片、代码） |
| **缺点** | ❌ 数据存储在海外，不符合国内合规要求；❌ 不支持私有化部署；❌ 中文搜索准确率低于英文；❌ 月费 $10/用户，500 人企业月成本 $5,000+ |
| **可借鉴点** | 对话界面中展示来源文档块（Source Attribution）的交互设计；文档编辑器与 AI 问答的无缝切换 |
| **差异化机会** | 私有化部署 + 中文优化 + 成本仅为 1/10 |

### 竞品 2：语核（Yuhe）/ 亿方云
| 维度 | 内容 |
|------|------|
| **产品名称** | 语核 / 亿方云智能知识库 |
| **优点** | ✅ 专注中国市场，合规性好；✅ 支持主流文件格式；✅ 飞书/企微集成 |
| **缺点** | ❌ 检索准确率偏低（行业反馈约 70~80%）；❌ 不支持深度定制；❌ RAG 技术栈黑盒，无法按需调试；❌ 年费 5~20 万，中小企业门槛高 |
| **可借鉴点** | 企业级销售模式；飞书/企微集成方式 |
| **差异化机会** | 准确率目标 90%+；开源透明可审计；灵活 Prompt 定制 |

### 竞品 3：Confluence + Atlassian Intelligence
| 维度 | 内容 |
|------|------|
| **产品名称** | Confluence + Atlassian Intelligence |
| **优点** | ✅ 已有大量企业存量的 Confluence 知识库；✅ AI 问答直接基于已有页面；✅ 与 Jira 等工具链打通 |
| **缺点** | ❌ 仅支持 Confluence 内的文档；❌ 私有化部署需要 Data Center 许可，费用极高；❌ 中文支持差；❌ AI 功能仍处早期（Beta） |
| **可借鉴点** | 页面级权限继承设计；文档版本管理机制 |
| **差异化机会** | 多数据源统一检索（Confluence + 本地 + SharePoint）；更低的总拥有成本 |

### 竞品 4：Danswer（开源）
| 维度 | 内容 |
|------|------|
| **产品名称** | Danswer（现为 Onyx） |
| **优点** | ✅ 开源可自部署；✅ 支持多数据源（Slack、Google Drive、Confluence）；✅ 有基础的文档管理与问答界面 |
| **缺点** | ❌ 前端 UX 粗糙，企业级体验不足；❌ 中文支持差（分词、Embedding 均非中文优化）；❌ 缺乏权限控制体系；❌ 社区版本功能有限，企业版收费 |
| **可借鉴点** | 多数据源连接器设计模式；对话检索的 UI 布局参考 |
| **差异化机会** | 中文场景优化 + 企业级 UI/UX + 完善的 RBAC 权限体系 |

### 竞品对比总结

| 维度 | 知问（本产品） | Notion AI | 语核 | Confluence AI | Danswer |
|------|--------------|-----------|------|---------------|---------|
| 私有化部署 | ✅ 是 | ❌ 否 | ❌ 否 | ⚠️ Data Center | ✅ 是 |
| 中文准确率 | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐ | ⭐⭐ |
| 多数据源 | ✅ 是 | ❌ 仅 Notion | ⚠️ 有限 | ❌ 仅 Confluence | ✅ 是 |
| 月费/500 人 | ~$250~700 | $5,000+ | ~$4,000+ | $10,000+ | 免费/企业版另计 |
| RBAC 权限 | ✅ 完整 | ❌ 基础 | ⚠️ 中等 | ✅ 完整 | ❌ 基础 |
| 定制灵活性 | ✅ 完全可控 | ❌ 黑盒 | ❌ 受限 | ⚠️ 插件生态 | ✅ 开源 |

---

## 4. MVP定义（最小可行产品）

### P0 — MVP 必须上线（Week 1~6）

| 编号 | 功能模块 | 说明 | 优先级 |
|------|---------|------|--------|
| P0-1 | 用户认证系统 | 邮箱登录 + JWT Token，基础 Session 管理 | 🔴 P0 |
| P0-2 | 文档上传与解析 | 支持 PDF/Word/Markdown/TXT 上传，自动文本提取 | 🔴 P0 |
| P0-3 | 文档分块（Chunking） | 智能分块策略，保留段落/标题上下文 | 🔴 P0 |
| P0-4 | 向量化与存储 | Embedding 模型将文本向量化，写入 pgvector | 🔴 P0 |
| P0-5 | 语义检索 | 基于向量相似度搜索，返回 Top-K 相关文档块 | 🔴 P0 |
| P0-6 | LLM 生成回答 | 基于检索结果 + Prompt 生成自然语言回答，支持流式输出 | 🔴 P0 |
| P0-7 | 基础 Web UI | 上传页面 + 对话页面 | 🔴 P0 |
| P0-8 | 对话上下文管理 | 多轮对话历史保持，窗口大小可配置 | 🔴 P0 |

### P1 — 核心体验增强（上线后 2 周内迭代）

| 编号 | 功能模块 | 说明 | 优先级 |
|------|---------|------|--------|
| P1-1 | 混合检索（Hybrid Search） | 向量检索 + BM25 关键词检索 + RRF 权重融合 | 🟡 P1 |
| P1-2 | Reranker 重排序 | Cross-Encoder 对初筛结果重排，提升准确率至 90%+ | 🟡 P1 |
| P1-3 | 查询改写（Query Rewriting） | LLM 将用户 query 改写为更适合检索的表述 | 🟡 P1 |
| P1-4 | HyDE 假设文档检索 | 短查询/口语化查询时，先生成假设答案再用其检索 | 🟡 P1 |
| P1-5 | 文档管理后台 | 查看文档列表、删除、重新索引 | 🟡 P1 |
| P1-6 | 来源标注（Source Attribution） | 回答中标明引用的文档块及原文链接 | 🟡 P1 |

### P2 — 企业级能力（持续迭代，不纳入 MVP）

| 编号 | 功能模块 | 说明 | 优先级 |
|------|---------|------|--------|
| P2-1 | 多数据源连接器 | 接入 Confluence / Notion / SharePoint / GitLab Wiki | 🟢 P2 |
| P2-2 | 多租户/部门隔离 | 不同部门数据隔离，仅可查看授权文档 | 🟢 P2 |
| P2-3 | 增量更新 | 文档变更后只重新索引变更部分 | 🟢 P2 |
| P2-4 | 用户反馈回路 | 用户点击「有用/无用」，数据回传用于评估 | 🟢 P2 |
| P2-5 | 审计日志 | 记录所有 query 和回答，支持导出 | 🟢 P2 |
| P2-6 | 性能仪表盘 | 检索耗时、准确率监控、Token 用量统计 | 🟢 P2 |
| P2-7 | 多模态支持 | 图片 OCR、表格结构化提取 | 🟢 P2 |
| P2-8 | SSO 单点登录 | LDAP / OAuth / SAML 集成 | 🟢 P2 |

### 明确不做的功能（MVP 阶段）

| 功能 | 原因 |
|------|------|
| 移动端原生 App | 响应式 Web 已覆盖，MVP 不必投入双端开发 |
| 多 Agent 架构 | 单一 RAG 流水线已满足需求，v2 再评估 |
| LLM 微调 | 评估表明 Prompt 工程 + Reranker 已能达标 90%+ |
| 知识图谱构建 | RAG 检索 + 语义理解已覆盖图谱的核心场景 |
| 实时协作编辑 | 独立于知识库管理的文档编辑功能，不在范围 |

---

## 5. 功能详细设计

### 5.1 用户认证系统

| 项目 | 内容 |
|------|------|
| **功能描述** | 支持邮箱+密码登录，JWT Token 鉴权，Session 过期管理 |
| **用户价值** | 企业数据安全第一道防线 |
| **输入** | 邮箱、密码 |
| **输出** | JWT Access Token（过期时间 24h）+ Refresh Token（7d） |
| **关键逻辑** | 密码 bcrypt 哈希存储；Refresh Token 轮换机制；登录失败 5 次后锁定 15 分钟 |
| **API 接口** | `POST /api/v1/auth/login`、`POST /api/v1/auth/refresh`、`POST /api/v1/auth/logout` |
| **配置项** | Token 过期时间、密码复杂度要求、登录失败阈值 |

### 5.2 文档上传与解析

| 项目 | 内容 |
|------|------|
| **功能描述** | 用户上传 PDF/Word/Markdown/TXT 文件，系统自动解析为纯文本，提取元数据。单文件限制 50MB。 |
| **用户价值** | 企业文档格式多样，自动解析降低人工预处理成本 |
| **输入** | 文件（PDF/Word/Markdown/TXT），可选：部门标签、文档分类 |
| **输出** | 结构化文本内容 + 元数据（标题、页数、文件大小、上传时间、作者） |
| **关键逻辑** | PDF 使用 pdfplumber 提取；Word 使用 python-docx；Markdown 使用 markdown 库；TXT 直接读取。解析失败时返回明确错误信息并建议格式转换。 |
| **API 接口** | `POST /api/v1/documents/upload`（multipart/form-data） |
| **前端组件** | 拖拽上传区 + 文件选择按钮 + 上传进度条 + 格式校验提示 |

### 5.3 文档分块（Chunking）

| 项目 | 内容 |
|------|------|
| **功能描述** | 将解析后的文档智能分割为语义连贯的文档块（Chunk），每个块保留上下文元数据 |
| **用户价值** | 分块质量直接影响检索准确率，好的分块让 AI 能精准定位答案所在段落 |
| **输入** | 文档纯文本 + 文档结构信息（标题层级、段落边界） |
| **输出** | Chunk 列表，每个 Chunk 包含：text、chunk_index、page_number、section_title、tokens_count |
| **关键逻辑** | 分块策略按文档类型自适应：有结构标题→标题感知分块（512 tokens，重叠 64）；无结构文档→语义分块（基于句子嵌入相似度断点）；兜底→固定大小+重叠（384 tokens，重叠 64）。chunk_id 采用 `doc_id:chunk_index` 格式保证唯一性。 |
| **配置项** | chunk_size、chunk_overlap、分块策略选择（可在配置文件中切换） |

### 5.4 向量化与存储

| 项目 | 内容 |
|------|------|
| **功能描述** | 使用 bge-large-zh-v1.5 Embedding 模型将每个 Chunk 转为 1024 维向量，存入 pgvector |
| **用户价值** | 语义检索的基础——让计算机理解文本含义而非仅匹配关键词 |
| **输入** | Chunk 文本内容 |
| **输出** | 1024 维 float 向量，写入 pgvector 的 `document_chunks.embedding` 字段 |
| **关键逻辑** | Batch 处理（每批 32 条）提升 GPU 利用率；HNSW 索引（ef_construction=200, m=16）加速检索；索引在首次向量写入后异步构建。 |
| **向量索引** | `CREATE INDEX ON document_chunks USING hnsw (embedding vector_cosine_ops);` |
| **配置项** | Embedding batch size、索引类型（HNSW/IVFFlat）、索引参数 |

### 5.5 语义检索

| 项目 | 内容 |
|------|------|
| **功能描述** | 用户输入 query 后，向量化 query，在 pgvector 中执行余弦相似度搜索，返回 Top-K 相关 Chunk |
| **用户价值** | 核心搜索体验——毫秒级从海量文档中找到最相关内容 |
| **输入** | 用户 query 文本，K 值（默认 20） |
| **输出** | Top-K Chunk 列表，含：chunk_id、score、text、doc_id、section_title |
| **关键逻辑** | `SELECT * FROM document_chunks ORDER BY embedding <=> :query_vec LIMIT :k`；score 范围 [0,2]，值越小越相似；在返回前端前将 score 归一化为 [0,1] 相似度分数。 |
| **API 接口** | `POST /api/v1/search`（同步）|
| **延迟目标** | P50 < 200ms，P99 < 500ms |

### 5.6 LLM 生成回答

| 项目 | 内容 |
|------|------|
| **功能描述** | 将检索到的 Top-K Chunk 作为上下文，拼接 Prompt，调用 DeepSeek-V3 生成自然语言回答 |
| **用户价值** | 用户直接获得答案而非文档链接列表，效率提升 10x |
| **输入** | 用户 query + 检索结果（Top-N，N=3~5 经 Reranker 重排后）+ 对话历史（最近 5 轮） |
| **输出** | 流式（SSE）返回自然语言回答文本 |
| **关键逻辑** | Prompt 模板：System Prompt 固定「你是一个企业内部知识库助手，请仅基于提供的上下文回答。如果上下文中没有相关信息，请明确说『未找到相关信息』。请标注引用来源。」；User Prompt 拼接检索结果 + 用户问题。流式输出使用 Server-Sent Events（SSE），前端逐步渲染。 |
| **API 接口** | `POST /api/v1/chat/stream`（SSE 流式）|
| **延迟目标** | 首 Token < 1s，端到端 P95 < 5s |

### 5.7 对话上下文管理

| 项目 | 内容 |
|------|------|
| **功能描述** | 维持多轮对话的历史上下文，支持上下文窗口滑动 |
| **用户价值** | 用户可以追问、引用前文，自然延续对话 |
| **输入** | 当前 query + 对话 session_id |
| **输出** | 附带对话历史的 LLM 调用 |
| **关键逻辑** | 每轮对话记录保存到 `chat_sessions` 表和 `chat_messages` 表；上下文窗口限制最近 N 轮（默认 5 轮，可配置）；Token 超限时自动裁剪最早的历史消息。session 24 小时无活动自动过期。 |
| **API 接口** | `POST /api/v1/chat/new`（新建会话）、`POST /api/v1/chat/:session_id/message`（发送消息）|

---

## 6. 用户流程（User Flow）

### 6.1 管理员上传文档流程

```
用户（管理员）登录
    │
    ▼
进入首页 → 点击「上传文档」
    │
    ▼
进入上传页面
    │
    ▼
选择文件（拖拽/点击选择）
    │
    ├── 文件格式校验 ──❌ 格式不支持 → 显示错误提示，要求重选
    │
    ▼ ✅ 格式通过
上传文件到后端
    │
    ▼
后端解析文档 → 分块 → 向量化 → 存入 pgvector
    │
    ▼
返回上传成功结果（文档 ID、Chunk 数量、索引状态）
    │
    ▼
跳转到文档详情页，展示文档信息和索引状态
    │
    ▼
管理员可继续上传或返回首页
```

### 6.2 员工提问流程

```
用户（员工）登录
    │
    ▼
进入首页（对话界面）
    │
    ▼
在输入框输入问题
    │
    ├── 输入为空 → 不可提交，输入框提示「请输入您的问题」
    │
    ▼ ✅ 输入有效
点击发送（或 Enter）
    │
    ▼
前端显示用户消息，显示「正在思考...」加载状态
    │
    ▼
后端处理：
    ┌──────────────────────────────┐
    │ 1. 查询改写（Query Rewriting）│
    │ 2. 向量检索 Top-K=20         │
    │ 3. BM25 关键词检索 Top-K=20  │
    │ 4. RRF 融合排序              │
    │ 5. Reranker 重排 Top-3~5     │
    │ 6. 拼接 Prompt + LLM 生成    │
    └──────────────────────────────┘
    │
    ▼
流式返回 AI 回答（SSE）
    │
    ├── 前端逐字渲染回答
    │
    ▼
回答完成后，显示引用来源（文档名称、段落引用）
    │
    ▼
用户可：
    ├── 继续追问（同一会话）
    ├── 点击「有用/无用」反馈
    ├── 复制回答
    └── 新建会话开始新话题
```

### 6.3 核心目标完成路径

```
登录 → 提问 → 收到答案 → 点击「有用」反馈 → 继续提问或退出

用户留存路径：
登录 → 提问 → 答案准确 → 信任建立 → 日常使用 → 推荐给同事 → 留存
```

---

## 7. 页面结构设计

### 7.1 页面清单

| 页面名称 | 路由路径 | 页面作用 | 访问权限 |
|---------|---------|---------|---------|
| 登录页 | `/login` | 用户认证入口 | 未登录 |
| 注册页 | `/register` | 新用户注册 | 未登录 |
| 首页（对话页） | `/` | 核心对话交互页面，用户在此提问和获取回答 | 已登录 |
| 知识库管理页 | `/knowledge` | 文档列表、上传、删除、索引状态查看 | 已登录（管理员） |
| 文档上传页 | `/knowledge/upload` | 拖拽/选择上传文件 | 已登录（管理员） |
| 文档详情页 | `/knowledge/:id` | 单个文档的详细信息、Chunk 列表、索引状态 | 已登录 |
| 搜索页 | `/search` | 独立搜索页面，查看搜索结果和来源 | 已登录 |
| 设置页 | `/settings` | 个人设置、API Key 配置、偏好设置 | 已登录 |
| 管理后台 | `/admin` | 用户管理、系统配置、日志查看 | 已登录（超级管理员） |

### 7.2 页面跳转关系图

```
┌──────────┐     ┌──────────┐
│  登录页   │────▶│  注册页   │
│  /login   │     │ /register │
└────┬─────┘     └──────────┘
     │ 登录成功
     ▼
┌─────────────────────────────────────────────────┐
│                   首页（对话页）                    │
│                   /                              │
│  ┌──────────────────────────────────────────┐   │
│  │  导航栏：首页 | 知识库 | 搜索 | 设置 | 管理  │   │
│  └──────────────────────────────────────────┘   │
│  ┌──────────────────────────────────────────┐   │
│  │             对话消息列表                    │   │
│  │  [用户] 问题1                             │   │
│  │  [AI]   回答1 + 来源引用                   │   │
│  │  [用户] 追问2                             │   │
│  │  [AI]   回答2 + 来源引用                   │   │
│  └──────────────────────────────────────────┘   │
│  ┌──────────────────────────────────────────┐   │
│  │  输入框 [....................] [发送]     │   │
│  └──────────────────────────────────────────┘   │
└────────┬────────────────────────────────────────┘
         │
    ┌────┴────┬──────────┬──────────┬─────────┐
    ▼         ▼          ▼          ▼         ▼
┌────────┐ ┌────────┐ ┌────────┐ ┌────────┐ ┌────────┐
│知识库   │ │上传文档│ │搜索页  │ │设置页  │ │管理后台│
│/know-  │ │/know-  │ │/search │ │/sett-  │ │/admin  │
│ledge   │ │ledge/  │ │        │ │ings    │ │        │
│        │ │upload  │ │        │ │        │ │        │
└───┬────┘ └────────┘ └────────┘ └────────┘ └────────┘
    │
    ▼
┌──────────┐
│文档详情页 │
│/knowledge│
│/:id      │
└──────────┘
```

### 7.3 页面跳转逻辑说明

| 触发动作 | 源页面 | 目标页面 | 跳转条件 |
|---------|--------|---------|---------|
| 未登录访问任何页面 | 任意页面 | `/login` | 无有效 Token 时自动重定向 |
| 登录成功 | `/login` | `/` | JWT 验证通过 |
| 点击「知识库」导航 | `/` | `/knowledge` | 已登录 |
| 点击「上传文档」按钮 | `/knowledge` | `/knowledge/upload` | 已登录且有管理员权限 |
| 上传完成 | `/knowledge/upload` | `/knowledge/:id` | 上传成功返回文档 ID |
| 点击文档卡片 | `/knowledge` | `/knowledge/:id` | 文档 ID 有效 |
| 点击「搜索」导航 | `/` | `/search` | 已登录 |
| 点击「设置」导航 | `/` | `/settings` | 已登录 |
| 点击「管理」导航 | `/` | `/admin` | 已登录且角色为 super_admin |
| 对话中点击来源链接 | `/` | 新标签页打开文档详情 | 来源文档 ID 有效 |
| 点击「注销」 | 任意页面 | `/login` | 清除 Token 后跳转 |
| 注册成功 | `/register` | `/` | 自动登录后跳转 |

---

## 8. 前端页面原型（HTML Mock）

以下为关键页面的简化 HTML 原型，使用 Table/CSS 布局示意组件位置，供 Code Agent 直接参考实现。

### 8.1 登录页

```html
<!-- 登录页原型 /login -->
<!DOCTYPE html>
<html>
<head><title>知问 - 登录</title></head>
<body style="font-family: system-ui, sans-serif; margin: 0; background: #f5f5f5;">

<div style="max-width: 400px; margin: 100px auto; background: white; border-radius: 12px; padding: 40px; box-shadow: 0 2px 12px rgba(0,0,0,0.08);">

  <!-- Logo + 标题 -->
  <div style="text-align: center; margin-bottom: 32px;">
    <h1 style="font-size: 28px; margin: 0; color: #1a1a1a;">知问</h1>
    <p style="color: #666; margin: 8px 0 0;">企业智能知识库</p>
  </div>

  <!-- 表单区域 -->
  <div>
    <!-- 邮箱输入 -->
    <div style="margin-bottom: 16px;">
      <label style="display: block; font-size: 14px; color: #333; margin-bottom: 6px;">企业邮箱</label>
      <input type="email" placeholder="name@company.com"
             style="width: 100%; padding: 10px 12px; border: 1px solid #d9d9d9; border-radius: 6px; font-size: 14px; box-sizing: border-box;">
    </div>

    <!-- 密码输入 -->
    <div style="margin-bottom: 24px;">
      <label style="display: block; font-size: 14px; color: #333; margin-bottom: 6px;">密码</label>
      <input type="password" placeholder="请输入密码"
             style="width: 100%; padding: 10px 12px; border: 1px solid #d9d9d9; border-radius: 6px; font-size: 14px; box-sizing: border-box;">
    </div>

    <!-- 登录按钮 -->
    <button style="width: 100%; padding: 12px; background: #1677ff; color: white; border: none; border-radius: 6px; font-size: 16px; cursor: pointer;">
      登 录
    </button>

    <!-- 注册链接 -->
    <div style="text-align: center; margin-top: 16px;">
      <a href="/register" style="color: #1677ff; text-decoration: none; font-size: 14px;">还没有账号？立即注册</a>
    </div>

    <!-- SSO 提示 -->
    <div style="text-align: center; margin-top: 12px;">
      <span style="color: #999; font-size: 13px;">企业 SSO 登录将在后续版本支持</span>
    </div>
  </div>

  <!-- 底部版权 -->
  <div style="text-align: center; margin-top: 32px; color: #bbb; font-size: 12px;">
    © 2026 知问 · 企业知识库
  </div>
</div>

</body>
</html>
```

### 8.2 首页（对话页）

```html
<!-- 首页/对话页原型 / -->
<!DOCTYPE html>
<html>
<head><title>知问 - 智能问答</title></head>
<body style="font-family: system-ui, sans-serif; margin: 0; background: #fff;">

<!-- 顶部导航栏 -->
<div style="display: flex; align-items: center; height: 56px; border-bottom: 1px solid #e8e8e8; padding: 0 24px; background: #fff;">
  <div style="font-size: 20px; font-weight: bold; color: #1a1a1a; margin-right: 40px;">知问</div>
  <div style="display: flex; gap: 24px;">
    <a href="/" style="color: #1677ff; text-decoration: none; font-weight: 500;">首页</a>
    <a href="/knowledge" style="color: #666; text-decoration: none;">知识库</a>
    <a href="/search" style="color: #666; text-decoration: none;">搜索</a>
    <a href="/settings" style="color: #666; text-decoration: none;">设置</a>
  </div>
  <div style="margin-left: auto; display: flex; align-items: center; gap: 12px;">
    <span style="color: #666; font-size: 14px;">管理员</span>
    <div style="width: 32px; height: 32px; border-radius: 50%; background: #1677ff; color: white; display: flex; align-items: center; justify-content: center; font-size: 14px;">张</div>
  </div>
</div>

<!-- 对话主区域 -->
<div style="display: flex; height: calc(100vh - 56px);">

  <!-- 左侧：会话列表 -->
  <div style="width: 280px; border-right: 1px solid #e8e8e8; padding: 16px; background: #fafafa;">
    <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 16px;">
      <h3 style="margin: 0; font-size: 16px; color: #333;">对话历史</h3>
      <button style="background: #1677ff; color: white; border: none; border-radius: 6px; padding: 6px 12px; cursor: pointer; font-size: 13px;">+ 新建</button>
    </div>
    <div style="display: flex; flex-direction: column; gap: 4px;">
      <div style="padding: 10px 12px; background: #e6f4ff; border-radius: 6px; cursor: pointer;">
        <div style="font-size: 14px; color: #333; font-weight: 500;">报销流程咨询</div>
        <div style="font-size: 12px; color: #999;">2 小时前</div>
      </div>
      <div style="padding: 10px 12px; border-radius: 6px; cursor: pointer;">
        <div style="font-size: 14px; color: #333;">年假政策解读</div>
        <div style="font-size: 12px; color: #999;">昨天</div>
      </div>
      <div style="padding: 10px 12px; border-radius: 6px; cursor: pointer;">
        <div style="font-size: 14px; color: #333;">产品技术架构说明</div>
        <div style="font-size: 12px; color: #999;">3 天前</div>
      </div>
    </div>
  </div>

  <!-- 右侧：对话区域 -->
  <div style="flex: 1; display: flex; flex-direction: column;">

    <!-- 消息列表（可滚动） -->
    <div style="flex: 1; overflow-y: auto; padding: 24px;">
      <!-- 用户消息 -->
      <div style="display: flex; margin-bottom: 24px; justify-content: flex-end;">
        <div style="max-width: 70%;">
          <div style="background: #1677ff; color: white; padding: 12px 16px; border-radius: 12px 12px 4px 12px; font-size: 14px; line-height: 1.6;">
            公司的报销流程是什么？
          </div>
          <div style="font-size: 12px; color: #999; margin-top: 4px; text-align: right;">10:30</div>
        </div>
      </div>

      <!-- AI 消息 -->
      <div style="display: flex; margin-bottom: 24px;">
        <div style="max-width: 70%;">
          <div style="background: #f5f5f5; padding: 12px 16px; border-radius: 12px 12px 12px 4px; font-size: 14px; line-height: 1.8;">
            <p>公司报销流程如下：</p>
            <ol>
              <li>填写《费用报销单》（在 OA 系统「财务」模块下载）</li>
              <li>附上发票原件及相关审批邮件</li>
              <li>部门经理审批（1 个工作日内）</li>
              <li>财务部审核（2 个工作日内）</li>
              <li>出纳付款（审核通过后 3 个工作日内）</li>
            </ol>
            <p>报销额度：单笔 ≤ 5000 元由部门经理审批；> 5000 元需 VP 审批。</p>
          </div>
          <!-- 来源引用 -->
          <div style="margin-top: 8px; background: #fafafa; border: 1px solid #e8e8e8; border-radius: 6px; padding: 8px 12px;">
            <div style="font-size: 12px; color: #999; margin-bottom: 4px;">📎 来源</div>
            <div style="font-size: 13px; color: #1677ff; cursor: pointer;">财务管理制度_v3.2.pdf → 第 3 章 报销流程</div>
            <div style="font-size: 13px; color: #1677ff; cursor: pointer;">员工手册_2025.docx → 第 5 节 费用报销</div>
          </div>
          <div style="font-size: 12px; color: #999; margin-top: 4px;">10:30 · <span style="color: #1677ff; cursor: pointer;">👍 有用</span> · <span style="color: #999; cursor: pointer;">👎 无用</span></div>
        </div>
      </div>

      <!-- 正在思考... -->
      <div style="display: flex; margin-bottom: 24px;">
        <div style="background: #f5f5f5; padding: 12px 16px; border-radius: 12px 12px 12px 4px;">
          <span style="color: #999; font-size: 14px;">🤔 正在思考...</span>
        </div>
      </div>
    </div>

    <!-- 底部输入区域 -->
    <div style="border-top: 1px solid #e8e8e8; padding: 16px 24px;">
      <div style="display: flex; gap: 12px;">
        <textarea placeholder="请输入您的问题，如「公司的年假政策是什么？」"
                  style="flex: 1; padding: 10px 12px; border: 1px solid #d9d9d9; border-radius: 8px; font-size: 14px; resize: none; height: 44px; box-sizing: border-box; font-family: inherit;"
                  rows="1"></textarea>
        <button style="background: #1677ff; color: white; border: none; border-radius: 8px; padding: 0 24px; font-size: 15px; cursor: pointer; white-space: nowrap;">发送</button>
      </div>
      <div style="font-size: 12px; color: #bbb; margin-top: 8px; text-align: center;">
        知问基于 RAG 技术生成回答，请核对关键信息
      </div>
    </div>
  </div>
</div>

</body>
</html>
```

### 8.3 知识库管理页

```html
<!-- 知识库管理页原型 /knowledge -->
<!DOCTYPE html>
<html>
<head><title>知问 - 知识库管理</title></head>
<body style="font-family: system-ui, sans-serif; margin: 0; background: #f5f5f5;">

<!-- 导航栏（同上） -->
<div style="display: flex; align-items: center; height: 56px; border-bottom: 1px solid #e8e8e8; padding: 0 24px; background: #fff;">
  <div style="font-size: 20px; font-weight: bold; color: #1a1a1a; margin-right: 40px;">知问</div>
  <div style="display: flex; gap: 24px;">
    <a href="/" style="color: #666; text-decoration: none;">首页</a>
    <a href="/knowledge" style="color: #1677ff; text-decoration: none; font-weight: 500;">知识库</a>
    <a href="/search" style="color: #666; text-decoration: none;">搜索</a>
    <a href="/settings" style="color: #666; text-decoration: none;">设置</a>
  </div>
  <div style="margin-left: auto;"><!-- 用户头像 --></div>
</div>

<!-- 页面主体 -->
<div style="padding: 24px; max-width: 1200px; margin: 0 auto;">

  <!-- 页面头部 -->
  <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 24px;">
    <div>
      <h2 style="margin: 0; font-size: 22px; color: #1a1a1a;">知识库管理</h2>
      <p style="color: #666; font-size: 14px; margin: 4px 0 0;">共 32 篇文档 · 已索引 1,847 个 Chunk</p>
    </div>
    <a href="/knowledge/upload">
      <button style="background: #1677ff; color: white; border: none; border-radius: 6px; padding: 10px 20px; font-size: 14px; cursor: pointer;">+ 上传文档</button>
    </a>
  </div>

  <!-- 搜索/筛选栏 -->
  <div style="display: flex; gap: 12px; margin-bottom: 20px;">
    <input type="text" placeholder="搜索文档名称..."
           style="flex: 1; padding: 8px 12px; border: 1px solid #d9d9d9; border-radius: 6px; font-size: 14px;">
    <select style="padding: 8px 12px; border: 1px solid #d9d9d9; border-radius: 6px; font-size: 14px;">
      <option>全部类型</option>
      <option>PDF</option>
      <option>Word</option>
      <option>Markdown</option>
      <option>TXT</option>
    </select>
    <button style="background: #fff; border: 1px solid #d9d9d9; border-radius: 6px; padding: 8px 16px; cursor: pointer;">筛选</button>
  </div>

  <!-- 文档列表（表格样式） -->
  <div style="background: white; border-radius: 8px; overflow: hidden; box-shadow: 0 1px 4px rgba(0,0,0,0.04);">
    <!-- 表头 -->
    <div style="display: flex; padding: 12px 16px; background: #fafafa; border-bottom: 1px solid #e8e8e8; font-size: 13px; color: #666; font-weight: 500;">
      <div style="width: 40%;">文档名称</div>
      <div style="width: 12%;">类型</div>
      <div style="width: 12%;">Chunks</div>
      <div style="width: 14%;">上传时间</div>
      <div style="width: 10%;">状态</div>
      <div style="width: 12%;">操作</div>
    </div>

    <!-- 文档行 1 -->
    <div style="display: flex; padding: 14px 16px; border-bottom: 1px solid #f0f0f0; align-items: center; font-size: 14px;">
      <div style="width: 40%; color: #333;">
        <span style="cursor: pointer; color: #1677ff;" onclick="location.href='/knowledge/doc1'">📄 财务管理制度_v3.2.pdf</span>
      </div>
      <div style="width: 12%; color: #666;">PDF</div>
      <div style="width: 12%; color: #666;">128</div>
      <div style="width: 14%; color: #666;">2026-04-28</div>
      <div style="width: 10%;"><span style="background: #52c41a; color: white; padding: 2px 8px; border-radius: 4px; font-size: 12px;">已索引</span></div>
      <div style="width: 12%;">
        <button style="background: none; border: 1px solid #d9d9d9; border-radius: 4px; padding: 4px 8px; font-size: 12px; cursor: pointer;">重新索引</button>
        <button style="background: none; border: 1px solid #ff4d4f; border-radius: 4px; padding: 4px 8px; font-size: 12px; color: #ff4d4f; cursor: pointer; margin-left: 4px;">删除</button>
      </div>
    </div>

    <!-- 文档行 2 -->
    <div style="display: flex; padding: 14px 16px; border-bottom: 1px solid #f0f0f0; align-items: center; font-size: 14px;">
      <div style="width: 40%; color: #333;">
        <span style="cursor: pointer; color: #1677ff;" onclick="location.href='/knowledge/doc2'">📄 员工手册_2025.docx</span>
      </div>
      <div style="width: 12%; color: #666;">Word</div>
      <div style="width: 12%; color: #666;">256</div>
      <div style="width: 14%; color: #666;">2026-04-25</div>
      <div style="width: 10%;"><span style="background: #52c41a; color: white; padding: 2px 8px; border-radius: 4px; font-size: 12px;">已索引</span></div>
      <div style="width: 12%;">
        <button style="background: none; border: 1px solid #d9d9d9; border-radius: 4px; padding: 4px 8px; font-size: 12px; cursor: pointer;">重新索引</button>
        <button style="background: none; border: 1px solid #ff4d4f; border-radius: 4px; padding: 4px 8px; font-size: 12px; color: #ff4d4f; cursor: pointer; margin-left: 4px;">删除</button>
      </div>
    </div>

    <!-- 文档行 3 —— 索引中状态 -->
    <div style="display: flex; padding: 14px 16px; border-bottom: 1px solid #f0f0f0; align-items: center; font-size: 14px;">
      <div style="width: 40%; color: #333;">
        <span>📄 产品技术架构白皮书.md</span>
      </div>
      <div style="width: 12%; color: #666;">MD</div>
      <div style="width: 12%; color: #666;">-</div>
      <div style="width: 14%; color: #666;">2026-05-03</div>
      <div style="width: 10%;"><span style="background: #faad14; color: white; padding: 2px 8px; border-radius: 4px; font-size: 12px;">索引中</span></div>
      <div style="width: 12%;">
        <button style="background: none; border: 1px solid #d9d9d9; border-radius: 4px; padding: 4px 8px; font-size: 12px; cursor: pointer;" disabled>重新索引</button>
        <button style="background: none; border: 1px solid #ff4d4f; border-radius: 4px; padding: 4px 8px; font-size: 12px; color: #ff4d4f; cursor: pointer; margin-left: 4px;">删除</button>
      </div>
    </div>
  </div>

  <!-- 分页 -->
  <div style="display: flex; justify-content: center; margin-top: 20px; gap: 8px;">
    <button style="padding: 6px 12px; border: 1px solid #d9d9d9; border-radius: 4px; background: white; cursor: pointer;">‹</button>
    <button style="padding: 6px 12px; border: 1px solid #1677ff; border-radius: 4px; background: #1677ff; color: white; cursor: pointer;">1</button>
    <button style="padding: 6px 12px; border: 1px solid #d9d9d9; border-radius: 4px; background: white; cursor: pointer;">2</button>
    <button style="padding: 6px 12px; border: 1px solid #d9d9d9; border-radius: 4px; background: white; cursor: pointer;">3</button>
    <button style="padding: 6px 12px; border: 1px solid #d9d9d9; border-radius: 4px; background: white; cursor: pointer;">4</button>
    <button style="padding: 6px 12px; border: 1px solid #d9d9d9; border-radius: 4px; background: white; cursor: pointer;">›</button>
  </div>
</div>

</body>
</html>
```

### 8.4 文档上传页

```html
<!-- 文档上传页原型 /knowledge/upload -->
<!DOCTYPE html>
<html>
<head><title>知问 - 上传文档</title></head>
<body style="font-family: system-ui, sans-serif; margin: 0; background: #f5f5f5;">

<!-- 导航栏省略 -->

<div style="padding: 24px; max-width: 800px; margin: 0 auto;">
  <h2 style="font-size: 22px; color: #1a1a1a;">上传文档</h2>
  <p style="color: #666; font-size: 14px;">支持 PDF、Word、Markdown、TXT 格式，单文件最大 50MB</p>

  <!-- 拖拽上传区域 -->
  <div style="margin-top: 24px; border: 2px dashed #d9d9d9; border-radius: 12px; padding: 64px 24px; text-align: center; background: white; cursor: pointer;">
    <div style="font-size: 48px; color: #1677ff;">📄</div>
    <p style="font-size: 16px; color: #333; margin: 16px 0 8px;">点击或拖拽文件到此区域上传</p>
    <p style="font-size: 13px; color: #999;">支持 PDF / Word / Markdown / TXT</p>
    <button style="margin-top: 16px; background: #1677ff; color: white; border: none; border-radius: 6px; padding: 8px 24px; font-size: 14px; cursor: pointer;">选择文件</button>
  </div>

  <!-- 上传进度条（上传中显示） -->
  <div style="margin-top: 24px; background: white; border-radius: 8px; padding: 16px;">
    <div style="display: flex; justify-content: space-between; margin-bottom: 8px;">
      <span style="font-size: 14px; color: #333;">📄 财务管理制度_v3.2.pdf</span>
      <span style="font-size: 13px; color: #1677ff;">上传中 65%</span>
    </div>
    <div style="background: #f0f0f0; border-radius: 4px; height: 8px; overflow: hidden;">
      <div style="background: #1677ff; width: 65%; height: 100%; border-radius: 4px;"></div>
    </div>
    <div style="font-size: 12px; color: #999; margin-top: 4px;">正在解析文档...</div>
  </div>

  <!-- 上传完成提示 -->
  <div style="margin-top: 24px; background: #f6ffed; border: 1px solid #b7eb8f; border-radius: 8px; padding: 16px; display: none;">
    <span style="color: #52c41a; font-size: 14px;">✅ 上传成功！文档已进入索引队列，预计 1-2 分钟完成索引。</span>
  </div>
</div>

</body>
</html>
```

### 8.5 搜索页

```html
<!-- 搜索页原型 /search -->
<!DOCTYPE html>
<html>
<head><title>知问 - 搜索</title></head>
<body style="font-family: system-ui, sans-serif; margin: 0; background: #f5f5f5;">

<!-- 导航栏省略 -->

<div style="padding: 24px; max-width: 900px; margin: 0 auto;">
  <!-- 搜索框 -->
  <div style="display: flex; gap: 12px; margin-bottom: 24px;">
    <input type="text" placeholder="搜索知识库中的文档内容..."
           style="flex: 1; padding: 12px 16px; border: 1px solid #d9d9d9; border-radius: 8px; font-size: 16px;">
    <button style="background: #1677ff; color: white; border: none; border-radius: 8px; padding: 0 28px; font-size: 15px; cursor: pointer;">搜索</button>
  </div>

  <!-- 搜索结果 -->
  <div style="background: white; border-radius: 8px; padding: 24px;">
    <div style="font-size: 14px; color: #999; margin-bottom: 16px;">找到 8 个相关结果（0.23 秒）</div>

    <!-- 结果 1 -->
    <div style="padding: 16px 0; border-bottom: 1px solid #f0f0f0;">
      <div style="margin-bottom: 4px;">
        <span style="font-size: 16px; color: #1677ff; cursor: pointer; font-weight: 500;">年假天数根据工龄计算：满 1 年 5 天，满 10 年 10 天，满 20 年 15 天</span>
      </div>
      <div style="font-size: 14px; color: #666; line-height: 1.6;">
        ...根据《职工带薪年休假条例》，员工累计工作已满 1 年不满 10 年的，年休假 <em style="color: #1677ff; background: #e6f4ff;">5 天</em>；已满 10 年不满 20 年的，年休假 <em style="color: #1677ff; background: #e6f4ff;">10 天</em>...
      </div>
      <div style="font-size: 12px; color: #999; margin-top: 8px;">
        📎 来自：<span style="color: #1677ff; cursor: pointer;">员工手册_2025.docx</span> · 第 2 章 休假政策 · 相关度 96%
      </div>
    </div>

    <!-- 结果 2 -->
    <div style="padding: 16px 0; border-bottom: 1px solid #f0f0f0;">
      <div style="margin-bottom: 4px;">
        <span style="font-size: 16px; color: #1677ff; cursor: pointer; font-weight: 500;">休假申请需提前 3 个工作日提交审批</span>
      </div>
      <div style="font-size: 14px; color: #666; line-height: 1.6;">
        ...员工申请年休假需提前 <em style="color: #1677ff; background: #e6f4ff;">3 个工作日</em> 在 OA 系统中提交申请，经部门主管审批后方可休假...
      </div>
      <div style="font-size: 12px; color: #999; margin-top: 8px;">
        📎 来自：<span style="color: #1677ff; cursor: pointer;">人力资源管理制度.pdf</span> · 第 4 页 · 相关度 88%
      </div>
    </div>
  </div>
</div>

</body>
</html>
```

---

## 9. 数据结构设计

### 9.1 用户表（users）

```sql
CREATE TABLE users (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    email           VARCHAR(255) NOT NULL UNIQUE,
    password_hash   VARCHAR(255) NOT NULL,
    display_name    VARCHAR(100) NOT NULL,
    role            VARCHAR(20) NOT NULL DEFAULT 'user',  -- 'user' | 'admin' | 'super_admin'
    department      VARCHAR(100),
    is_active       BOOLEAN NOT NULL DEFAULT TRUE,
    created_at      TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at      TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_department ON users(department);
```

**说明**：role 字段控制页面访问权限。`user` 可访问对话和搜索页；`admin` 可访问知识库管理页；`super_admin` 可访问管理后台。SSO 集成时需要通过 `email` 字段匹配。

### 9.2 文档表（documents）

```sql
CREATE TABLE documents (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    title           VARCHAR(500) NOT NULL,
    file_type       VARCHAR(20) NOT NULL,     -- 'pdf' | 'docx' | 'md' | 'txt'
    file_size       BIGINT NOT NULL,          -- 字节
    file_path       VARCHAR(1000),            -- 本地存储路径或 S3 路径
    page_count      INTEGER,
    author          VARCHAR(200),
    department      VARCHAR(100),             -- 文档所属部门标签
    chunk_count     INTEGER DEFAULT 0,
    status          VARCHAR(20) NOT NULL DEFAULT 'pending',
                    -- 'pending' | 'processing' | 'indexed' | 'failed'
    error_message   TEXT,
    uploaded_by     UUID REFERENCES users(id),
    created_at      TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at      TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_documents_status ON documents(status);
CREATE INDEX idx_documents_department ON documents(department);
CREATE INDEX idx_documents_uploaded_by ON documents(uploaded_by);
```

**说明**：`status` 字段是文档索引状态的唯一真实来源。前端文档列表根据此字段显示状态标签。`file_path` 在本地部署场景下指向服务器文件系统，云部署场景指向 S3/MinIO。

### 9.3 文档块表（document_chunks）

```sql
CREATE TABLE document_chunks (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    doc_id          UUID NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
    chunk_index     INTEGER NOT NULL,          -- 在文档内的顺序
    text            TEXT NOT NULL,
    embedding       vector(1024),              -- bge-large-zh-v1.5 1024 维
    tokens_count    INTEGER,                   -- token 数，用于上下文窗口计算
    page_number     INTEGER,                   -- 来源页码（PDF/Word）
    section_title   VARCHAR(500),              -- 来源章节标题
    metadata        JSONB DEFAULT '{}',        -- 扩展元数据
    created_at      TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    
    UNIQUE(doc_id, chunk_index)
);

-- HNSW 向量索引
CREATE INDEX idx_chunks_embedding ON document_chunks 
    USING hnsw (embedding vector_cosine_ops) 
    WITH (m = 16, ef_construction = 200);

-- 用于按文档查询所有 chunk
CREATE INDEX idx_chunks_doc_id ON document_chunks(doc_id);
```

**说明**：`embedding` 列使用 pgvector 的 `vector(1024)` 类型。HNSW 索引的 `m=16, ef_construction=200` 是推荐的平衡参数，在查询速度与召回率之间取得良好平衡。`metadata` JSONB 字段用于存储未来扩展信息（如 OCR 坐标、表格结构等）。

### 9.4 对话会话表（chat_sessions）

```sql
CREATE TABLE chat_sessions (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id         UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    title           VARCHAR(200),              -- 对话标题（自动生成或用户命名）
    context_window  INTEGER DEFAULT 5,         -- 上下文轮数
    is_active       BOOLEAN DEFAULT TRUE,
    created_at      TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at      TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_sessions_user_id ON chat_sessions(user_id);
CREATE INDEX idx_sessions_active ON chat_sessions(is_active) WHERE is_active = TRUE;
```

**说明**：`title` 字段可在用户首次提问后由 LLM 自动生成（如「报销流程咨询」），或由用户手动命名。`is_active` 字段用于标识最近 24 小时内有活动的会话，用于「恢复最近对话」功能。

### 9.5 对话消息表（chat_messages）

```sql
CREATE TABLE chat_messages (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    session_id      UUID NOT NULL REFERENCES chat_sessions(id) ON DELETE CASCADE,
    role            VARCHAR(20) NOT NULL,      -- 'user' | 'assistant' | 'system'
    content         TEXT NOT NULL,
    tokens_count    INTEGER,                   -- 该消息的 token 数
    -- 检索相关
    retrieved_chunks UUID[] DEFAULT '{}',      -- 检索到的 chunk ID 列表
    reranked_chunks  UUID[] DEFAULT '{}',      -- 重排后使用的 chunk ID 列表
    retrieval_scores JSONB DEFAULT '{}',       -- 检索得分详情 {chunk_id: score}
    -- 评估相关
    user_rating     VARCHAR(10),               -- 'helpful' | 'unhelpful' | NULL
    latency_ms      INTEGER,                   -- 端到端延迟
    created_at      TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_messages_session_id ON chat_messages(session_id);
CREATE INDEX idx_messages_created_at ON chat_messages(created_at);
```

**说明**：`retrieved_chunks` 和 `reranked_chunks` 数组字段是评估检索准确率的关键数据来源。通过这些字段可以追溯每条 AI 回答的检索和重排链路，便于调试和评估。

### 9.6 AI 检索日志表（retrieval_logs）

```sql
CREATE TABLE retrieval_logs (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    query_text      TEXT NOT NULL,              -- 用户原始 query
    rewritten_query TEXT,                       -- 改写后的 query（如有）
    hyde_query      TEXT,                       -- HyDE 假设文档（如有）
    
    -- 检索链路
    vector_top_k    INTEGER DEFAULT 20,
    bm25_top_k      INTEGER DEFAULT 20,
    fusion_method   VARCHAR(20) DEFAULT 'rrf', -- 'rrf' | 'weighted'
    reranker_top_n  INTEGER DEFAULT 5,
    
    -- 检索结果
    total_chunks_found   INTEGER,
    used_chunk_ids       UUID[],
    retrieval_latency_ms INTEGER,              -- 检索阶段耗时
    reranker_latency_ms  INTEGER,              -- 重排阶段耗时
    llm_latency_ms       INTEGER,              -- LLM 生成耗时
    total_latency_ms     INTEGER,              -- 总耗时
    
    -- 准确率指标
    context_precision   FLOAT,                 -- RAGAS 指标（异步计算后回填）
    context_recall      FLOAT,
    answer_faithfulness FLOAT,
    answer_relevancy    FLOAT,
    
    user_id         UUID REFERENCES users(id),
    session_id      UUID REFERENCES chat_sessions(id),
    message_id      UUID REFERENCES chat_messages(id),
    created_at      TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_retrieval_logs_created_at ON retrieval_logs(created_at);
CREATE INDEX idx_retrieval_logs_user_id ON retrieval_logs(user_id);
```

**说明**：该表是性能监控和准确率评估的核心数据源。每个检索请求记录一条日志，包含完整链路的延迟和中间结果。RAGAS 评估指标在后台异步计算后回填到 `context_precision` 等字段。

---

## 10. 技术依赖说明

### 10.1 技术架构总览

```
[用户浏览器] → [Nginx] → [React + Vite 前端] → [FastAPI 后端] → [pgvector] → [Reranker] → [LLM]
                                                                   ↓
                                                            [PostgreSQL]
```

### 10.2 依赖清单

| 模块 | 技术选型 | 版本 | 用途 |
|------|---------|------|------|
| **前端框架** | React + Vite + Ant Design | React 18+ / Vite 5+ | SPA 页面构建、企业级 UI 组件 |
| **后端框架** | FastAPI | 0.110+ | REST API + SSE 流式响应 |
| **编程语言** | Python | 3.11~3.12 | AI 生态最佳语言 |
| **关系数据库** | PostgreSQL | 16 | 元数据、用户、会话存储 |
| **向量数据库** | pgvector（PostgreSQL 插件） | 最新 | 向量存储与相似度检索 |
| **Embedding 模型** | BAAI/bge-large-zh-v1.5 | 1024d | 文本向量化 |
| **Reranker 模型** | BAAI/bge-reranker-v2-m3 | Cross-Encoder | 检索结果重排序 |
| **主力 LLM** | DeepSeek-V3（API） | 最新 | 回答生成 |
| **备选 LLM** | Qwen2.5-72B（本地） | 最新 | 私有化场景 |
| **兜底 LLM** | GPT-4o-mini（API） | 最新 | 降级方案 |
| **RAG 编排** | LangChain | 0.3.x | Document Loader、Chat Model 抽象、LCEL |
| **RAG 核心** | 自建组件 | — | Chunker、Reranker、HyDE、Query Rewriter |
| **评估框架** | RAGAS | 最新 | 自动化评估准确率 |
| **可观测性** | LangSmith | — | 调用链路追踪、Token 监控 |
| **部署** | Docker Compose + GitHub Actions | — | 容器化部署与 CI/CD |
| **前端部署** | Nginx + Docker | — | 静态文件托管 |

### 10.3 重要约束

| 约束 | 说明 |
|------|------|
| ✅ **使用 LangChain 编排层（非全框架依赖）** | LangChain 仅用于 Document Loader、Chat Model 抽象、LCEL 管线串联和 LangSmith 追踪。核心 RAG 组件（Chunker、Reranker、HyDE、Query Rewriter）全部自建。 |
| ✅ **使用 pgvector 向量数据库** | 初期使用 pgvector 插件，与业务库共用 PostgreSQL。向量量 > 500 万时评估迁移 Milvus。 |
| ❌ **不使用 LlamaIndex** | 不叠加两套 RAG 框架抽象层。LangChain + 自建核心已覆盖所有场景。 |
| ✅ **使用 DeepSeek-V3 为主要 LLM** | API 调用，通过统一 OpenAI 接口封装。 |
| ✅ **使用 bge-large-zh-v1.5 为 Embedding 模型** | 本地 GPU 部署，1024 维向量。 |
| ✅ **使用 bge-reranker-v2-m3 为重排序模型** | 本地 GPU 部署，Cross-Encoder 架构。 |
| ✅ **使用 RAGAS 做自动化评估** | 每周自动运行，监控准确率指标。 |
| ✅ **使用 LangSmith 做可观测性** | 生产环境调用链追踪、Token 用量监控。 |
| ✅ **私有化部署** | Docker Compose 单机部署，企业数据不出域。 |

### 10.4 框架边界说明

```
✅ LangChain 负责：
   - Document Loaders（Confluence、Notion、SharePoint、PDF、Word...）
   - Chat Model 抽象（统一 DeepSeek / Qwen / GPT-4o 接口）
   - LCEL 声明式管线（串联组件）
   - LangSmith 追踪 + 评估（生产可观测性）
   - BaseRetriever 接口（让自定义 Retriever 兼容 LangChain 生态）

🏗️ 自建核心（框架不碰）：
   - Chunk 策略（分块大小、重叠、标题感知、语义分块）
   - Reranker 业务逻辑（召回分数融合规则）
   - Prompt 模板（领域知识注入、来源标注格式）
   - HyDE / Query Rewriting（检索优化策略）
   - 混合检索权重策略（RRF / 动态 α）
```

---

## 11. 风险分析

### 11.1 技术风险

| 风险项 | 描述 | 概率 | 影响 | 缓解措施 |
|--------|------|------|------|---------|
| **自建 RAG 核心组件调试难度高** | Chunker、Reranker、HyDE、Query Rewriter 均自建，初期可能需要大量调试才能达到预期效果 | 🟡 中 | 🟡 中 | 每个组件独立单元测试覆盖；Week 1-3 组件级测试；Week 5 集中准确率优化冲刺 |
| **LangChain 版本断裂** | LangChain 0.3.x 未来升级可能引入 API 不兼容变更 | 🟡 中 | 🟢 低 | 锁定 `langchain==0.3.x` 大版本；核心逻辑通过 BaseRetriever 子类/自定义 Runnable 封装，框架升级只需改编排代码 |
| **多 LLM 切换兼容性** | DeepSeek API 的接口格式与 OpenAI 标准有细微差异 | 🟢 低 | 🟡 中 | 使用统一 OpenAI SDK 封装层；每个 LLM 后端单独集成测试 |
| **流式输出稳定性** | SSE 长连接在高并发下可能断开或超时 | 🟡 中 | 🟡 中 | 实现自动重连机制；前端 SSE 断线重试 3 次；后端设置合理的超时时间 |

### 11.2 成本风险

| 风险项 | 描述 | 概率 | 影响 | 缓解措施 |
|--------|------|------|------|---------|
| **LLM API 费用超预算** | 初期查询量预估偏差大，实际 Token 消耗超出 $500/月预算 | 🟡 中 | 🟡 中 | 设置月度 Token 用量告警（$400 触发通知）；实现 Token 用量统计面板；配置降级方案（超量自动切到 GPT-4o-mini） |
| **GPU 资源闲置或不足** | Embedding/Reranker 共用 GPU，初期负载低但后期可能不够 | 🟢 低 | 🟡 中 | 使用 Docker Compose 资源限制；支持 CPU fallback（性能下降但可用）；预留 GPU 升级通道 |
| **存储成本增长** | 文档存储 + pgvector 索引随文档量线性增长 | 🟢 低 | 🟢 低 | 设置存储上限告警；定期清理未使用文档；归档策略 |

### 11.3 性能风险

| 风险项 | 描述 | 概率 | 影响 | 缓解措施 |
|--------|------|------|------|---------|
| **端到端延迟 P95 > 5s** | 检索 + Reranker + LLM 生成串行执行，总延迟可能超出目标 | 🟡 中 | 🔴 高 | 流式输出让首 Token 尽快到达；LLM 响应缓存（相同 query 命中缓存直接返回）；Reranker 只在 Top-20 上运行；性能基线周测试 |
| **高并发下 pgvector 性能下降** | 50 万+ 向量时 HNSW 索引构建和查询性能下降 | 🟡 中 | 🟡 中 | 使用 HNSW 索引（不要用 IVFFlat）；建立分区表策略；必要时增加只读副本 |
| **Embedding 推理成为瓶颈** | 批量索引时大量文档排队等待向量化 | 🟢 低 | 🟡 中 | Batch 处理（每批 32 条）；异步队列处理索引任务；GPU 推理 |

### 11.4 安全风险

| 风险项 | 描述 | 概率 | 影响 | 缓解措施 |
|--------|------|------|------|---------|
| **数据泄露** | 企业敏感文档可能被未授权用户访问 | 🟡 中 | 🔴 高 | RBAC 权限模型；文档级 ACL；全链路 TLS；所有 API 鉴权 |
| **Prompt 注入** | 用户通过恶意 query 让 LLM 输出受限内容或执行越权操作 | 🟡 中 | 🔴 高 | System Prompt 加固（明确禁止越权行为）；输入过滤（关键词黑名单）；输出校验（敏感信息检测） |
| **SSRF 攻击** | LLM 或 Embedding 服务可能被诱导向内网地址发起请求 | 🟢 低 | 🟡 中 | API 白名单配置；禁止内网 IP 范围；网络策略限制后端出站流量 |
| **依赖漏洞** | Python/npm 包引入已知安全漏洞 | 🟡 中 | 🟡 中 | Dependabot 自动扫描；每周 SCA 扫描；定期依赖升级 |

### 11.5 数据风险

| 风险项 | 描述 | 概率 | 影响 | 缓解措施 |
|--------|------|------|------|---------|
| **数据丢失** | PostgreSQL 或文件存储故障导致知识库数据丢失 | 🟢 低 | 🔴 高 | 定时备份策略（每日全量 + 每 6 小时增量）；备份文件异地存储；文档上传后保留原始文件 |
| **索引不一致** | 文档更新后索引未及时更新，用户获取过时信息 | 🟡 中 | 🟡 中 | 清空旧索引后重建；实现文档版本号机制；P2 增量更新 |
| **编码问题** | 中文文档编码不一致导致解析乱码 | 🟡 中 | 🟢 低 | 自动检测编码（chardet）；统一转换为 UTF-8；解析失败时提示用户检查文件编码 |

### 11.6 AI 幻觉风险

| 风险项 | 描述 | 概率 | 影响 | 缓解措施 |
|--------|------|------|------|---------|
| **LLM 编造答案** | 检索结果不充分时，LLM 自行编造看似合理但错误的回答 | 🟡 中 | 🔴 高 | System Prompt 强制要求「仅基于上下文回答」；上下文不足时输出「未找到相关信息」且有模板话术；来源引用强制展示 |
| **检索遗漏关键文档** | 向量检索未能召回回答所需的文档，导致回答不完整 | 🟡 中 | 🟡 中 | 混合检索（语义+关键词）双通道兜底；Top-K 设置为 20（充足候选量）；Reranker 保证最终 Top-3~5 质量 |
| **引用来源错误** | LLM 输出的引用标记与实际检索结果不匹配 | 🟡 中 | 🟡 中 | 引用标记在生成阶段硬编码绑定（非 LLM 自由生成）；展示原文段落供用户核对 |
| **领域术语理解偏差** | 企业特定术语被 LLM 按通用语义理解，产生错误答案 | 🟡 中 | 🟡 中 | 支持企业自定义术语词典（P2）；Prompt 中注入领域上下文；用户反馈闭环修正 |

---

## 12. 商业化设计

### 12.1 定价模型（三层结构）

| 版本 | 定价 | 用户数 | 核心功能 | 目标客户 |
|------|------|--------|---------|---------|
| **社区版** | 免费（开源） | 不限（自部署） | 基础 RAG 问答、文档上传、单用户 | 个人 / 小团队 / PoC |
| **企业版** | ¥15,000~50,000/年 | 100~500 人 | 全部 P0+P1 功能、用户管理、RBAC、技术支持 | 成长型企业 |
| **旗舰版** | ¥80,000~200,000/年 | 500~5000 人 | 全部功能、多数据源连接器、SSO、私有化部署支持、SLA | 中大型企业 / 合规高要求行业 |

### 12.2 付费点设计

| 付费点 | 社区版 | 企业版 | 旗舰版 |
|--------|-------|-------|-------|
| 用户数限制 | 不限（但无管理后台） | 100~500 | 500~5000 |
| 多数据源连接器 | ❌ | ❌ | ✅ Confluence/Notion/SharePoint |
| SSO/AD/LDAP 集成 | ❌ | ❌ | ✅ |
| 多租户/部门隔离 | ❌ | ❌ | ✅ |
| 审计日志导出 | ❌ | ✅ | ✅ |
| 技术支持响应 | ❌ 社区 | ⏰ 5x8 工单 | 🚨 7x24 专属 |
| SLA 保障 | 无 | 99.5% | 99.9% |
| 私有化部署支持 | 自行部署 | 部署指导 | 上门部署 + 运维支持 |

### 12.3 转化路径

```
免费下载/体验 → 安装社区版 → 使用 14 天
                        ↓
                用户数增长/需要更多功能
                        ↓
              联系销售 → 企业版试用 (7天)
                        ↓
                  付费购买
                        ↓
              升级到旗舰版（如需）
```

### 12.4 成本与利润分析（单客户估算）

| 成本项 | 企业版（500 人）月成本 |
|--------|---------------------|
| LLM API（DeepSeek-V3） | ~$270（1000 万 tokens/月）|
| 服务器（4C8G + GPU T4） | ~$150（云）/ ~$100（自建折旧）|
| 技术支持人力分摊 | ~$200 |
| **月总成本** | **~$520~670** |
| **年总成本** | **~$6,240~8,040** |
| **企业版年费** | **¥15,000~50,000（~$2,100~6,900）** |
| **利润率** | 取决于定价水平和客户规模。大客户（旗舰版）利润率更高。 |

---

## 13. 指标体系（KPI）

### 13.1 产品指标

| 指标 | 定义 | 计算方式 | 目标值 | 采集时间 |
|------|------|---------|--------|---------|
| **DAU（日活跃用户）** | 每天至少发起 1 次 query 的用户数 | 从 retrieval_logs 表按日期+用户去重 | 上线第 1 月 >= 30 人（30% 渗透率）| 每日 |
| **WAU（周活跃用户）** | 每周至少发起 1 次 query 的用户数 | 按周聚合 | 上线第 2 月 >= 100 人 | 每周 |
| **7 日留存率** | 注册后第 7 天仍有 query 的用户占比 | 按用户注册日 Cohort 分析 | >= 40% | 每周 |
| **30 日留存率** | 注册后第 30 天仍有 query 的用户占比 | 同上 | >= 20% | 月度 |
| **日均查询数 / 活跃用户** | 活跃用户平均每天提问次数 | 总 query 数 / DAU | >= 3 次/人/天 | 每日 |
| **付费转化率** | 试用用户转化为付费用户的比例 | 企业版试用→付费 / 试用总数 | >= 10% | 月度 |
| **NPS（净推荐值）** | 用户满意度调查 | 每月抽样调查 | >= 50 | 月度 |

### 13.2 质量指标

| 指标 | 定义 | 计算方式 | 目标值 | 采集时间 |
|------|------|---------|--------|---------|
| **Context Precision** | 检索结果中相关文档占比 | RAGAS 评估 | >= 0.85 | 每周 |
| **Context Recall** | 所有相关文档中被检索出的占比 | RAGAS 评估 | >= 0.90 | 每周 |
| **Answer Faithfulness** | 回答是否忠实于检索结果 | RAGAS 评估 | >= 0.90 | 每周 |
| **Answer Relevancy** | 回答与问题的相关性 | RAGAS 评估 | >= 0.85 | 每周 |
| **端到端准确率** | 综合准确率（复合指标） | 以上四项加权平均 | >= 90% | 每周 |
| **用户有用率** | 用户点击「有用」的比例 | 有用数 / (有用+无用) | >= 80% | 每日 |

### 13.3 性能指标

| 指标 | 定义 | 目标值 | 采集时间 |
|------|------|--------|---------|
| **检索延迟 P50** | 检索阶段耗时的中位数 | <= 200ms | 实时 |
| **检索延迟 P99** | 检索阶段耗时的 P99 | <= 500ms | 实时 |
| **端到端延迟 P50** | 从 query 到回答首 Token 的中位数 | <= 2s | 实时 |
| **端到端延迟 P95** | 从 query 到回答首 Token 的 P95 | <= 5s | 实时 |
| **LLM 首 Token 延迟** | LLM 开始输出了第一个 Token 的耗时 | <= 1s | 实时 |
| **系统可用性** | 服务可用时间占比 | >= 99.5% | 每日 |

### 13.4 追踪实现方式

```python
# 后端中间件伪代码 —— 自动记录检索日志
@router.post("/chat/stream")
async def chat_stream(request: ChatRequest):
    start_time = time.time()
    
    # 1. Query Rewriting
    rewritten = await query_rewriter.rewrite(request.query)
    
    # 2. Retrieve
    retrieval_start = time.time()
    results = await retriever.hybrid_search(rewritten, top_k=20)
    retrieval_latency = time.time() - retrieval_start
    
    # 3. Rerank
    rerank_start = time.time()
    reranked = await reranker.rerank(results, top_n=5)
    reranker_latency = time.time() - rerank_start
    
    # 4. LLM Generate
    llm_start = time.time()
    answer = await generator.stream(reranked, request.query)
    llm_latency = time.time() - llm_start
    
    # 5. Log retrieval metrics
    total_latency = time.time() - start_time
    await log_retrieval(
        query=request.query,
        rewritten=rewritten,
        retrieval_latency=retrieval_latency,
        reranker_latency=reranker_latency,
        llm_latency=llm_latency,
        total_latency=total_latency,
        user_id=current_user.id,
        session_id=request.session_id,
        message_id=message_id
    )
    
    yield answer
```

---

## 14. 与研发协作说明

### 14.1 交付给 Code Agent 的内容边界

| 交付物 | 包含内容 | 格式 | 负责人 |
|--------|---------|------|--------|
| **本 PRD** | 功能定义、用户流程、页面设计、数据结构、指标定义 | Markdown | 产品经理 |
| **HTML 原型** | 5 个关键页面的 HTML 原型（登录/首页/知识库/上传/搜索） | 内嵌 HTML | 产品经理 |
| **API 接口文档** | 所有 API 的请求/响应定义 | OpenAPI（由后端生成） | 后端开发 |
| **数据结构 DDL** | 6 张核心表的 DDL 语句 | SQL | 产品经理（本 PRD 中已提供） |
| **Prompt 模板** | System Prompt、Query Rewrite Prompt、HyDE Prompt | Python 字符串 | 后端开发 + PM |
| **评估脚本规范** | RAGAS 评估 pipeline 的输入/输出定义 | 伪代码 | 后端开发 |

### 14.2 Code Agent 需实现的核心模块

| 模块 | 说明 | 参考 PRD 章节 | 优先级 |
|------|------|--------------|--------|
| **后端项目骨架** | FastAPI 项目初始化、Docker Compose、CI/CD | 10 | P0 |
| **用户认证 API** | 注册/登录/Token 刷新 | 5.1 | P0 |
| **文档上传 + 解析 API** | 文件上传、PDF/Word/MD 解析 | 5.2 | P0 |
| **Chunker 模块** | 智能分块策略实现 | 5.3 | P0 |
| **Embedding + 向量存储** | bge-large-zh-v1.5 集成、pgvector 写入 | 5.4 | P0 |
| **检索 API** | 向量相似度搜索 | 5.5 | P0 |
| **LLM 生成 + 流式 API** | DeepSeek-V3 集成、SSE 流式输出 | 5.6 | P0 |
| **对话管理 API** | Session 管理、历史上下文 | 5.7 | P0 |
| **前端页面（5 个页面）** | 登录页、首页对话、知识库管理、上传页、搜索页 | 8 | P0 |
| **Reranker 集成** | bge-reranker-v2-m3 集成 | 6.2 | P1 |
| **混合检索** | 向量 + BM25 + RRF | 6.2 | P1 |
| **Query Rewriter** | LLM 查询改写 | 6.2 | P1 |
| **HyDE** | 假设文档检索 | 6.2 | P1 |
| **数据模型 + 迁移** | SQLAlchemy 模型 + Alembic 迁移 | 9 | P0 |
| **检索日志中间件** | 自动记录检索日志 | 13.4 | P1 |

### 14.3 开发优先级

```
Week 1: 项目骨架 + 用户认证 + 数据模型 + 前端初始化
Week 2: 文档上传 + 解析 + Chunker + Embedding + 向量存储
Week 3: 检索 API + LLM 生成 + 流式对话
Week 4: 前端完整界面（对话 + 知识库 + 上传 + 搜索）
          → MVP 可演示（Week 4 末）
Week 5: Reranker + 混合检索 + Query Rewriter + HyDE
          → 准确率优化冲刺（准确率 90%+）
Week 6: 前端完善 + 错误处理 + 空状态
Week 7: 测试 + 安全 + 文档
Week 8: 部署 + 上线
```

### 14.4 验收标准

| 验收项 | 标准 |
|--------|------|
| 用户可注册/登录 | 全流程可用，Token 过期正确处理 |
| 上传 PDF/Word/MD/TXT | 4 种格式均可正确解析文本内容 |
| 分块结果合理 | 分块不丢失内容，标题感知分块正确保留层级 |
| 检索返回相关结果 | 搜索已有文档内容可返回 Top-5 相关 Chunk |
| LLM 生成回答 | 基于检索结果正确回答，流式输出正常 |
| 来源标注 | 回答下方展示引用文档名称和段落 |
| 前端交互流畅 | 页面切换 < 200ms，流式渲染无卡顿 |
| 多轮对话 | 上下文保持正常，追问可引用前文 |
| 端到端准确率 | RAGAS 评估 >= 90%（Week 5 验收） |

---

## 附录 A：版本记录

| 版本 | 日期 | 修改人 | 修改内容 |
|------|------|--------|---------|
| v1.0 | 2026-05-04 | PM | 初始版本，基于 CTO 技术规划文档生成完整 PRD |

## 附录 B：术语表

| 术语 | 说明 |
|------|------|
| RAG | Retrieval-Augmented Generation，检索增强生成 |
| Reranker | 重排序模型，对初筛结果重新评分排序 |
| HyDE | Hypothetical Document Embeddings，假设文档嵌入 |
| pgvector | PostgreSQL 向量检索插件 |
| Embedding | 将文本转为向量表示 |
| Chunk | 文档分块，是检索的最小粒度单元 |
| RRF | Reciprocal Rank Fusion，倒数排名融合算法 |
| SSE | Server-Sent Events，服务端推送事件 |
| BM25 | 经典关键词检索算法 |
| RAGAS | RAG Assessment，RAG 系统自动化评估框架 |
