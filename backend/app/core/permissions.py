# ============================================
# 文件作用：权限控制模块
# 基于角色的访问控制（RBAC）模型
# 不同角色拥有不同的页面和 API 访问权限
# ============================================

from fastapi import Depends
from app.models.user import User
from app.core.auth import get_current_user
from app.core.exceptions import ForbiddenException


# ==================== 角色定义 ====================
# 'user': 普通员工 — 可访问对话和搜索页
# 'admin': 文档管理员 — 可访问知识库管理页
# 'super_admin': 超级管理员 — 可访问管理后台

ROLE_HIERARCHY = {
    "user": 0,
    "admin": 1,
    "super_admin": 2,
}


def require_role(min_role: str):
    """
    角色权限验证装饰器
    用于限制 API 访问权限，只有角色等级 >= min_role 的用户才能访问

    角色等级：user < admin < super_admin
    admin 可以访问 admin 和 user 的资源
    super_admin 可以访问所有资源

    Args:
        min_role: 最低需要的角色

    Returns:
        FastAPI 依赖函数

    Usage:
        @router.get("/admin/users")
        async def list_users(current_user: User = Depends(require_role("super_admin"))):
            ...
    """
    async def role_checker(current_user: User = Depends(get_current_user)) -> User:
        user_level = ROLE_HIERARCHY.get(current_user.role, -1)
        required_level = ROLE_HIERARCHY.get(min_role, 0)

        if user_level < required_level:
            raise ForbiddenException(f"需要 {min_role} 及以上权限")

        return current_user

    return role_checker


async def get_admin_user(current_user: User = Depends(get_current_user)) -> User:
    """
    验证当前用户是否为管理员

    Returns:
        User 对象

    Raises:
        ForbiddenException: 非管理员用户
    """
    if current_user.role not in ("admin", "super_admin"):
        raise ForbiddenException("需要管理员权限")
    return current_user
