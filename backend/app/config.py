# ============================================
# 文件作用：应用配置管理
# 为什么需要：集中管理所有配置项，支持环境变量覆盖
#             使用 Pydantic Settings 实现类型安全的配置
# ============================================

from pydantic_settings import BaseSettings
from typing import Optional
import os


class Settings(BaseSettings):
    """
    应用配置类
    所有配置项均可通过环境变量覆盖，优先级：环境变量 > .env 文件 > 默认值
    """

    # ---- 应用基础配置 ----
    APP_NAME: str = "知问 KnowQuery"
    APP_VERSION: str = "0.1.0"
    DEBUG: bool = False

    # ---- 数据库配置 ----
    # PostgreSQL 连接字符串，格式: postgresql+asyncpg://user:pass@host:port/db
    DATABASE_URL: str = "postgresql+asyncpg://kb_user:changeme@localhost:5432/kb"

    # ---- JWT 认证配置 ----
    JWT_SECRET_KEY: str = "your-secret-key-change-in-production"
    JWT_ALGORITHM: str = "HS256"
    JWT_ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440  # 24 小时
    JWT_REFRESH_TOKEN_EXPIRE_DAYS: int = 7       # 7 天

    # ---- LLM 配置（DeepSeek-V3 / OpenAI 兼容接口） ----
    LLM_API_KEY: str = ""
    LLM_BASE_URL: str = "https://api.deepseek.com/v1"  # DeepSeek API 地址
    LLM_MODEL: str = "deepseek-chat"                    # 模型名称
    LLM_MAX_TOKENS: int = 4096                          # 最大输出 token 数
    LLM_TEMPERATURE: float = 0.3                        # 生成温度，偏低以保持事实性

    # ---- Embedding 模型配置 ----
    # bge-large-zh-v1.5 是中文场景 SOTA 的 Embedding 模型，1024 维
    EMBEDDING_MODEL: str = "BAAI/bge-large-zh-v1.5"
    EMBEDDING_BATCH_SIZE: int = 32     # 批处理大小，提升 GPU 利用率
    EMBEDDING_DIMENSION: int = 1024    # 向量维度

    # ---- Reranker 模型配置 ----
    RERANKER_MODEL: str = "BAAI/bge-reranker-v2-m3"

    # ---- 分块策略配置 ----
    CHUNK_SIZE: int = 512          # 默认分块大小（tokens）
    CHUNK_OVERLAP: int = 64        # 分块重叠大小（tokens），避免关键信息在边界丢失

    # ---- 检索配置 ----
    RETRIEVAL_TOP_K: int = 20      # 初筛 Top-K，给 Reranker 充足候选
    RERANKER_TOP_N: int = 5        # 重排后保留 Top-N 送入 LLM
    HYBRID_SEARCH_ALPHA: float = 0.5  # 混合检索权重（向量 vs BM25）

    # ---- 对话配置 ----
    CONTEXT_WINDOW_SIZE: int = 5   # 上下文保留轮数
    SESSION_EXPIRE_HOURS: int = 24  # 会话过期时间

    # ---- 速率限制 ----
    RATE_LIMIT_PER_MINUTE: int = 30  # 每分钟最大请求数

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False


# 全局单例配置
settings = Settings()
