"""
Upload Service
文件上传业务逻辑服务
"""
import os
import uuid
from typing import Optional, List, Tuple
from datetime import datetime
from pathlib import Path

import aiofiles
from fastapi import UploadFile
from sqlalchemy import select, func, desc
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.models.teacher import UploadedFile


# 允许的图片类型
ALLOWED_IMAGE_TYPES = {
    "image/jpeg": ".jpg",
    "image/jpg": ".jpg",
    "image/png": ".png",
    "image/gif": ".gif",
    "image/webp": ".webp",
}


class UploadService:
    """上传服务"""

    def __init__(self, db: AsyncSession):
        self.db = db

    def validate_file(self, file: UploadFile) -> Tuple[bool, str]:
        """
        验证文件类型和大小

        Args:
            file: 上传的文件

        Returns:
            (是否有效, 错误信息)
        """
        # 检查文件类型
        if file.content_type not in ALLOWED_IMAGE_TYPES:
            allowed_types = ", ".join(ALLOWED_IMAGE_TYPES.keys())
            return False, f"不支持的文件类型: {file.content_type}。支持的类型: {allowed_types}"

        # 检查文件大小
        # 注意: 需要读取整个文件才能获取大小
        return True, ""

    async def validate_file_size(self, file: UploadFile) -> Tuple[bool, str]:
        """
        验证文件大小

        Args:
            file: 上传的文件

        Returns:
            (是否有效, 错误信息)
        """
        # 读取文件内容来检查大小
        content = await file.read()
        file_size = len(content)

        # 重新定位文件指针到开头
        await file.seek(0)

        if file_size > settings.max_file_size:
            max_mb = settings.max_file_size / (1024 * 1024)
            actual_mb = file_size / (1024 * 1024)
            return False, f"文件大小 {actual_mb:.2f}MB 超过限制 {max_mb:.2f}MB"

        return True, ""

    def generate_stored_name(self, original_name: str, file_type: str) -> str:
        """
        生成存储文件名

        Args:
            original_name: 原始文件名
            file_type: 文件类型 (photo, case_image, certificate)

        Returns:
            存储文件名
        """
        # 获取文件扩展名
        ext = ALLOWED_IMAGE_TYPES.get("image/jpeg", ".jpg")  # 默认扩展名

        # 生成唯一文件名
        unique_id = uuid.uuid4().hex[:12]
        timestamp = datetime.now().strftime("%Y%m%d%H%M%S")

        # 按文件类型组织目录
        return f"{file_type}/{timestamp}_{unique_id}{ext}"

    async def save_file(
        self,
        file: UploadFile,
        stored_name: str,
    ) -> Tuple[bool, str]:
        """
        保存文件到磁盘

        Args:
            file: 上传的文件
            stored_name: 存储文件名

        Returns:
            (是否成功, 文件路径或错误信息)
        """
        # 确保上传目录存在
        file_dir = settings.uploads_path / stored_name
        file_dir.parent.mkdir(parents=True, exist_ok=True)

        try:
            # 读取文件内容
            content = await file.read()

            # 异步写入文件
            async with aiofiles.open(file_dir, 'wb') as f:
                await f.write(content)

            file_path = str(file_dir)
            return True, file_path

        except Exception as e:
            return False, f"保存文件失败: {str(e)}"

    async def create_file_record(
        self,
        user_id: int,
        file_type: str,
        original_name: str,
        stored_name: str,
        file_path: str,
        file_size: int,
        mime_type: Optional[str] = None,
        resume_id: Optional[int] = None,
    ) -> UploadedFile:
        """
        创建文件记录

        Args:
            user_id: 用户ID
            file_type: 文件类型 (photo, case_image, certificate)
            original_name: 原始文件名
            stored_name: 存储文件名
            file_path: 文件路径
            file_size: 文件大小
            mime_type: MIME类型
            resume_id: 简历ID (可选)

        Returns:
            上传文件记录
        """
        uploaded_file = UploadedFile(
            user_id=user_id,
            resume_id=resume_id,
            file_type=file_type,
            original_name=original_name,
            stored_name=stored_name,
            file_path=file_path,
            file_size=file_size,
            mime_type=mime_type,
        )

        self.db.add(uploaded_file)
        await self.db.commit()
        await self.db.refresh(uploaded_file)

        return uploaded_file

    async def delete_file_record(self, filename: str, user_id: int) -> Tuple[bool, str]:
        """
        删除文件记录和磁盘文件

        Args:
            filename: 存储文件名
            user_id: 用户ID (用于验证所有权)

        Returns:
            (是否成功, 消息)
        """
        # 查询文件记录
        result = await self.db.execute(
            select(UploadedFile).where(
                UploadedFile.stored_name == filename,
                UploadedFile.user_id == user_id
            )
        )
        file_record = result.scalar_one_or_none()

        if not file_record:
            return False, "文件不存在或无权删除"

        # 删除磁盘文件
        file_path = Path(file_record.file_path)
        if file_path.exists():
            try:
                os.remove(file_path)
            except Exception as e:
                return False, f"删除文件失败: {str(e)}"

        # 删除数据库记录
        await self.db.delete(file_record)
        await self.db.commit()

        return True, "文件已删除"

    async def get_user_files(
        self,
        user_id: int,
        page: int = 1,
        page_size: int = 20,
        file_type: Optional[str] = None,
    ) -> Tuple[List[UploadedFile], int]:
        """
        获取用户的上传文件列表

        Args:
            user_id: 用户ID
            page: 页码
            page_size: 每页数量
            file_type: 文件类型筛选

        Returns:
            (文件列表, 总数)
        """
        # 构建查询
        query = select(UploadedFile).where(UploadedFile.user_id == user_id)
        count_query = select(func.count(UploadedFile.id)).where(UploadedFile.user_id == user_id)

        # 应用文件类型筛选
        if file_type:
            query = query.where(UploadedFile.file_type == file_type)
            count_query = count_query.where(UploadedFile.file_type == file_type)

        # 获取总数
        total_result = await self.db.execute(count_query)
        total = total_result.scalar() or 0

        # 分页
        offset = (page - 1) * page_size
        query = query.order_by(desc(UploadedFile.created_at))
        query = query.offset(offset).limit(page_size)

        # 执行查询
        result = await self.db.execute(query)
        files = list(result.scalars().all())

        return files, total

    async def get_file_by_name(self, filename: str) -> Optional[UploadedFile]:
        """
        通过存储文件名获取文件记录

        Args:
            filename: 存储文件名

        Returns:
            文件记录或None
        """
        result = await self.db.execute(
            select(UploadedFile).where(UploadedFile.stored_name == filename)
        )
        return result.scalar_one_or_none()

    async def get_file_by_id(self, file_id: int) -> Optional[UploadedFile]:
        """
        通过ID获取文件记录

        Args:
            file_id: 文件ID

        Returns:
            文件记录或None
        """
        result = await self.db.execute(
            select(UploadedFile).where(UploadedFile.id == file_id)
        )
        return result.scalar_one_or_none()
