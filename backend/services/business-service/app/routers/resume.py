"""
Resume Routes
简历管理 API 路由
"""
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession
import httpx
import io

from app.database import get_db
from app.dependencies import get_current_teacher, CurrentUser
from app.services.teacher import TeacherService
from app.schemas.teacher import (
    TeacherResumeResponse,
    ResumeCreate,
    ResumeUpdate,
)
from app.config import settings

router = APIRouter(prefix="/resumes", tags=["简历"])


def _verify_ownership(resume, user_id: int) -> None:
    """验证简历所有权"""
    if resume.user_id != user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无权操作此简历"
        )


# ============ 简历 CRUD ============

@router.get("", response_model=TeacherResumeResponse)
async def get_my_resume(
    current_user: CurrentUser = Depends(get_current_teacher),
    db: AsyncSession = Depends(get_db),
):
    """获取当前用户的简历"""
    service = TeacherService(db)
    resume = await service.get_teacher_by_user_id(current_user.user_id)

    if not resume:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="简历不存在"
        )

    return TeacherResumeResponse.model_validate(resume)


@router.post("", response_model=TeacherResumeResponse)
async def create_resume(
    data: ResumeCreate,
    current_user: CurrentUser = Depends(get_current_teacher),
    db: AsyncSession = Depends(get_db),
):
    """创建简历"""
    service = TeacherService(db)

    # 检查是否已存在
    existing = await service.get_teacher_by_user_id(current_user.user_id)
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="简历已存在，请使用 PUT 更新"
        )

    # 设置用户ID并创建
    data.user_id = current_user.user_id
    resume = await service.create_resume(data)

    return TeacherResumeResponse.model_validate(resume)


@router.put("/{resume_id}", response_model=TeacherResumeResponse)
async def update_resume(
    resume_id: int,
    data: ResumeUpdate,
    current_user: CurrentUser = Depends(get_current_teacher),
    db: AsyncSession = Depends(get_db),
):
    """更新简历"""
    service = TeacherService(db)
    resume = await service.get_teacher_by_user_id(current_user.user_id)

    if not resume:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="简历不存在"
        )

    # 验证所有权
    _verify_ownership(resume, current_user.user_id)

    # 确保只能更新自己的简历
    if resume.id != resume_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无权操作此简历"
        )

    updated = await service.update_resume(current_user.user_id, data)

    return TeacherResumeResponse.model_validate(updated)


@router.delete("/{resume_id}")
async def delete_resume(
    resume_id: int,
    current_user: CurrentUser = Depends(get_current_teacher),
    db: AsyncSession = Depends(get_db),
):
    """删除简历"""
    service = TeacherService(db)
    resume = await service.get_teacher_by_user_id(current_user.user_id)

    if not resume:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="简历不存在"
        )

    # 验证所有权
    _verify_ownership(resume, current_user.user_id)

    # 确保只能删除自己的简历
    if resume.id != resume_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无权操作此简历"
        )

    success = await service.delete_resume(current_user.user_id)

    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="简历不存在"
        )

    return {"success": True, "message": "简历已删除"}


# ============ 简历导出 ============

@router.post("/export")
async def export_resume(
    current_user: CurrentUser = Depends(get_current_teacher),
    db: AsyncSession = Depends(get_db),
):
    """导出简历为 Word 文档（转发到 word-export-service）"""
    service = TeacherService(db)
    resume = await service.get_teacher_by_user_id(current_user.user_id)

    if not resume:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="简历不存在"
        )

    # 获取完整简历数据
    full_resume = await service.get_teacher_by_id(resume.id)

    # 构建请求数据
    resume_data = {
        "name": full_resume.name,
        "title": full_resume.title,
        "slogan": full_resume.slogan,
        "location": full_resume.location,
        "school": full_resume.school,
        "major": full_resume.major,
        "degree": full_resume.degree,
        "experience": full_resume.experience,
        "students": full_resume.students,
        "rating": full_resume.rating,
        "rating_text": full_resume.rating_text,
        "bio": full_resume.bio,
        "hourly_rate": full_resume.hourly_rate,
        "photo_url": full_resume.photo_url,
        "subjects": [s.name for s in full_resume.subjects],
        "teaching_methods": [m.name for m in full_resume.teaching_methods],
        "advantages": [a.name for a in full_resume.advantages],
        "certificates": [c.name for c in full_resume.certificates],
        "services": [s.name for s in full_resume.services],
        "teaching_cases": [
            {
                "title": case.title,
                "description": case.description,
                "subject": case.subject,
                "student_info": case.student_info,
                "duration": case.duration,
                "result": case.result,
                "images": case.images,
            }
            for case in full_resume.teaching_cases
        ],
    }

    # 转发到 word-export-service
    word_service_url = f"http://localhost:{settings.word_export_port}"

    try:
        async with httpx.AsyncClient(timeout=60.0) as client:
            response = await client.post(
                f"{word_service_url}/export",
                json=resume_data
            )
            response.raise_for_status()

            # 返回文件流
            return StreamingResponse(
                io.BytesIO(response.content),
                media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                headers={"Content-Disposition": f"attachment; filename*=UTF-8''{resume_data['name']}_简历.docx"}
            )
    except httpx.HTTPStatusError as e:
        raise HTTPException(
            status_code=e.response.status_code,
            detail=f"Word 导出失败: {e.response.text}"
        )
    except httpx.RequestError:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Word 导出服务不可用"
        )
