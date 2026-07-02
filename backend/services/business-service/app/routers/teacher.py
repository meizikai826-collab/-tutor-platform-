"""
Teacher Routes
教师相关 API 路由
"""
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import CurrentUser, get_current_teacher
from app.services.teacher import TeacherService
from app.schemas.teacher import (
    TeacherListItem,
    TeacherDetailResponse,
    TeacherResumeResponse,
    TeacherProfileResponse,
    TeacherStatsResponse,
    PaginatedTeacherList,
    ResumeCreate,
    ResumeUpdate,
    TeachingCaseCreate,
    TeachingCaseUpdate,
    TeachingCaseResponse,
    TeacherVerifyRequest,
    TeacherVerifyResponse,
)

router = APIRouter(prefix="/api/v1", tags=["教师"])


# ============ 公开路由 ============

@router.get("/teachers", response_model=PaginatedTeacherList)
async def get_teachers(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(10, ge=1, le=50, description="每页数量"),
    subject: Optional[str] = Query(None, description="科目筛选"),
    location: Optional[str] = Query(None, description="地点筛选"),
    min_rating: Optional[float] = Query(None, ge=0, le=5, description="最低评分"),
    is_verified: Optional[bool] = Query(None, description="是否认证"),
    db: AsyncSession = Depends(get_db),
):
    """获取教师列表（分页）"""
    service = TeacherService(db)
    teachers, total = await service.get_all_teachers(
        page=page,
        page_size=page_size,
        subject=subject,
        location=location,
        min_rating=min_rating,
        is_verified=is_verified,
        is_active=True,
    )

    total_pages = (total + page_size - 1) // page_size

    return PaginatedTeacherList(
        items=teachers,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages,
    )


@router.get("/teachers/search", response_model=PaginatedTeacherList)
async def search_teachers(
    q: str = Query(..., min_length=1, description="搜索关键词"),
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(10, ge=1, le=50, description="每页数量"),
    db: AsyncSession = Depends(get_db),
):
    """搜索教师"""
    service = TeacherService(db)
    teachers, total = await service.search_teachers(
        keyword=q,
        page=page,
        page_size=page_size,
    )

    total_pages = (total + page_size - 1) // page_size

    return PaginatedTeacherList(
        items=teachers,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages,
    )


@router.get("/teachers/{teacher_id}", response_model=TeacherDetailResponse)
async def get_teacher_detail(
    teacher_id: int,
    db: AsyncSession = Depends(get_db),
):
    """获取教师详情"""
    service = TeacherService(db)
    resume = await service.get_teacher_by_id(teacher_id)

    if not resume:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="教师不存在"
        )

    # 增加浏览次数
    await service.increment_view_count(teacher_id)

    return TeacherDetailResponse.model_validate(resume)


@router.get("/teachers/{teacher_id}/resume", response_model=TeacherResumeResponse)
async def get_teacher_resume(
    teacher_id: int,
    db: AsyncSession = Depends(get_db),
):
    """获取教师完整简历（包含案例）"""
    service = TeacherService(db)
    resume = await service.get_teacher_by_id(teacher_id)

    if not resume:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="教师不存在"
        )

    # 增加浏览次数
    await service.increment_view_count(teacher_id)

    return TeacherResumeResponse.model_validate(resume)


# ============ 认证路由（教师端） ============

@router.get("/teacher/profile", response_model=TeacherProfileResponse)
async def get_my_profile(
    current_user: CurrentUser = Depends(get_current_teacher),
    db: AsyncSession = Depends(get_db),
):
    """获取当前教师个人资料"""
    service = TeacherService(db)
    resume = await service.get_teacher_by_user_id(current_user.user_id)

    if not resume:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="简历不存在，请先创建简历"
        )

    return TeacherProfileResponse.model_validate(resume)


@router.post("/teacher/profile", response_model=TeacherProfileResponse)
async def save_my_profile(
    data: ResumeCreate,
    current_user: CurrentUser = Depends(get_current_teacher),
    db: AsyncSession = Depends(get_db),
):
    """保存当前教师个人资料（创建或更新）"""
    service = TeacherService(db)
    existing = await service.get_teacher_by_user_id(current_user.user_id)

    if existing:
        # 更新现有简历
        update_data = ResumeUpdate(**data.model_dump(exclude={'user_id', 'subject_ids', 'method_ids', 'advantage_ids', 'certificate_ids', 'service_ids'}))
        update_data.subject_ids = data.subject_ids
        update_data.method_ids = data.method_ids
        update_data.advantage_ids = data.advantage_ids
        update_data.certificate_ids = data.certificate_ids
        update_data.service_ids = data.service_ids
        resume = await service.update_resume(current_user.user_id, update_data)
    else:
        # 创建新简历
        data.user_id = current_user.user_id
        resume = await service.create_resume(data)

    return TeacherProfileResponse.model_validate(resume)


@router.put("/teacher/profile", response_model=TeacherProfileResponse)
async def update_my_profile(
    data: ResumeUpdate,
    current_user: CurrentUser = Depends(get_current_teacher),
    db: AsyncSession = Depends(get_db),
):
    """更新当前教师个人资料"""
    service = TeacherService(db)
    resume = await service.update_resume(current_user.user_id, data)

    if not resume:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="简历不存在"
        )

    return TeacherProfileResponse.model_validate(resume)


@router.get("/teacher/contacts", response_model=dict)
async def get_my_contacts(
    current_user: CurrentUser = Depends(get_current_teacher),
    db: AsyncSession = Depends(get_db),
):
    """获取联系信息（简化版，需要关联用户表获取真实联系方式）"""
    service = TeacherService(db)
    resume = await service.get_teacher_by_user_id(current_user.user_id)

    if not resume:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="简历不存在"
        )

    # 返回基本信息，实际联系方式需要关联用户表
    return {
        "name": resume.name,
        "phone": None,  # 从用户表获取
        "wechat": None,
        "email": None,
    }


@router.get("/teacher/reviews", response_model=dict)
async def get_my_reviews(
    current_user: CurrentUser = Depends(get_current_teacher),
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=50),
    db: AsyncSession = Depends(get_db),
):
    """获取评价列表（简化版，需要评价表）"""
    service = TeacherService(db)
    resume = await service.get_teacher_by_user_id(current_user.user_id)

    if not resume:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="简历不存在"
        )

    # 返回评分信息，实际评价需要评价表
    return {
        "items": [],
        "total": 0,
        "page": page,
        "page_size": page_size,
        "total_pages": 0,
        "average_rating": resume.rating,
        "rating_count": resume.rating_count,
    }


@router.get("/teacher/stats", response_model=TeacherStatsResponse)
async def get_my_stats(
    current_user: CurrentUser = Depends(get_current_teacher),
    db: AsyncSession = Depends(get_db),
):
    """获取教师统计信息"""
    service = TeacherService(db)
    return await service.get_teacher_stats(current_user.user_id)


# ============ 教学案例管理 ============

@router.post("/teacher/cases", response_model=TeachingCaseResponse)
async def create_teaching_case(
    data: TeachingCaseCreate,
    current_user: CurrentUser = Depends(get_current_teacher),
    db: AsyncSession = Depends(get_db),
):
    """创建教学案例"""
    service = TeacherService(db)
    case = await service.add_teaching_case(
        user_id=current_user.user_id,
        case_data=data.model_dump(),
    )

    if not case:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="简历不存在"
        )

    return TeachingCaseResponse.model_validate(case)


@router.put("/teacher/cases/{case_id}", response_model=TeachingCaseResponse)
async def update_teaching_case(
    case_id: int,
    data: TeachingCaseUpdate,
    current_user: CurrentUser = Depends(get_current_teacher),
    db: AsyncSession = Depends(get_db),
):
    """更新教学案例"""
    service = TeacherService(db)
    case = await service.update_teaching_case(
        user_id=current_user.user_id,
        case_id=case_id,
        case_data=data.model_dump(exclude_unset=True),
    )

    if not case:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="案例不存在"
        )

    return TeachingCaseResponse.model_validate(case)


@router.delete("/teacher/cases/{case_id}")
async def delete_teaching_case(
    case_id: int,
    current_user: CurrentUser = Depends(get_current_teacher),
    db: AsyncSession = Depends(get_db),
):
    """删除教学案例"""
    service = TeacherService(db)
    success = await service.delete_teaching_case(
        user_id=current_user.user_id,
        case_id=case_id,
    )

    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="案例不存在"
        )

    return {"success": True, "message": "案例已删除"}


# ============ 教师认证 ============

@router.post("/teacher/verify", response_model=TeacherVerifyResponse)
async def verify_teacher(
    data: TeacherVerifyRequest,
    current_user: CurrentUser = Depends(get_current_teacher),
    db: AsyncSession = Depends(get_db),
):
    """申请教师认证"""
    service = TeacherService(db)
    resume = await service.get_teacher_by_user_id(current_user.user_id)

    if not resume:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="简历不存在"
        )

    # 简化版认证，实际需要审核流程
    resume.is_verified = True
    await db.commit()

    return TeacherVerifyResponse(
        is_verified=True,
        message="认证成功"
    )
