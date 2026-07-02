"""
Parent Schemas
家长相关 Pydantic 模型定义
"""
from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field, ConfigDict


class FavoriteItem(BaseModel):
    """收藏项响应"""
    id: int
    teacher_id: int
    teacher_name: str
    teacher_title: Optional[str] = None
    teacher_photo_url: Optional[str] = None
    teacher_location: Optional[str] = None
    teacher_rating: float = 5.0
    teacher_hourly_rate: Optional[float] = None
    subjects: List[str] = []
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class FavoriteListResponse(BaseModel):
    """收藏列表响应"""
    items: List[FavoriteItem]
    total: int


class FavoriteAddRequest(BaseModel):
    """添加收藏请求"""
    teacher_id: int = Field(..., description="教师ID")


class FavoriteAddResponse(BaseModel):
    """添加收藏响应"""
    success: bool
    message: str
    favorite_id: int


class ParentStatsResponse(BaseModel):
    """家长统计响应"""
    total_favorites: int = 0
    total_contacts: int = 0
    viewed_teachers: int = 0


class RecommendedTeacherItem(BaseModel):
    """推荐教师项"""
    id: int
    user_id: int
    name: str
    title: Optional[str] = None
    slogan: Optional[str] = None
    location: Optional[str] = None
    school: Optional[str] = None
    experience: Optional[str] = None
    students: int = 0
    rating: float = 5.0
    rating_count: int = 0
    rating_text: Optional[str] = None
    photo_url: Optional[str] = None
    hourly_rate: Optional[float] = None
    subjects: List[str] = []
    is_verified: bool = False

    model_config = ConfigDict(from_attributes=True)


class RecommendedTeachersResponse(BaseModel):
    """推荐教师响应"""
    items: List[RecommendedTeacherItem]
    total: int