# ============================================
# 文件作用：独立搜索 API 路由
# 不经过 LLM 生成，直接返回检索到的文档块
# ============================================

import time
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.schemas import SearchRequest, SearchResponse, SearchResultItem
from app.models.user import User
from app.services.chat_service import ChatService
from app.core.auth import get_current_user
from app.api.deps import DBSession

router = APIRouter()


@router.post("/", response_model=SearchResponse)
async def search(
    body: SearchRequest,
    db: AsyncSession = DBSession,
    current_user: User = Depends(get_current_user),
):
    """
    独立搜索 — 直接返回检索结果，不经过 LLM 生成

    适用于：
    - 用户只想搜索文档内容，不需要 AI 总结
    - 搜索结果页展示
    - 调试和验证检索效果

    Args:
        body: 搜索请求（query + top_k）
        db: 数据库会话
        current_user: 当前登录用户

    Returns:
        搜索结果列表，包含相关度和来源信息
    """
    start = time.time()
    service = ChatService(db)
    results = await service.search(body.query, top_k=body.top_k)
    latency = int((time.time() - start) * 1000)

    return SearchResponse(
        results=[
            SearchResultItem(
                chunk_id=r.chunk_id,
                doc_id=r.doc_id,
                text=r.text[:500] + ("..." if len(r.text) > 500 else ""),
                score=r.score,
                section_title=r.section_title,
                page_number=r.page_number,
                doc_title=r.doc_title or "未知文档",
            )
            for r in results
        ],
        total=len(results),
        query=body.query,
        latency_ms=latency,
    )
