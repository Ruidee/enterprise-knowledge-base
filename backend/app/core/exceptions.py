# ============================================
# 文件作用：统一异常处理
# 所有自定义异常集中定义，便于统一管理和 API 响应格式化
# ============================================

from fastapi import HTTPException, status


class AppException(HTTPException):
    """
    应用基础异常
    所有自定义异常继承此类，统一错误响应格式

    Attributes:
        detail: 错误详情（中文描述）
        error_code: 业务错误码（可选）
    """
    def __init__(
        self,
        status_code: int,
        detail: str,
        error_code: str | None = None,
    ):
        super().__init__(status_code=status_code, detail=detail)
        self.error_code = error_code


# ==================== 认证异常 ====================

class UnauthorizedException(AppException):
    """未认证 — 需要登录"""
    def __init__(self, detail: str = "请先登录"):
        super().__init__(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=detail,
            error_code="UNAUTHORIZED",
        )


class ForbiddenException(AppException):
    """权限不足 — 无访问权限"""
    def __init__(self, detail: str = "权限不足"):
        super().__init__(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=detail,
            error_code="FORBIDDEN",
        )


# ==================== 业务异常 ====================

class NotFoundException(AppException):
    """资源不存在"""
    def __init__(self, detail: str = "资源不存在"):
        super().__init__(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=detail,
            error_code="NOT_FOUND",
        )


class BadRequestException(AppException):
    """请求参数错误"""
    def __init__(self, detail: str = "请求参数错误"):
        super().__init__(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=detail,
            error_code="BAD_REQUEST",
        )


class RateLimitException(AppException):
    """速率限制 — 请求过于频繁"""
    def __init__(self, detail: str = "请求过于频繁，请稍后重试"):
        super().__init__(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=detail,
            error_code="RATE_LIMIT",
        )


# ==================== 文件异常 ====================

class FileTooLargeException(AppException):
    """文件过大 — 单文件限制 50MB"""
    def __init__(self, detail: str = "文件大小超过限制（最大 50MB）"):
        super().__init__(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=detail,
            error_code="FILE_TOO_LARGE",
        )


class UnsupportedFileTypeException(AppException):
    """不支持的文件类型"""
    def __init__(self, detail: str = "不支持的文件类型，仅支持 PDF/Word/Markdown/TXT"):
        super().__init__(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=detail,
            error_code="UNSUPPORTED_FILE_TYPE",
        )
