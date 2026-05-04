# ============================================
# 文件作用：文档管理 API 路由
# 实现文档上传、列表、删除
# ============================================

import uuid
from fastapi import APIRouter, Depends, UploadFile, File, Form, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.schemas import (
    DocumentResponse, DocumentListResponse, DocumentUploadResponse,
)
from app.models.user import User
from app.services.document_service import DocumentService
from app.core.auth import get_current_user
from app.core.permissions import get_admin_user
from app.api.deps import DBSession

router = APIRouter()


@router.post("/upload", response_model=DocumentUploadResponse)
async def upload_document(
    file: UploadFile = File(..., description="要上传的文档文件"),
    department: str = Form(None, description="文档所属部门"),
    db: AsyncSession = DBSession,
    current_user: User = Depends(get_admin_user),
):
    """
    上传文档（管理员权限）
    支持 PDF / Word / Markdown / TXT，单文件最大 50MB

    处理流程：
    1. 接收文件
    2. 解析文本内容
    3. 智能分块
    4. 向量化
    5. 写入 pgvector

    Args:
        file: 上传的文件
        department: 文档所属部门标签
        db: 数据库会话
        current_user: 当前登录用户（需 admin 以上权限）

    Returns:
        上传结果，包含文档 ID 和状态
    """
    content = await file.read()
    service = DocumentService(db)
    doc = await service.upload_document(
        file_content=content,
        filename=file.filename or "unknown",
        user_id=current_user.id,
        department=department,
    )

    return DocumentUploadResponse(
        id=doc.id,
        title=doc.title,
        status=doc.status,
        chunk_count=doc.chunk_count,
        message="文档上传成功" if doc.status == "indexed"
        else f"文档处理中，当前状态: {doc.status}",
    )


@router.get("/", response_model=DocumentListResponse)
async def list_documents(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(20, ge=1, le=100, description="每页数量"),
    status: str = Query(None, description="按状态过滤"),
    db: AsyncSession = DBSession,
    current_user: User = Depends(get_current_user),
):
    """
    获取文档列表（带分页）

    Args:
        page: 页码
        page_size: 每页数量
        status: 状态过滤
        db: 数据库会话
        current_user: 当前登录用户

    Returns:
        文档列表 + 总数
    """
    service = DocumentService(db)
    documents, total = await service.list_documents(
        page=page, page_size=page_size, status=status
    )

    return DocumentListResponse(
        items=[DocumentResponse.model_validate(d) for d in documents],
        total=total,
        page=page,
        page_size=page_size,
    )


@router.delete("/{doc_id}")
async def delete_document(
    doc_id: uuid.UUID,
    db: AsyncSession = DBSession,
    current_user: User = Depends(get_admin_user),
):
    """
    删除文档及其所有 Chunk（管理员权限）
    级联删除关联的向量数据

    Args:
        doc_id: 文档 ID
        db: 数据库会话
        current_user: 当前登录用户

    Returns:
        删除结果
    """
    service = DocumentService(db)
    success = await service.delete_document(doc_id)
    return {"message": "文档已删除", "success": success}


@router.get("/{doc_id}", response_model=DocumentResponse)
async def get_document(
    doc_id: uuid.UUID,
    db: AsyncSession = DBSession,
    current_user: User = Depends(get_current_user),
):
    """
    获取单个文档详情

    Args:
        doc_id: 文档 ID
        db: 数据库会话
        current_user: 当前登录用户

    Returns:
        文档详细信息
    """
    from sqlalchemy import select
    from app.models.document import Document

    result = await db.execute(select(Document).where(Document.id == doc_id))
    doc = result.scalar_one_or_none()
    if not doc:
        from app.core.exceptions import NotFoundException
        raise NotFoundException("文档不存在")

    return doc
