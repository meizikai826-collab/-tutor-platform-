"""
FastAPI 主应用
Word 导出微服务入口
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import logging

from app.api.routes import router
from app.utils.config import settings
from app.utils.file_utils import ensure_directory

# 配置日志
logging.basicConfig(
    level=logging.INFO if not settings.debug else logging.DEBUG,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger(__name__)

# 创建 FastAPI 应用
app = FastAPI(
    title="Word Export Service",
    description="使用 docxtpl 生成包含图片的 Word 简历文档",
    version="1.0.0"
)

# 配置 CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 包含路由
app.include_router(router, prefix="/api/v1", tags=["export"])


@app.get("/health")
async def health_check():
    """健康检查端点"""
    return {
        "status": "ok",
        "service": "word-export-service",
        "version": "1.0.0"
    }


@app.on_event("startup")
async def startup_event():
    """应用启动时的初始化"""
    logger.info("Word Export Service 启动中...")

    # 确保必要的目录存在
    ensure_directory(settings.logs_path)
    ensure_directory(settings.template_path.parent)

    logger.info(f"模板目录: {settings.template_path}")
    logger.info(f"上传目录: {settings.uploads_path}")
    logger.info(f"日志目录: {settings.logs_path}")

    # 检查模板文件
    if not settings.template_path.exists():
        logger.warning(f"模板文件不存在: {settings.template_path}")
    else:
        logger.info("模板文件检查通过")

    logger.info("Word Export Service 启动完成")


@app.on_event("shutdown")
async def shutdown_event():
    """应用关闭时的清理"""
    logger.info("Word Export Service 关闭中...")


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
