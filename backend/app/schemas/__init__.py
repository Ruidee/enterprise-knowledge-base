# ============================================
# 文件作用：Pydantic Schemas — 请求和响应模型
# 为什么需要：定义 API 接口的数据结构，自动生成 OpenAPI 文档
#             类型安全，前后端联调效率提升 30%+
# ============================================

from pydantic import BaseModel, EmailStr, Field
from typing import Optional
from datetime import datetime
import uuid


# ==================== 用户相关 ====================

class UserRegister(BaseModel):
    """用户注册请求"""
    email: str = Field(..., description="企业邮箱")
    password: str = Field(..., min_length=6, max_length=100, description="密码")
    display_name: str = Field(..., min_length=1, max_length=100, description="显示名称")
    department: Optional[str] = Field(None, description="所属部门")


class UserLogin(BaseModel):
    """用户登录请求"""
    email: str = Field(..., description="企业邮箱")
    password: str = Field(..., description="密码")


class TokenResponse(BaseModel):
    """JWT Token 响应"""
    access_token: str = Field(..., description="访问 Token（24h 过期）")
    refresh_token: str = Field(..., description="刷新 Token（7d 过期）")
    token_type: str = Field("bearer", description="Token 类型")


class TokenRefresh(BaseModel):
    """Token 刷新请求"""
    refresh_token: str = Field(..., description="刷新 Token")


class UserResponse(BaseModel):
    """用户信息响应"""
    id: uuid.UUID
    email: str
    display_name: str
    role: str
    department: Optional[str] = None
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True


# ==================== 文档相关 ====================

class DocumentResponse(BaseModel):
    """文档信息响应"""
    id: uuid.UUID
    title: str
    file_type: str
    file_size: int
    chunk_count: int
    status: str
    error_message: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class DocumentListResponse(BaseModel):
    """文档列表响应（带分页）"""
    items: list[DocumentResponse]
    total: int
    page: int = 1
    page_size: int = 20


class DocumentUploadResponse(BaseModel):
    """文档上传响应"""
    id: uuid.UUID
    title: str
    status: str
    chunk_count: int = 0
    message: str = "文档上传成功，正在处理..."


# ==================== 对话相关 ====================

class ChatSessionCreate(BaseModel):
    """创建对话会话请求"""
    title: Optional[str] = Field(None, description="对话标题")


class ChatSessionResponse(BaseModel):
    """对话会话响应"""
    id: uuid.UUID
    title: Optional[str] = None
    context_window: int = 5
    is_active: bool
    created_at: datetime
    updated_at: datetime
    message_count: int = 0

    class Config:
        from_attributes = True


class ChatAskRequest(BaseModel):
    """提问请求（流式）"""
    session_id: uuid.UUID = Field(..., description="对话会话 ID")
    query: str = Field(..., min_length=1, max_length=4000, description="用户问题")


class ChatHistoryResponse(BaseModel):
    """对话历史响应"""
    session_id: uuid.UUID
    messages: list[dict]


class SearchRequest(BaseModel):
    """独立搜索请求"""
    query: str = Field(..., min_length=1, max_length=1000, description="搜索关键词")
    top_k: int = Field(10, ge=1, le=50, description="返回结果数量")


class SearchResultItem(BaseModel):
    """搜索结果项"""
    chunk_id: uuid.UUID
    doc_id: uuid.UUID
    text: str
    score: float
    section_title: Optional[str] = None
    page_number: Optional[int] = None
    doc_title: str


class SearchResponse(BaseModel):
    """搜索响应"""
    results: list[SearchResultItem]
    total: int
    query: str
    latency_ms: int
