# ============================================
# 文件作用：API 路由 — 版本 v1
# 所有 v1 API 的集中注册
# 包含：认证、文档管理、对话、搜索
# ============================================

from fastapi import APIRouter

from app.api.auth import router as auth_router
from app.api.documents import router as documents_router
from app.api.chat import router as chat_router
from app.api.search import router as search_router

# ==== v1 路由 ====
router = APIRouter(prefix="/api/v1")

router.include_router(auth_router, prefix="/auth", tags=["认证"])
router.include_router(documents_router, prefix="/documents", tags=["文档管理"])
router.include_router(chat_router, prefix="/chat", tags=["对话"])
router.include_router(search_router, prefix="/search", tags=["搜索"])
