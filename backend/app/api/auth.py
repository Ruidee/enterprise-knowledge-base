# ============================================
# 文件作用：认证 API 路由
# 实现用户注册、登录、Token 刷新、登出
# ============================================

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.schemas import (
    UserRegister, UserLogin, TokenResponse, TokenRefresh, UserResponse,
)
from app.models.user import User
from app.core.auth import (
    hash_password, verify_password,
    create_access_token, create_refresh_token, decode_token,
    get_current_user,
)
from app.core.exceptions import UnauthorizedException, BadRequestException
from app.api.deps import DBSession

router = APIRouter()


@router.post("/register", response_model=UserResponse)
async def register(body: UserRegister, db: AsyncSession = DBSession):
    """
    用户注册
    创建新用户，密码使用 bcrypt 哈希存储

    Args:
        body: 注册信息（邮箱、密码、显示名称、部门）
        db: 数据库会话

    Returns:
        新创建的用户信息

    Raises:
        BadRequestException: 邮箱已被注册
    """
    # 检查邮箱是否已注册
    result = await db.execute(select(User).where(User.email == body.email))
    if result.scalar_one_or_none():
        raise BadRequestException("该邮箱已被注册")

    # 创建用户
    user = User(
        email=body.email,
        password_hash=hash_password(body.password),
        display_name=body.display_name,
        department=body.department,
    )
    db.add(user)
    await db.flush()
    await db.refresh(user)

    return user


@router.post("/login", response_model=TokenResponse)
async def login(body: UserLogin, db: AsyncSession = DBSession):
    """
    用户登录
    验证邮箱密码，返回 JWT Token 对

    Args:
        body: 登录信息（邮箱、密码）
        db: 数据库会话

    Returns:
        access_token（24h 过期）+ refresh_token（7d 过期）

    Raises:
        UnauthorizedException: 邮箱或密码错误
    """
    result = await db.execute(select(User).where(User.email == body.email))
    user = result.scalar_one_or_none()

    if not user or not verify_password(body.password, user.password_hash):
        raise UnauthorizedException("邮箱或密码错误")

    if not user.is_active:
        raise UnauthorizedException("用户已停用")

    # 生成 Token
    access_token = create_access_token(str(user.id), user.role)
    refresh_token = create_refresh_token(str(user.id))

    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
    )


@router.post("/refresh", response_model=TokenResponse)
async def refresh_token(body: TokenRefresh, db: AsyncSession = DBSession):
    """
    刷新 Token
    使用 Refresh Token 获取新的 Access Token

    Args:
        body: refresh_token
        db: 数据库会话

    Returns:
        新的 Token 对
    """
    payload = decode_token(body.refresh_token)
    if payload.get("type") != "refresh":
        raise UnauthorizedException("无效的 Refresh Token")

    user_id = payload.get("sub")
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()

    if not user or not user.is_active:
        raise UnauthorizedException("用户不存在或已停用")

    access_token = create_access_token(str(user.id), user.role)
    new_refresh_token = create_refresh_token(str(user.id))

    return TokenResponse(
        access_token=access_token,
        refresh_token=new_refresh_token,
    )


@router.post("/logout")
async def logout(current_user=Depends(get_current_user)):
    """
    退出登录
    当前为无状态 JWT，客户端清除 Token 即可
    如有黑名单需求可在 P2 版本实现

    Args:
        current_user: 当前登录用户

    Returns:
        登出成功消息
    """
    return {"message": "登出成功"}


@router.get("/me", response_model=UserResponse)
async def get_me(current_user=Depends(get_current_user)):
    """
    获取当前用户信息

    Returns:
        当前登录用户的详细信息
    """
    return current_user
