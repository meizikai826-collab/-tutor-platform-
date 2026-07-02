"""
Parent Routes
家长相关 API 路由
"""
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func

from app.database import get_db
from app.dependencies import CurrentUser, get_current_parent
from app.models.teacher import Favorite, Resume
from app.schemas.parent import (
    FavoriteItem,
    FavoriteListResponse,
    FavoriteAddRequest,
    FavoriteAddResponse,
    ParentStatsResponse,
    RecommendedTeacherItem,
    RecommendedTeachersResponse,
)

router = APIRouter(prefix="/api/v1", tags=["家长"])


# ============ 认证路由（家长端） ============

@router.get("/parent/stats", response_model=ParentStatsResponse)
async def get_parent_stats(
    current_user: CurrentUser = Depends(get_current_parent),
    db: AsyncSession = Depends(get_db),
):
    """获取家长统计信息"""
    # 统计收藏数量
    favorites_count = await db.scalar(
        select(func.count(Favorite.id)).where(Favorite.parent_id == current_user.user_id)
    )

    return ParentStatsResponse(
        total_favorites=favorites_count or 0,
        total_contacts=0,  # 需要联系记录表
        viewed_teachers=0,  # 需要浏览记录表
    )


@router.get("/parent/favorites", response_model=FavoriteListResponse)
async def get_favorites(
    current_user: CurrentUser = Depends(get_current_parent),
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=50),
    db: AsyncSession = Depends(get_db),
):
    """获取收藏列表"""
    # 查询当前用户的收藏
    query = (
        select(Favorite)
        .where(Favorite.parent_id == current_user.user_id)
        .order_by(Favorite.created_at.desc())
    )

    # 分页
    offset = (page - 1) * page_size
    query = query.offset(offset).limit(page_size)

    result = await db.execute(query)
    favorites = result.scalars().all()

    # 获取总数
    total = await db.scalar(
        select(func.count(Favorite.id)).where(Favorite.parent_id == current_user.user_id)
    )

    # 转换为响应格式
    items = []
    for fav in favorites:
        teacher = fav.teacher
        items.append(FavoriteItem(
            id=fav.id,
            teacher_id=fav.teacher_id,
            teacher_name=teacher.name if teacher else "",
            teacher_title=teacher.title if teacher else None,
            teacher_photo_url=teacher.photo_url if teacher else None,
            teacher_location=teacher.location if teacher else None,
            teacher_rating=teacher.rating if teacher else 5.0,
            teacher_hourly_rate=teacher.hourly_rate if teacher else None,
            subjects=[s.name for s in teacher.subjects] if teacher else [],
            created_at=fav.created_at,
        ))

    return FavoriteListResponse(items=items, total=total or 0)


@router.post("/parent/favorites", response_model=FavoriteAddResponse)
async def add_favorite(
    data: FavoriteAddRequest,
    current_user: CurrentUser = Depends(get_current_parent),
    db: AsyncSession = Depends(get_db),
):
    """添加收藏"""
    # 检查教师是否存在
    teacher = await db.get(Resume, data.teacher_id)
    if not teacher:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="教师不存在"
        )

    # 检查是否已收藏
    existing = await db.execute(
        select(Favorite).where(
            Favorite.parent_id == current_user.user_id,
            Favorite.teacher_id == data.teacher_id
        )
    )
    if existing.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="已收藏该教师"
        )

    # 创建收藏
    favorite = Favorite(
        parent_id=current_user.user_id,
        teacher_id=data.teacher_id,
    )
    db.add(favorite)
    await db.commit()
    await db.refresh(favorite)

    return FavoriteAddResponse(
        success=True,
        message="收藏成功",
        favorite_id=favorite.id,
    )


@router.delete("/parent/favorites/{teacher_id}")
async def remove_favorite(
    teacher_id: int,
    current_user: CurrentUser = Depends(get_current_parent),
    db: AsyncSession = Depends(get_db),
):
    """移除收藏"""
    # 查找收藏记录
    result = await db.execute(
        select(Favorite).where(
            Favorite.parent_id == current_user.user_id,
            Favorite.teacher_id == teacher_id
        )
    )
    favorite = result.scalar_one_or_none()

    if not favorite:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="收藏记录不存在"
        )

    await db.delete(favorite)
    await db.commit()

    return {"success": True, "message": "已取消收藏"}


# ============ 公开路由 ============

@router.get("/parent/teachers/recommended", response_model=RecommendedTeachersResponse)
async def get_recommended_teachers(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=50),
    db: AsyncSession = Depends(get_db),
):
    """获取推荐教师列表（公开，无需认证）"""
    # 获取已认证、高评分的教师
    query = (
        select(Resume)
        .where(Resume.is_active == True)
        .order_by(Resume.rating.desc(), Resume.view_count.desc())
    )

    # 分页
    offset = (page - 1) * page_size
    query = query.offset(offset).limit(page_size)

    result = await db.execute(query)
    teachers = result.scalars().all()

    # 获取总数
    total = await db.scalar(
        select(func.count(Resume.id)).where(Resume.is_active == True)
    )

    # 转换为响应格式
    items = [
        RecommendedTeacherItem(
            id=t.id,
            user_id=t.user_id,
            name=t.name,
            title=t.title,
            slogan=t.slogan,
            location=t.location,
            school=t.school,
            experience=t.experience,
            students=t.students,
            rating=t.rating,
            rating_count=t.rating_count,
            rating_text=t.rating_text,
            photo_url=t.photo_url,
            hourly_rate=t.hourly_rate,
            subjects=[s.name for s in t.subjects],
            is_verified=t.is_verified,
        )
        for t in teachers
    ]

    return RecommendedTeachersResponse(items=items, total=total or 0)