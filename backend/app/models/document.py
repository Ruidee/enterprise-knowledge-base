# ============================================
# 文件作用：文档模型
# 对应 PRD 9.2 节 documents 表设计
# status 字段是文档索引状态的唯一真实来源
# ============================================

import uuid
from datetime import datetime
from sqlalchemy import String, Integer, BigInteger, Text, DateTime, ForeignKey, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.db.base import Base


class Document(Base):
    """
    企业文档表
    存储上传文档的元数据和索引状态
    status 流转: pending → processing → indexed | failed
    """
    __tablename__ = "documents"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    title: Mapped[str] = mapped_column(String(500), nullable=False)
    file_type: Mapped[str] = mapped_column(
        String(20), nullable=False
    )  # 'pdf' | 'docx' | 'md' | 'txt'
    file_size: Mapped[int] = mapped_column(BigInteger, nullable=False)  # 字节
    file_path: Mapped[str | None] = mapped_column(String(1000), nullable=True)
    page_count: Mapped[int | None] = mapped_column(Integer, nullable=True)
    author: Mapped[str | None] = mapped_column(String(200), nullable=True)
    department: Mapped[str | None] = mapped_column(
        String(100), nullable=True, index=True
    )
    chunk_count: Mapped[int] = mapped_column(Integer, default=0)
    status: Mapped[str] = mapped_column(
        String(20), nullable=False, default="pending", index=True
    )
    # 'pending' | 'processing' | 'indexed' | 'failed'
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)
    uploaded_by: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id"), nullable=True
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    # 关系
    uploader = relationship("User", back_populates="documents")
    chunks = relationship(
        "DocumentChunk", back_populates="document",
        cascade="all, delete-orphan", lazy="selectin"
    )
