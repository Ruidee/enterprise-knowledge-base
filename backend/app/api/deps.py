# ============================================
# 文件作用：API 依赖注入
# 集中管理 FastAPI 路由的公共依赖
# ============================================

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.session import get_db
from app.core.auth import get_current_user
from app.models.user import User

# 常用依赖组合
DBSession = Depends(get_db)
CurrentUser = Depends(get_current_user)
