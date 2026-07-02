"""
图片处理服务
加载、验证和转换图片文件
"""
from pathlib import Path
from typing import Optional
from app.utils.file_utils import resolve_image_path


class ImageHandler:
    """图片处理器"""

    def __init__(self, uploads_dir: Path):
        """
        初始化图片处理器

        Args:
            uploads_dir: 上传目录路径
        """
        self.uploads_dir = uploads_dir

    def get_photo_path(self, filename: Optional[str]) -> Optional[Path]:
        """
        获取教师照片的完整路径

        Args:
            filename: 图片文件名

        Returns:
            图片完整路径或 None
        """
        if not filename:
            return None

        return resolve_image_path(filename, self.uploads_dir)

    def get_image_path(self, filename: str) -> Optional[Path]:
        """
        获取案例图片的完整路径

        Args:
            filename: 图片文件名

        Returns:
            图片完整路径或 None
        """
        if not filename:
            return None

        return resolve_image_path(filename, self.uploads_dir)
