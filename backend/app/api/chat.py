# ============================================
# 文件作用：对话 API 路由
# 实现提问（流式 SSE）、会话管理、历史查询
# ============================================

import uuid
import json
from fastapi import APIRouter, Depends, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.schemas import (
    ChatSessionCreate, ChatSessionResponse,
    ChatAskRequest, ChatHistoryResponse,
)
from app.models.user import User
from app.services.chat_service import ChatService
from app.core.auth import get_current_user
from app.api.deps import DBSession

router = APIRouter()


@router.post("/sessions", response_model=ChatSessionResponse)
async def create_session(
    body: ChatSessionCreate,
    db: AsyncSession = DBSession,
    current_user: User = Depends(get_current_user),
):
    """
    创建新的对话会话

    Args:
        body: 会话创建信息（可选标题）
        db: 数据库会话
        current_user: 当前登录用户

    Returns:
        新创建的会话信息
    """
    service = ChatService(db)
    session = await service.create_session(
        user_id=current_user.id,
        title=body.title,
    )
    return ChatSessionResponse(
        id=session.id,
        title=session.title,
        context_window=session.context_window,
        is_active=session.is_active,
        created_at=session.created_at,
        updated_at=session.updated_at,
        message_count=0,
    )


@router.get("/sessions", response_model=list[ChatSessionResponse])
async def list_sessions(
    db: AsyncSession = DBSession,
    current_user: User = Depends(get_current_user),
):
    """
    获取用户的所有对话会话列表

    Args:
        db: 数据库会话
        current_user: 当前登录用户

    Returns:
        会话列表（按更新时间降序）
    """
    service = ChatService(db)
    sessions = await service.list_sessions(current_user.id)
    return [
        ChatSessionResponse(
            id=s.id,
            title=s.title,
            context_window=s.context_window,
            is_active=s.is_active,
            created_at=s.created_at,
            updated_at=s.updated_at,
            message_count=len(s.messages) if s.messages else 0,
        )
        for s in sessions
    ]


@router.post("/ask")
async def ask(
    body: ChatAskRequest,
    db: AsyncSession = DBSession,
    current_user: User = Depends(get_current_user),
):
    """
    提问 — 流式回答（SSE）

    使用 Server-Sent Events（SSE）实现流式输出
    前端通过 EventSource 或 fetch + ReadableStream 接收

    流式格式：
    data: {"token": "回答的..."}
    data: {"token": "一段文本"}
    data: {"done": true}

    Args:
        body: 提问请求（session_id + query）
        db: 数据库会话
        current_user: 当前登录用户

    Returns:
        StreamingResponse（SSE 格式）
    """
    service = ChatService(db)

    async def event_generator():
        try:
            async for token in service.ask_stream(
                session_id=body.session_id,
                query=body.query,
                user_id=current_user.id,
            ):
                yield f"data: {json.dumps({'token': token, 'done': False})}\n\n"

            yield f"data: {json.dumps({'token': '', 'done': True})}\n\n"
        except Exception as e:
            yield f"data: {json.dumps({'error': str(e), 'done': True})}\n\n"

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",  # 禁用 Nginx 缓冲，确保流式效果
        },
    )


@router.get("/history", response_model=ChatHistoryResponse)
async def get_chat_history(
    session_id: uuid.UUID = Query(..., description="对话会话 ID"),
    db: AsyncSession = DBSession,
    current_user: User = Depends(get_current_user),
):
    """
    获取对话历史

    Args:
        session_id: 会话 ID
        db: 数据库会话
        current_user: 当前登录用户

    Returns:
        会话消息列表
    """
    from sqlalchemy import select
    from app.models.chat import ChatMessage, ChatSession

    # 校验会话归属
    result = await db.execute(
        select(ChatSession).where(
            ChatSession.id == session_id,
            ChatSession.user_id == current_user.id,
        )
    )
    session = result.scalar_one_or_none()
    if not session:
        from app.core.exceptions import NotFoundException
        raise NotFoundException("对话会话不存在")

    # 获取消息
    msg_result = await db.execute(
        select(ChatMessage)
        .where(ChatMessage.session_id == session_id)
        .order_by(ChatMessage.created_at)
    )
    messages = msg_result.scalars().all()

    return ChatHistoryResponse(
        session_id=session_id,
        messages=[
            {
                "id": str(msg.id),
                "role": msg.role,
                "content": msg.content,
                "created_at": msg.created_at.isoformat(),
            }
            for msg in messages
        ],
    )
