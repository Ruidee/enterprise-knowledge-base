# ============================================
# 文件作用：FastAPI 应用入口
# 知问 KnowQuery — 企业知识库后端服务
# 负责应用初始化、中间件注册、路由挂载
# ============================================

import time
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.config import settings
from app.api.router_v1 import router as v1_router
from app.core.exceptions import AppException


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    应用生命周期管理
    启动时：加载 Embedding 模型（首次使用延迟加载）
    关闭时：清理资源
    """
    # ==== 启动时的操作 ====
    print(f"🚀 {settings.APP_NAME} v{settings.APP_VERSION} 启动中...")
    print(f"   LLM 模型: {settings.LLM_MODEL}")
    print(f"   Embedding 模型: {settings.EMBEDDING_MODEL}")
    print(f"   Reranker 模型: {settings.RERANKER_MODEL}")
    yield
    # ==== 关闭时的操作 ====
    print("服务关闭")


# ==== 创建 FastAPI 应用 ====
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="企业内部智能知识库平台 — 知问 KnowQuery",
    lifespan=lifespan,
    docs_url="/api/docs",       # Swagger UI
    redoc_url="/api/redoc",     # ReDoc
)


# ==== 跨域配置 ====
# 允许前端开发服务器（Vite 默认端口 5173）和后端 Docker 端口访问
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",   # Vite 开发服务器
        "http://localhost:3000",   # 前端 Docker 端口
        "http://localhost:8000",   # 后端端口
        "http://frontend:80",      # Docker 内部
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ==== 请求计时中间件 ====
@app.middleware("http")
async def add_process_time_header(request: Request, call_next):
    """
    请求计时中间件
    记录每个 API 请求的响应时间，添加 X-Process-Time 响应头
    """
    start_time = time.time()
    response = await call_next(request)
    process_time = time.time() - start_time
    response.headers["X-Process-Time"] = str(round(process_time * 1000))
    return response


# ==== 全局异常处理 ====
@app.exception_handler(AppException)
async def app_exception_handler(request: Request, exc: AppException):
    """
    统一异常处理
    将所有自定义异常统一为 JSON 格式响应
    """
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "detail": exc.detail,
            "error_code": exc.error_code,
        },
    )


# ==== 注册路由 ====
app.include_router(v1_router)


# ==== 健康检查 ====
@app.get("/api/health")
async def health_check():
    """
    健康检查接口
    用于 Docker Compose 的健康检查和服务发现
    """
    return {
        "status": "ok",
        "app": settings.APP_NAME,
        "version": settings.APP_VERSION,
    }


# ==== 根路径 ====
@app.get("/")
async def root():
    """根路径重定向到 API 文档"""
    return {
        "message": f"欢迎使用 {settings.APP_NAME}",
        "docs": "/api/docs",
        "health": "/api/health",
    }
