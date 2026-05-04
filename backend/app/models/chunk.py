# ============================================
# 文件作用：文档块模型
# 对应 PRD 9.3 节 document_chunks 表设计
# embedding 列使用 pgvector 的 vector(1024) 类型
# HNSW 索引加速余弦相似度搜索
# ============================================

import uuid
from datetime import datetime
from sqlalchemy import String, Integer, Text, DateTime, ForeignKey, UniqueConstraint, func
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.db.base import Base


class DocumentChunk(Base):
    """
    文档块表
    文档被分块后的最小检索单元
    每个 chunk 包含原始文本、向量表示和来源元数据
    chunk_id 格式: doc_id:chunk_index（如 "doc-uuid:0"）
    """
    __tablename__ = "document_chunks"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    doc_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("documents.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    chunk_index: Mapped[int] = mapped_column(Integer, nullable=False)
    text: Mapped[str] = mapped_column(Text, nullable=False)
    # bge-large-zh-v1.5 输出 1024 维向量，用 pgvector 的 vector 类型存储
    # 注意：embedding 字段在 SQLAlchemy 中通过 pgvector 扩展处理
    tokens_count: Mapped[int | None] = mapped_column(Integer, nullable=True)
    page_number: Mapped[int | None] = mapped_column(Integer, nullable=True)
    section_title: Mapped[str | None] = mapped_column(String(500), nullable=True)
    metadata: Mapped[dict] = mapped_column(
        JSONB, default=dict, nullable=False
    )  # 扩展元数据，如 OCR 坐标、表格结构等

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    # 约束：每个文档内的 chunk_index 唯一
    __table_args__ = (
        UniqueConstraint("doc_id", "chunk_index", name="uq_doc_chunk_index"),
    )

    # 关系
    document = relationship("Document", back_populates="chunks")
