"""
文件工具函数
处理文件路径验证和安全检查
"""
import os
from pathlib import Path
from typing import Optional
import logging

logger = logging.getLogger(__name__)

# 常量
MAX_FILE_SIZE_DEFAULT = 10 * 1024 * 1024  # 10MB


def validate_filename(filename: str) -> bool:
    """
    验证文件名安全性

    Args:
        filename: 文件名

    Returns:
        True 如果安全，False 如果包含路径遍历等危险字符
    """
    if not filename:
        return False

    # 防止路径遍历攻击 - 检查所有平台
    dangerous_patterns = ["..", "/", "\\", "~", ":", "$"]
    for pattern in dangerous_patterns:
        if pattern in filename:
            logger.warning(f"文件名包含危险字符: {filename}")
            return False

    # 检查文件扩展名
    allowed_extensions = {".png", ".jpg", ".jpeg", ".gif"}
    ext = Path(filename).suffix.lower()
    if ext not in allowed_extensions:
        logger.warning(f"文件扩展名不允许: {ext}")
        return False

    return True


def resolve_image_path(filename: str, uploads_dir: Path) -> Optional[Path]:
    """
    解析图片文件的完整路径

    Args:
        filename: 图片文件名
        uploads_dir: 上传目录路径

    Returns:
        完整文件路径，如果文件不存在返回 None
    """
    if not filename:
        return None

    # 去除前导斜杠（支持 /uploads/xxx.png 格式）
    filename = filename.lstrip('/')

    # 去除前导路径（只保留文件名）
    filename = Path(filename).name

    if not validate_filename(filename):
        return None

    # 规范化路径，防止符号链接攻击
    uploads_dir = uploads_dir.resolve()
    full_path = (uploads_dir / filename).resolve()

    # 确保解析后的路径仍在 uploads_dir 范围内
    try:
        full_path.relative_to(uploads_dir)
    except ValueError:
        logger.error(f"路径解析失败: {full_path} 不在 uploads_dir 范围内")
        return None

    if full_path.exists() and full_path.is_file():
        return full_path

    return None


def ensure_directory(path: Path) -> None:
    """
    确保目录存在

    Args:
        path: 目录路径
    """
    path.mkdir(parents=True, exist_ok=True)
