# ============================================
# 文件作用：文档处理服务
# 负责文档上传、解析、分块、向量化和索引的全流程编排
# ============================================

import os
import uuid
from datetime import datetime
from pathlib import Path
from typing import List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, delete

from app.models.document import Document
from app.models.chunk import DocumentChunk
from app.config import settings
from app.rag.chunker import EnterpriseChunker, ChunkResult
from app.rag.embedder import EnterpriseEmbedder
from app.core.exceptions import (
    BadRequestException,
    NotFoundException,
    UnsupportedFileTypeException,
    FileTooLargeException,
)


# 上传文件存储目录
UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

# 允许的文件类型
ALLOWED_FILE_TYPES = {"pdf", "docx", "md", "txt"}
# 最大文件大小（50MB）
MAX_FILE_SIZE = 50 * 1024 * 1024


class DocumentService:
    """
    文档处理服务
    负责文档上传、解析、分块、向量化、索引的全流程

    处理流水线：
    上传文件 → 保存到磁盘 → 解析文本内容 → 智能分块 →
    向量化每个 Chunk → 写入数据库（pgvector）→ 更新文档状态
    """

    def __init__(self, db: AsyncSession):
        """
        Args:
            db: 数据库会话
        """
        self.db = db
        self.chunker = EnterpriseChunker()
        self.embedder = EnterpriseEmbedder()

    async def upload_document(
        self,
        file_content: bytes,
        filename: str,
        user_id: uuid.UUID,
        department: Optional[str] = None,
    ) -> Document:
        """
        上传并处理文档（完整流程）

        处理流程：
        1. 校验文件类型和大小
        2. 保存原始文件到磁盘
        3. 解析文件内容为纯文本
        4. 智能分块
        5. 向量化每个 Chunk
        6. 写入数据库

        Args:
            file_content: 文件二进制内容
            filename: 原始文件名
            user_id: 上传用户 ID
            department: 文档所属部门

        Returns:
            Document 对象（status='processing'）

        Raises:
            UnsupportedFileTypeException: 不支持的文件类型
            FileTooLargeException: 文件超过 50MB
        """
        # 1. 校验文件类型
        file_ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
        if file_ext not in ALLOWED_FILE_TYPES:
            raise UnsupportedFileTypeException()

        # 2. 校验文件大小
        if len(file_content) > MAX_FILE_SIZE:
            raise FileTooLargeException()

        # 3. 创建文档记录（status = 'processing'）
        doc = Document(
            title=filename,
            file_type=file_ext,
            file_size=len(file_content),
            status="processing",
            uploaded_by=user_id,
            department=department,
        )
        self.db.add(doc)
        await self.db.flush()

        # 4. 保存原始文件
        file_path = UPLOAD_DIR / f"{doc.id}.{file_ext}"
        with open(file_path, "wb") as f:
            f.write(file_content)
        doc.file_path = str(file_path)

        # 5. 解析文本内容
        try:
            text = self._parse_file(file_content, file_ext)
        except Exception as e:
            doc.status = "failed"
            doc.error_message = f"文件解析失败: {str(e)}"
            await self.db.flush()
            return doc

        # 6. 智能分块
        try:
            chunks = self.chunker.chunk_document(
                text,
                file_type=file_ext,
                metadata={
                    "doc_id": str(doc.id),
                    "title": doc.title,
                    "file_type": doc.file_type,
                },
            )
        except Exception as e:
            doc.status = "failed"
            doc.error_message = f"文档分块失败: {str(e)}"
            await self.db.flush()
            return doc

        # 7. 向量化并写入数据库
        try:
            await self._index_chunks(doc.id, chunks)
            doc.chunk_count = len(chunks)
            doc.status = "indexed"
        except Exception as e:
            doc.status = "failed"
            doc.error_message = f"向量化/索引失败: {str(e)}"

        await self.db.flush()
        return doc

    def _parse_file(self, content: bytes, file_type: str) -> str:
        """
        解析文件内容为纯文本

        根据文件类型调用不同的解析器：
        - PDF: pdfplumber（逐页提取文本）
        - Word: python-docx（提取段落文本）
        - Markdown: 直接解码为 UTF-8 文本
        - TXT: 直接解码，自动检测编码

        Args:
            content: 文件二进制内容
            file_type: 文件类型

        Returns:
            纯文本内容

        Raises:
            BadRequestException: 解析失败
        """
        if file_type == "pdf":
            return self._parse_pdf(content)
        elif file_type == "docx":
            return self._parse_docx(content)
        elif file_type == "md":
            return content.decode("utf-8", errors="replace")
        elif file_type == "txt":
            return self._parse_txt(content)
        else:
            raise BadRequestException(f"不支持的文件类型: {file_type}")

    def _parse_pdf(self, content: bytes) -> str:
        """
        使用 pdfplumber 解析 PDF 文件
        逐页提取文本，保留页码信息
        """
        import pdfplumber
        import io

        text_parts = []
        with pdfplumber.open(io.BytesIO(content)) as pdf:
            for page_num, page in enumerate(pdf.pages, 1):
                page_text = page.extract_text() or ""
                if page_text.strip():
                    text_parts.append(f"[第 {page_num} 页]\n{page_text}")
        return "\n\n".join(text_parts)

    def _parse_docx(self, content: bytes) -> str:
        """
        使用 python-docx 解析 Word 文件
        提取所有段落的文本
        """
        from docx import Document as DocxDocument
        import io

        doc = DocxDocument(io.BytesIO(content))
        paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]
        return "\n\n".join(paragraphs)

    def _parse_txt(self, content: bytes) -> str:
        """
        解析 TXT 文件，自动检测编码
        使用 chardet 库自动检测文件编码
        """
        import chardet

        detected = chardet.detect(content)
        encoding = detected.get("encoding", "utf-8") or "utf-8"
        try:
            return content.decode(encoding, errors="replace")
        except (UnicodeDecodeError, LookupError):
            return content.decode("utf-8", errors="replace")

    async def _index_chunks(
        self, doc_id: uuid.UUID, chunks: List[ChunkResult]
    ) -> None:
        """
        批量索引文档块：向量化 + 写入 pgvector

        流程：
        1. 提取所有 chunk 的文本
        2. 批量 Embedding（默认每批 32 条）
        3. 逐条写入 document_chunks 表

        Args:
            doc_id: 文档 ID
            chunks: 分块结果列表
        """
        if not chunks:
            return

        # 提取文本列表用于批量向量化
        texts = [chunk.text for chunk in chunks]

        # 批量 Embedding
        embeddings = self.embedder.embed_batch(texts)

        # 写入数据库
        for chunk, embedding in zip(chunks, embeddings):
            db_chunk = DocumentChunk(
                doc_id=doc_id,
                chunk_index=chunk.chunk_index,
                text=chunk.text,
                tokens_count=chunk.tokens_count,
                page_number=chunk.page_number,
                section_title=chunk.section_title,
                metadata=chunk.metadata,
                # embedding 字段在 SQLAlchemy 中通过 pgvector 扩展处理
            )
            # 手动设置 embedding（pgvector 的 vector 类型）
            db_chunk.embedding = str(embedding)  # type: ignore
            self.db.add(db_chunk)

    async def list_documents(
        self,
        page: int = 1,
        page_size: int = 20,
        status: Optional[str] = None,
    ) -> tuple[List[Document], int]:
        """
        获取文档列表（带分页和状态过滤）

        Args:
            page: 页码（从 1 开始）
            page_size: 每页数量
            status: 按状态过滤

        Returns:
            (文档列表, 总数)
        """
        query = select(Document).order_by(Document.created_at.desc())
        count_query = select(func.count(Document.id))

        if status:
            query = query.where(Document.status == status)
            count_query = count_query.where(Document.status == status)

        # 获取总数
        total_result = await self.db.execute(count_query)
        total = total_result.scalar() or 0

        # 分页
        offset = (page - 1) * page_size
        query = query.offset(offset).limit(page_size)
        result = await self.db.execute(query)
        documents = result.scalars().all()

        return list(documents), total

    async def delete_document(self, doc_id: uuid.UUID) -> bool:
        """
        删除文档及其所有 Chunk

        级联删除：文档被删除时，关联的 Chunk 会自动删除
        （通过 SQLAlchemy 的 cascade="all, delete-orphan" 实现）

        Args:
            doc_id: 文档 ID

        Returns:
            True 删除成功

        Raises:
            NotFoundException: 文档不存在
        """
        result = await self.db.execute(
            select(Document).where(Document.id == doc_id)
        )
        doc = result.scalar_one_or_none()
        if not doc:
            raise NotFoundException("文档不存在")

        # 删除原始文件（如果有）
        if doc.file_path and os.path.exists(doc.file_path):
            os.remove(doc.file_path)

        # 删除文档（级联删除 chunks）
        await self.db.delete(doc)
        return True
