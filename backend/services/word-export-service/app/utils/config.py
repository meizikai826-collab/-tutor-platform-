"""
配置管理
从环境变量加载配置
"""
import os
from pathlib import Path
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """应用配置"""

    # 服务配置
    port: int = 3003
    host: str = "0.0.0.0"
    debug: bool = False

    # 路径配置
    template_dir: str = "templates"
    uploads_dir: str = "../business-service/uploads"
    logs_dir: str = "logs"

    # 安全配置
    max_file_size: int = 10485760  # 10MB

    # CORS
    cors_origins: str = "http://localhost:5173,http://localhost:3002"

    class Config:
        env_file = ".env"
        case_sensitive = False

    @property
    def template_path(self) -> Path:
        """模板文件完整路径"""
        return Path(__file__).parent.parent.parent / self.template_dir / "template_final.docx"

    @property
    def uploads_path(self) -> Path:
        """上传目录绝对路径"""
        return Path(__file__).parent.parent.parent / self.uploads_dir

    @property
    def logs_path(self) -> Path:
        """日志目录绝对路径"""
        return Path(__file__).parent.parent.parent / self.logs_dir

    @property
    def cors_origins_list(self) -> list[str]:
        """CORS 允许的来源列表"""
        return [origin.strip() for origin in self.cors_origins.split(",")]


# 全局配置实例
settings = Settings()
