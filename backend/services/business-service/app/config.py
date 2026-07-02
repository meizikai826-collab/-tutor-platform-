"""
配置管理
从环境变量加载配置
"""
from pathlib import Path
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """应用配置"""

    # 服务配置
    port: int = 3002
    host: str = "0.0.0.0"
    debug: bool = False

    # 数据库配置
    database_url: str = "postgresql+asyncpg://tutor_user:password@localhost:5432/tutor_db"

    # JWT 配置
    auth_service_secret_key: str = "your-secret-key-change-in-production"

    # 上传配置
    upload_dir: str = "uploads"
    max_file_size: int = 10485760  # 10MB

    # CORS
    cors_origin: str = "http://localhost:5173"

    # 外部服务
    word_export_url: str = "http://localhost:3005"
    word_export_port: int = 3005

    class Config:
        env_file = ".env"
        case_sensitive = False

    @property
    def uploads_path(self) -> Path:
        """上传目录绝对路径"""
        return Path(__file__).parent.parent / self.upload_dir

    @property
    def cors_origins_list(self) -> list[str]:
        """CORS 允许的来源列表"""
        return [origin.strip() for origin in self.cors_origin.split(",")]


# 全局配置实例
settings = Settings()
