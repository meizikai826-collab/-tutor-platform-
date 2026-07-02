"""
API 路由
"""
from fastapi import APIRouter

from app.routers.teacher import router as teacher_router
from app.routers.parent import router as parent_router
from app.routers.resume import router as resume_router
from app.routers.upload import router as upload_router

router = APIRouter()

# 教师相关路由
router.include_router(teacher_router)

# 家长相关路由
router.include_router(parent_router)

# 简历相关路由
router.include_router(resume_router)

# 上传相关路由
router.include_router(upload_router)
