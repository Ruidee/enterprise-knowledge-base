# ============================================
# 文件作用：数据库 Session 管理
# 为什么需要：封装异步数据库会话的创建、使用和关闭
#             确保每个请求使用独立的 session，请求结束后自动关闭
# ============================================

from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from app.config import settings

# ==== 创建异步数据库引擎 ====
# asyncpg 是 PostgreSQL 的异步驱动，性能优于 psycopg2
engine = create_async_engine(
    settings.DATABASE_URL,
    echo=settings.DEBUG,          # 调试模式下打印 SQL 语句
    pool_size=20,                 # 连接池大小
    max_overflow=10,              # 最大溢出连接数
    pool_pre_ping=True,           # 连接前检查是否有效
)

# ==== 异步 Session 工厂 ====
AsyncSessionLocal = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,       # 提交后不自动过期，避免懒加载问题
)


async def get_db() -> AsyncSession:
    """
    获取数据库 Session 的异步生成器
    用于 FastAPI 依赖注入，确保每个请求使用独立 session
    请求结束后自动关闭 session

    Yields:
        AsyncSession: 数据库会话实例
    """
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()
