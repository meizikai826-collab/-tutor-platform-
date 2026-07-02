"""
FastAPI 主应用
业务服务入口 - 教师简历管理、图片上传、家长收藏
"""
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import JSONResponse

from app.config import settings
from app.database import init_db, close_db
from app.api.routes import router

# 配置日志
logging.basicConfig(
    level=logging.DEBUG if settings.debug else logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理"""
    # 启动时
    logger.info("Business Service 启动中...")

    # 初始化数据库
    await init_db()
    logger.info("数据库连接已初始化")

    # 确保上传目录存在
    settings.uploads_path.mkdir(parents=True, exist_ok=True)
    logger.info(f"上传目录: {settings.uploads_path}")

    yield

    # 关闭时
    logger.info("Business Service 关闭中...")
    await close_db()
    logger.info("数据库连接已关闭")


# 创建 FastAPI 应用
app = FastAPI(
    title="Business Service",
    description="核心业务服务 - 教师简历管理、图片上传、家长收藏",
    version="1.0.0",
    lifespan=lifespan
)

# 配置 CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 挂载静态文件目录（上传文件）
app.mount("/uploads", StaticFiles(directory=str(settings.uploads_path)), name="uploads")

# 包含 API 路由
app.include_router(router, prefix="/api/v1", tags=["business"])


@app.get("/health")
async def health_check():
    """健康检查端点"""
    return {
        "status": "ok",
        "service": "business-service",
        "version": "1.0.0"
    }


@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """全局异常处理"""
    logger.error(f"未处理的异常: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={"success": False, "error": {"code": "INTERNAL_ERROR", "message": "服务器内部错误"}}
    )


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "app.main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.debug
    )
