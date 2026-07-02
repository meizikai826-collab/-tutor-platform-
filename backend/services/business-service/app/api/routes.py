"""
API 路由
"""
from fastapi import APIRouter

from app.routers.teacher import router as teacher_router

router = APIRouter()

# 教师相关路由
router.include_router(teacher_router)
