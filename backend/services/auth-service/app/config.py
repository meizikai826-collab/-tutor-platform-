from pydantic_settings import BaseSettings
from typing import List


class Settings(BaseSettings):
    """应用配置"""

    # 服务配置
    port: int = 3001
    debug: bool = True

    # 数据库配置
    database_url: str = "postgresql+asyncpg://tutor_user:password@localhost:5432/tutor_db"

    # JWT 配置
    secret_key: str = "your-super-secret-key-change-in-production"
    refresh_secret_key: str = "your-refresh-secret-key-change-in-production"
    access_token_expire_minutes: int = 15
    refresh_token_expire_days: int = 7
    algorithm: str = "HS256"

    # CORS 配置
    cors_origin: str = "http://localhost:5173"

    @property
    def cors_origins_list(self) -> List[str]:
        return [origin.strip() for origin in self.cors_origin.split(",")]

    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()
