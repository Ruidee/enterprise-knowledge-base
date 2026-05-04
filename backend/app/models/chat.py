# ============================================
# 文件作用：对话模型 — 会话和消息
# 对应 PRD 9.4 节 chat_sessions 表和 9.5 节 chat_messages 表
# ============================================

import uuid
from datetime import datetime
from sqlalchemy import String, Integer, Text, Boolean, DateTime, ForeignKey, func
from sqlalchemy.dialects.postgresql import UUID, JSONB, ARRAY
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.db.base import Base


class ChatSession(Base):
    """
    对话会话表
    每个会话包含多轮对话消息
    title 可由 LLM 自动生成或用户手动命名
    is_active 标志最近 24 小时有活动的会话
    """
    __tablename__ = "chat_sessions"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    title: Mapped[str | None] = mapped_column(String(200), nullable=True)
    context_window: Mapped[int] = mapped_column(Integer, default=5)  # 上下文轮数
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    # 关系
    user = relationship("User", back_populates="chat_sessions")
    messages = relationship(
        "ChatMessage", back_populates="session",
        cascade="all, delete-orphan", lazy="selectin",
        order_by="ChatMessage.created_at"
    )


class ChatMessage(Base):
    """
    对话消息表
    存储用户和 AI 的每一条对话消息
    retrieved_chunks 和 reranked_chunks 是评估检索准确率的关键数据
    """
    __tablename__ = "chat_messages"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    session_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("chat_sessions.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    role: Mapped[str] = mapped_column(
        String(20), nullable=False
    )  # 'user' | 'assistant' | 'system'
    content: Mapped[str] = mapped_column(Text, nullable=False)
    tokens_count: Mapped[int | None] = mapped_column(Integer, nullable=True)

    # 检索链路追踪 — 追溯每条 AI 回答的检索和重排链路
    retrieved_chunks: Mapped[list | None] = mapped_column(
        ARRAY(UUID(as_uuid=True)), default=list
    )
    reranked_chunks: Mapped[list | None] = mapped_column(
        ARRAY(UUID(as_uuid=True)), default=list
    )
    retrieval_scores: Mapped[dict] = mapped_column(
        JSONB, default=dict
    )

    # 用户反馈
    user_rating: Mapped[str | None] = mapped_column(
        String(10), nullable=True
    )  # 'helpful' | 'unhelpful' | None
    latency_ms: Mapped[int | None] = mapped_column(Integer, nullable=True)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), index=True
    )

    # 关系
    session = relationship("ChatSession", back_populates="messages")
