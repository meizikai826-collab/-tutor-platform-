"""
API 路由定义
处理简历导出请求
"""
from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
import logging
import io

from app.models.schemas import ResumeRequest
from app.services.doc_generator import DocumentGenerator
from app.utils.config import settings
from app.utils.file_utils import ensure_directory

logger = logging.getLogger(__name__)
router = APIRouter()


@router.post("/export-resume")
async def export_resume(data: ResumeRequest):
    """
    生成 Word 简历文档

    Args:
        data: 简历数据

    Returns:
        Word 文档流或错误响应
    """
    try:
        # 确保日志目录存在
        ensure_directory(settings.logs_path)

        # 创建文档生成器
        generator = DocumentGenerator(
            template_path=settings.template_path,
            uploads_dir=settings.uploads_path
        )

        # 生成文档
        doc_bytes = generator.generate(data)

        # 构建文件名（只用ASCII，避免编码问题）
        import hashlib
        name_hash = hashlib.md5(data.name.encode()).hexdigest()[:8]
        safe_filename = f"resume_{name_hash}.docx"

        logger.info(f"Document generated: {safe_filename}")

        # 返回文档流
        return StreamingResponse(
            io.BytesIO(doc_bytes),
            media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            headers={
                "Content-Disposition": f"attachment; filename*=UTF-8''{safe_filename}"
            }
        )

    except FileNotFoundError as e:
        logger.error(f"模板文件不存在: {e}")
        raise HTTPException(
            status_code=404,
            detail={"code": "TEMPLATE_NOT_FOUND", "message": "模板文件不存在"}
        )

    except Exception as e:
        import traceback
        logger.error(f"Document generation failed: {e}", exc_info=True)
        traceback.print_exc()
        raise HTTPException(
            status_code=500,
            detail={"code": "GENERATION_FAILED", "message": str(e)}
        )
