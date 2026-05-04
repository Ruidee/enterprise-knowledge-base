# ============================================
# 文件作用：JWT 认证模块
# 实现邮箱密码登录、Token 签发与验证、密码哈希
# 密码使用 bcrypt 算法哈希存储（单向加密，不可逆）
# ============================================

from datetime import datetime, timedelta, timezone
from typing import Optional
from jose import JWTError, jwt
from passlib.context import CryptContext
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.config import settings
from app.db.session import get_db
from app.models.user import User
from app.core.exceptions import UnauthorizedException

# ==== 密码上下文 ====
# bcrypt 是业内推荐的安全哈希算法
# 自动处理 salt 生成和验证
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# ==== Bearer Token 认证方案 ====
security = HTTPBearer()


def hash_password(password: str) -> str:
    """
    对明文密码进行 bcrypt 哈希

    为什么用 bcrypt：
    - 自动加盐，相同的密码每次哈希结果不同
    - 计算速度可调节（默认 12 轮），暴力破解成本极高
    - 现代 GPU 对 bcrypt 的加速效果有限

    Args:
        password: 明文密码

    Returns:
        bcrypt 哈希字符串（格式: $2b$12$...）
    """
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    验证密码是否匹配哈希

    Args:
        plain_password: 用户输入的明文密码
        hashed_password: 数据库中存储的哈希值

    Returns:
        True 如果密码匹配
    """
    return pwd_context.verify(plain_password, hashed_password)


def create_access_token(user_id: str, role: str) -> str:
    """
    创建 JWT Access Token

    Token 载荷包含：
    - sub: 用户 ID
    - role: 用户角色
    - exp: 过期时间（默认 24 小时）
    - type: Token 类型（'access'）

    Args:
        user_id: 用户 UUID 字符串
        role: 用户角色

    Returns:
        JWT Token 字符串
    """
    expire = datetime.now(timezone.utc) + timedelta(
        minutes=settings.JWT_ACCESS_TOKEN_EXPIRE_MINUTES
    )
    to_encode = {
        "sub": user_id,
        "role": role,
        "exp": expire,
        "type": "access",
    }
    return jwt.encode(to_encode, settings.JWT_SECRET_KEY, algorithm=settings.JWT_ALGORITHM)


def create_refresh_token(user_id: str) -> str:
    """
    创建 JWT Refresh Token
    用于在 Access Token 过期后获取新的 Access Token
    过期时间比 Access Token 长（默认 7 天）

    Args:
        user_id: 用户 UUID 字符串

    Returns:
        Refresh Token 字符串
    """
    expire = datetime.now(timezone.utc) + timedelta(
        days=settings.JWT_REFRESH_TOKEN_EXPIRE_DAYS
    )
    to_encode = {
        "sub": user_id,
        "exp": expire,
        "type": "refresh",
    }
    return jwt.encode(to_encode, settings.JWT_SECRET_KEY, algorithm=settings.JWT_ALGORITHM)


def decode_token(token: str) -> dict:
    """
    解码并验证 JWT Token

    Args:
        token: JWT Token 字符串

    Returns:
        解码后的 payload 字典

    Raises:
        UnauthorizedException: Token 无效或已过期
    """
    try:
        payload = jwt.decode(
            token,
            settings.JWT_SECRET_KEY,
            algorithms=[settings.JWT_ALGORITHM],
        )
        return payload
    except JWTError:
        raise UnauthorizedException("Token 无效或已过期")


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: AsyncSession = Depends(get_db),
) -> User:
    """
    从 JWT Token 中解析当前用户
    用于 FastAPI 依赖注入，保护需要认证的路由

    工作流程：
    1. 从请求头提取 Bearer Token
    2. 解码 Token 获取用户 ID
    3. 从数据库查询用户
    4. 验证用户是否激活

    Args:
        credentials: HTTP Bearer Token 凭证
        db: 数据库会话

    Returns:
        User 对象

    Raises:
        UnauthorizedException: 用户不存在或已停用
    """
    payload = decode_token(credentials.credentials)
    user_id = payload.get("sub")
    if not user_id:
        raise UnauthorizedException("Token 中缺少用户信息")

    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()

    if not user:
        raise UnauthorizedException("用户不存在")
    if not user.is_active:
        raise UnauthorizedException("用户已停用")

    return user
