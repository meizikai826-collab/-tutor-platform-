# auth-service Node.js → Python (FastAPI) 迁移实现计划

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 将 auth-service 从 Node.js/Express 迁移到 Python/FastAPI，保持 API 兼容性和 JWT 认证功能。

**Architecture:** 使用 FastAPI + SQLAlchemy + asyncpg 实现异步数据库访问，通过 FastAPI 依赖注入实现 JWT 认证。保持与原 Node.js 服务相同的 API 路径和响应格式。

**Tech Stack:** FastAPI, SQLAlchemy 2.0, asyncpg, python-jose, passlib[bcrypt], pydantic, uvicorn

---

## 文件结构

```
backend/services/auth-service/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI 入口 (新建)
│   ├── config.py            # 配置管理 (新建)
│   ├── database.py          # SQLAlchemy 连接 (新建)
│   ├── models/
│   │   ├── __init__.py
│   │   └── user.py          # 用户模型 (新建)
│   ├── schemas/
│   │   ├── __init__.py
│   │   └── auth.py          # Pydantic 模型 (新建)
│   ├── routers/
│   │   ├── __init__.py
│   │   └── auth.py          # 认证路由 (新建)
│   ├── services/
│   │   ├── __init__.py
│   │   └── auth.py          # 认证逻辑 (新建)
│   └── dependencies.py      # JWT 依赖注入 (新建)
├── requirements.txt         # 依赖包 (新建)
├── .env.example             # 环境变量示例 (新建)
└── run.py                   # 启动脚本 (新建)
```

---

## Task 1: 项目初始化

**Files:**
- Create: `backend/services/auth-service/requirements.txt`
- Create: `backend/services/auth-service/.env.example`
- Create: `backend/services/auth-service/run.py`

- [ ] **Step 1: 创建 requirements.txt**

```txt
# backend/services/auth-service/requirements.txt
fastapi>=0.100.0
uvicorn[standard]>=0.23.0
sqlalchemy[asyncio]>=2.0.0
asyncpg>=0.28.0
python-jose[cryptography]>=3.3.0
passlib[bcrypt]>=1.7.4
python-multipart>=0.0.6
pydantic>=2.0.0
pydantic-settings>=2.0.0
python-dotenv>=1.0.0
```

- [ ] **Step 2: 创建 .env.example**

```bash
# backend/services/auth-service/.env.example
PORT=3001
DATABASE_URL=postgresql+asyncpg://tutor_user:password@localhost:5432/tutor_db
SECRET_KEY=your-super-secret-key-change-in-production
REFRESH_SECRET_KEY=your-refresh-secret-key-change-in-production
CORS_ORIGIN=http://localhost:5173
ACCESS_TOKEN_EXPIRE_MINUTES=15
REFRESH_TOKEN_EXPIRE_DAYS=7
```

- [ ] **Step 3: 创建 run.py**

```python
# backend/services/auth-service/run.py
import uvicorn

if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=3001,
        reload=True
    )
```

- [ ] **Step 4: 提交**

```bash
git add backend/services/auth-service/requirements.txt backend/services/auth-service/.env.example backend/services/auth-service/run.py
git commit -m "feat(auth-service): 添加Python项目基础文件"
```

---

## Task 2: 配置模块

**Files:**
- Create: `backend/services/auth-service/app/__init__.py`
- Create: `backend/services/auth-service/app/config.py`

- [ ] **Step 1: 创建 app/__init__.py**

```python
# backend/services/auth-service/app/__init__.py
```

- [ ] **Step 2: 创建 app/config.py**

```python
# backend/services/auth-service/app/config.py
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
```

- [ ] **Step 3: 提交**

```bash
git add backend/services/auth-service/app/__init__.py backend/services/auth-service/app/config.py
git commit -m "feat(auth-service): 添加配置模块"
```

---

## Task 3: 数据库模块

**Files:**
- Create: `backend/services/auth-service/app/database.py`
- Create: `backend/services/auth-service/app/models/__init__.py`

- [ ] **Step 1: 创建 app/database.py**

```python
# backend/services/auth-service/app/database.py
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import declarative_base

from app.config import settings

# 创建异步引擎
engine = create_async_engine(
    settings.database_url,
    echo=settings.debug,
    pool_size=20,
    max_overflow=10,
    pool_timeout=30,
    pool_pre_ping=True
)

# 创建会话工厂
async_session = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autocommit=False,
    autoflush=False
)

# 创建基类
Base = declarative_base()


async def get_db() -> AsyncSession:
    """获取数据库会话的依赖"""
    async with async_session() as session:
        try:
            yield session
        finally:
            await session.close()


async def init_db():
    """初始化数据库连接"""
    from app.models.user import User
    async with engine.begin() as conn:
        # 可选：创建表（如果需要）
        # await conn.run_sync(Base.metadata.create_all)
        pass
```

- [ ] **Step 2: 创建 app/models/__init__.py**

```python
# backend/services/auth-service/app/models/__init__.py
from app.models.user import User

__all__ = ["User"]
```

- [ ] **Step 3: 提交**

```bash
git add backend/services/auth-service/app/database.py backend/services/auth-service/app/models/__init__.py
git commit -m "feat(auth-service): 添加数据库模块"
```

---

## Task 4: 用户模型

**Files:**
- Create: `backend/services/auth-service/app/models/user.py`

- [ ] **Step 1: 创建 app/models/user.py**

```python
# backend/services/auth-service/app/models/user.py
from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, Boolean
from sqlalchemy.orm import relationship

from app.database import Base


class User(Base):
    """用户模型"""
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, nullable=False, index=True)
    email = Column(String(100), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    user_type = Column(String(20), nullable=False)  # 'teacher' or 'parent'
    phone = Column(String(20), nullable=True)
    is_verified = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    last_login = Column(DateTime, nullable=True)

    # 关系
    refresh_tokens = relationship("RefreshToken", back_populates="user", cascade="all, delete-orphan")


class RefreshToken(Base):
    """刷新令牌模型"""
    __tablename__ = "refresh_tokens"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, nullable=False, index=True)
    token = Column(String(500), nullable=False, unique=True)
    expires_at = Column(DateTime, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    # 关系
    user = relationship("User", back_populates="refresh_tokens")
```

- [ ] **Step 2: 提交**

```bash
git add backend/services/auth-service/app/models/user.py
git commit -m "feat(auth-service): 添加用户模型"
```

---

## Task 5: Pydantic 模式

**Files:**
- Create: `backend/services/auth-service/app/schemas/__init__.py`
- Create: `backend/services/auth-service/app/schemas/auth.py`

- [ ] **Step 1: 创建 app/schemas/__init__.py**

```python
# backend/services/auth-service/app/schemas/__init__.py
from app.schemas.auth import (
    RegisterRequest,
    LoginRequest,
    TokenResponse,
    UserResponse,
    MessageResponse,
    ErrorResponse
)

__all__ = [
    "RegisterRequest",
    "LoginRequest",
    "TokenResponse",
    "UserResponse",
    "MessageResponse",
    "ErrorResponse"
]
```

- [ ] **Step 2: 创建 app/schemas/auth.py**

```python
# backend/services/auth-service/app/schemas/auth.py
from pydantic import BaseModel, Field, field_validator
from typing import Optional
from datetime import datetime


class RegisterRequest(BaseModel):
    """注册请求"""
    username: str = Field(..., min_length=3, max_length=50)
    email: str = Field(..., max_length=100)
    password: str = Field(..., min_length=8, max_length=100)
    user_type: str = Field(..., pattern="^(teacher|parent)$")
    phone: Optional[str] = Field(None, max_length=20)

    @field_validator("password")
    @classmethod
    def validate_password(cls, v: str) -> str:
        if not any(c.islower() for c in v):
            raise ValueError("密码必须包含小写字母")
        if not any(c.isupper() for c in v):
            raise ValueError("密码必须包含大写字母")
        if not any(c.isdigit() for c in v):
            raise ValueError("密码必须包含数字")
        return v


class LoginRequest(BaseModel):
    """登录请求"""
    username: str = Field(...)
    password: str = Field(...)


class UserResponse(BaseModel):
    """用户响应"""
    id: int
    username: str
    email: Optional[str] = None
    user_type: str

    class Config:
        from_attributes = True


class TokenResponse(BaseModel):
    """令牌响应"""
    user: UserResponse
    accessToken: str
    refreshToken: str


class RefreshTokenRequest(BaseModel):
    """刷新令牌请求"""
    refreshToken: str


class RefreshTokenResponse(BaseModel):
    """刷新令牌响应"""
    accessToken: str


class MessageResponse(BaseModel):
    """消息响应"""
    success: bool = True
    message: Optional[str] = None
    data: Optional[dict] = None


class ErrorDetail(BaseModel):
    """错误详情"""
    code: str
    message: str


class ErrorResponse(BaseModel):
    """错误响应"""
    success: bool = False
    error: ErrorDetail
```

- [ ] **Step 3: 提交**

```bash
git add backend/services/auth-service/app/schemas/__init__.py backend/services/auth-service/app/schemas/auth.py
git commit -m "feat(auth-service): 添加Pydantic模式"
```

---

## Task 6: 认证服务

**Files:**
- Create: `backend/services/auth-service/app/services/__init__.py`
- Create: `backend/services/auth-service/app/services/auth.py`

- [ ] **Step 1: 创建 app/services/__init__.py**

```python
# backend/services/auth-service/app/services/__init__.py
from app.services.auth import AuthService

__all__ = ["AuthService"]
```

- [ ] **Step 2: 创建 app/services/auth.py**

```python
# backend/services/auth-service/app/services/auth.py
from datetime import datetime, timedelta
from jose import jwt
from passlib.context import CryptContext
from sqlalchemy import select, delete
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.models.user import User, RefreshToken

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


class AuthService:
    """认证服务"""

    def __init__(self, db: AsyncSession):
        self.db = db

    @staticmethod
    def verify_password(plain_password: str, hashed_password: str) -> bool:
        """验证密码"""
        return pwd_context.verify(plain_password, hashed_password)

    @staticmethod
    def hash_password(password: str) -> str:
        """哈希密码"""
        return pwd_context.hash(password)

    def create_access_token(self, user: User) -> str:
        """创建访问令牌"""
        expire = datetime.utcnow() + timedelta(minutes=settings.access_token_expire_minutes)
        payload = {
            "sub": str(user.id),
            "username": user.username,
            "user_type": user.user_type,
            "userId": user.id,  # 兼容前端
            "exp": expire,
            "iat": datetime.utcnow()
        }
        return jwt.encode(payload, settings.secret_key, algorithm=settings.algorithm)

    async def create_refresh_token(self, user_id: int) -> str:
        """创建刷新令牌"""
        expire = datetime.utcnow() + timedelta(days=settings.refresh_token_expire_days)
        payload = {
            "sub": str(user_id),
            "type": "refresh",
            "exp": expire,
            "iat": datetime.utcnow()
        }
        token = jwt.encode(payload, settings.refresh_secret_key, algorithm=settings.algorithm)

        # 存储到数据库
        expires_at = datetime.utcnow() + timedelta(days=settings.refresh_token_expire_days)
        db_token = RefreshToken(
            user_id=user_id,
            token=token,
            expires_at=expires_at
        )
        self.db.add(db_token)
        await self.db.commit()

        return token

    async def verify_refresh_token(self, token: str) -> int | None:
        """验证刷新令牌"""
        try:
            payload = jwt.decode(token, settings.refresh_secret_key, algorithms=[settings.algorithm])
            user_id = int(payload.get("sub"))
            if user_id is None:
                return None

            # 从数据库验证
            result = await self.db.execute(
                select(RefreshToken).where(
                    RefreshToken.token == token,
                    RefreshToken.expires_at > datetime.utcnow()
                )
            )
            db_token = result.scalar_one_or_none()
            if not db_token:
                return None

            return user_id
        except Exception:
            return None

    async def register(self, username: str, email: str, password: str, user_type: str, phone: str = None) -> User:
        """用户注册"""
        # 检查用户名
        result = await self.db.execute(select(User).where(User.username == username))
        if result.scalar_one_or_none():
            raise ValueError("USERNAME_EXISTS:用户名已被注册，请换一个用户名")

        # 检查邮箱
        if email:
            result = await self.db.execute(select(User).where(User.email == email))
            if result.scalar_one_or_none():
                raise ValueError("EMAIL_EXISTS:该邮箱已被注册")

        # 创建用户
        user = User(
            username=username,
            email=email,
            password_hash=self.hash_password(password),
            user_type=user_type,
            phone=phone
        )
        self.db.add(user)
        await self.db.commit()
        await self.db.refresh(user)

        return user

    async def login(self, username: str, password: str) -> dict:
        """用户登录"""
        result = await self.db.execute(select(User).where(User.username == username))
        user = result.scalar_one_or_none()

        if not user:
            raise ValueError("USER_NOT_FOUND:用户不存在，请先注册")

        if not self.verify_password(password, user.password_hash):
            raise ValueError("INVALID_PASSWORD:密码错误，请重新输入")

        # 更新最后登录时间
        user.last_login = datetime.utcnow()
        await self.db.commit()

        # 生成令牌
        access_token = self.create_access_token(user)
        refresh_token = await self.create_refresh_token(user.id)

        return {
            "user": {
                "id": user.id,
                "username": user.username,
                "email": user.email,
                "user_type": user.user_type
            },
            "accessToken": access_token,
            "refreshToken": refresh_token
        }

    async def refresh_access_token(self, refresh_token: str) -> str:
        """刷新访问令牌"""
        user_id = await self.verify_refresh_token(refresh_token)
        if not user_id:
            raise ValueError("REFRESH_FAILED:Token 无效或已过期")

        result = await self.db.execute(select(User).where(User.id == user_id))
        user = result.scalar_one_or_none()
        if not user:
            raise ValueError("REFRESH_FAILED:用户不存在")

        return self.create_access_token(user)

    async def logout(self, refresh_token: str) -> None:
        """用户登出"""
        await self.db.execute(
            delete(RefreshToken).where(RefreshToken.token == refresh_token)
        )
        await self.db.commit()

    async def get_user_by_id(self, user_id: int) -> User | None:
        """通过ID获取用户"""
        result = await self.db.execute(select(User).where(User.id == user_id))
        return result.scalar_one_or_none()
```

- [ ] **Step 3: 提交**

```bash
git add backend/services/auth-service/app/services/__init__.py backend/services/auth-service/app/services/auth.py
git commit -m "feat(auth-service): 添加认证服务"
```

---

## Task 7: JWT 依赖注入

**Files:**
- Create: `backend/services/auth-service/app/dependencies.py`

- [ ] **Step 1: 创建 app/dependencies.py**

```python
# backend/services/auth-service/app/dependencies.py
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import jwt, JWTError
from pydantic import BaseModel
from typing import Optional

from app.config import settings

security = HTTPBearer()


class TokenPayload(BaseModel):
    """Token 载荷"""
    sub: str
    username: str
    user_type: str
    userId: Optional[int] = None
    exp: int
    iat: int


async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)) -> TokenPayload:
    """获取当前用户"""
    try:
        payload = jwt.decode(
            credentials.credentials,
            settings.secret_key,
            algorithms=[settings.algorithm]
        )

        user_id = payload.get("userId") or payload.get("sub")
        if user_id is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail={"code": "INVALID_TOKEN", "message": "无效的认证信息"},
                headers={"WWW-Authenticate": "Bearer"}
            )

        return TokenPayload(
            sub=payload.get("sub"),
            username=payload.get("username"),
            user_type=payload.get("user_type"),
            userId=int(user_id) if user_id else None,
            exp=payload.get("exp"),
            iat=payload.get("iat")
        )
    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={"code": "TOKEN_EXPIRED", "message": "Token 已过期"},
            headers={"WWW-Authenticate": "Bearer"}
        )


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """验证密码（供其他服务复用）"""
    from passlib.context import CryptContext
    pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
    return pwd_context.verify(plain_password, hashed_password)
```

- [ ] **Step 2: 提交**

```bash
git add backend/services/auth-service/app/dependencies.py
git commit -m "feat(auth-service): 添加JWT依赖注入"
```

---

## Task 8: 认证路由

**Files:**
- Create: `backend/services/auth-service/app/routers/__init__.py`
- Create: `backend/services/auth-service/app/routers/auth.py`

- [ ] **Step 1: 创建 app/routers/__init__.py**

```python
# backend/services/auth-service/app/routers/__init__.py
from app.routers.auth import router as auth_router

__all__ = ["auth_router"]
```

- [ ] **Step 2: 创建 app/routers/auth.py**

```python
# backend/services/auth-service/app/routers/auth.py
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.schemas.auth import (
    RegisterRequest,
    LoginRequest,
    TokenResponse,
    RefreshTokenRequest,
    RefreshTokenResponse,
    MessageResponse,
    ErrorResponse
)
from app.services.auth import AuthService

router = APIRouter(prefix="/api/v1/auth", tags=["认证"])


@router.post("/register", response_model=MessageResponse)
async def register(
    request: RegisterRequest,
    db: AsyncSession = Depends(get_db)
):
    """用户注册"""
    service = AuthService(db)
    try:
        user = await service.register(
            username=request.username,
            email=request.email,
            password=request.password,
            user_type=request.user_type,
            phone=request.phone
        )
        return MessageResponse(
            success=True,
            message="注册成功",
            data={
                "user": {
                    "id": user.id,
                    "username": user.username,
                    "email": user.email,
                    "user_type": user.user_type
                }
            }
        )
    except ValueError as e:
        error_str = str(e)
        if error_str.startswith("USERNAME_EXISTS:"):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail={"code": "USERNAME_EXISTS", "message": error_str.split(":", 1)[1]}
            )
        elif error_str.startswith("EMAIL_EXISTS:"):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail={"code": "EMAIL_EXISTS", "message": error_str.split(":", 1)[1]}
            )
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"code": "REGISTRATION_FAILED", "message": error_str}
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"code": "REGISTRATION_FAILED", "message": str(e)}
        )


@router.post("/login", response_model=TokenResponse)
async def login(
    request: LoginRequest,
    db: AsyncSession = Depends(get_db)
):
    """用户登录"""
    service = AuthService(db)
    try:
        result = await service.login(request.username, request.password)
        return TokenResponse(**result)
    except ValueError as e:
        error_str = str(e)
        if error_str.startswith("USER_NOT_FOUND:"):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail={"code": "USER_NOT_FOUND", "message": error_str.split(":", 1)[1]}
            )
        elif error_str.startswith("INVALID_PASSWORD:"):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail={"code": "INVALID_PASSWORD", "message": error_str.split(":", 1)[1]}
            )
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={"code": "LOGIN_FAILED", "message": error_str}
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"code": "LOGIN_FAILED", "message": str(e)}
        )


@router.post("/logout", response_model=MessageResponse)
async def logout(request: RefreshTokenRequest, db: AsyncSession = Depends(get_db)):
    """用户登出"""
    service = AuthService(db)
    try:
        await service.logout(request.refreshToken)
        return MessageResponse(success=True, message="登出成功")
    except Exception:
        # 登出错误不影响用户（可能token已无效）
        return MessageResponse(success=True, message="登出成功")


@router.post("/refresh", response_model=RefreshTokenResponse)
async def refresh_token(
    request: RefreshTokenRequest,
    db: AsyncSession = Depends(get_db)
):
    """刷新访问令牌"""
    service = AuthService(db)
    try:
        access_token = await service.refresh_access_token(request.refreshToken)
        return RefreshTokenResponse(accessToken=access_token)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={"code": "REFRESH_FAILED", "message": "Token 无效或已过期"}
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={"code": "REFRESH_FAILED", "message": str(e)}
        )


@router.post("/forgot-password", response_model=MessageResponse)
async def forgot_password(email: str):
    """忘记密码"""
    # TODO: 实现发送重置密码邮件
    return MessageResponse(success=True, message="如果邮箱存在，将收到密码重置邮件")


@router.post("/reset-password", response_model=MessageResponse)
async def reset_password(token: str, new_password: str):
    """重置密码"""
    # TODO: 实现验证重置token并更新密码
    return MessageResponse(success=True, message="密码重置成功")
```

- [ ] **Step 3: 提交**

```bash
git add backend/services/auth-service/app/routers/__init__.py backend/services/auth-service/app/routers/auth.py
git commit -m "feat(auth-service): 添加认证路由"
```

---

## Task 9: FastAPI 主应用

**Files:**
- Create: `backend/services/auth-service/app/main.py`

- [ ] **Step 1: 创建 app/main.py**

```python
# backend/services/auth-service/app/main.py
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import logging

from app.config import settings
from app.database import init_db
from app.routers import auth_router

# 配置日志
logging.basicConfig(
    level=logging.DEBUG if settings.debug else logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

# 创建 FastAPI 应用
app = FastAPI(
    title="Auth Service",
    description="用户认证服务 - FastAPI 实现",
    version="1.0.0"
)

# 配置 CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 包含路由
app.include_router(auth_router)


@app.get("/health")
async def health_check():
    """健康检查端点"""
    return {
        "status": "ok",
        "service": "auth-service",
        "timestamp": __import__("datetime").datetime.utcnow().isoformat()
    }


@app.on_event("startup")
async def startup_event():
    """应用启动时的初始化"""
    logger.info("Auth Service 启动中...")
    try:
        await init_db()
        logger.info("数据库初始化完成")
    except Exception as e:
        logger.error(f"数据库初始化失败: {e}")
    logger.info(f"Auth Service 启动完成，端口: {settings.port}")


@app.on_event("shutdown")
async def shutdown_event():
    """应用关闭时的清理"""
    logger.info("Auth Service 关闭中...")


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """全局异常处理"""
    logger.error(f"未处理的异常: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={
            "success": False,
            "error": {
                "code": "INTERNAL_ERROR",
                "message": "服务器内部错误"
            }
        }
    )


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=settings.port,
        reload=settings.debug
    )
```

- [ ] **Step 2: 提交**

```bash
git add backend/services/auth-service/app/main.py
git commit -m "feat(auth-service): 添加FastAPI主应用"
```

---

## Task 10: 手动测试验证

**Files:**
- None (使用现有前端测试)

- [ ] **Step 1: 创建 conda 环境**

```bash
conda create -n tutor-auth python=3.11 -y
conda activate tutor-auth
```

- [ ] **Step 2: 安装依赖**

```bash
cd backend/services/auth-service
pip install -r requirements.txt
```

- [ ] **Step 3: 复制并配置环境变量**

```bash
cp .env.example .env
# 编辑 .env 填入正确的数据库连接信息
```

- [ ] **Step 4: 启动服务**

```bash
python run.py
# 预期输出: Uvicorn running on http://0.0.0.0:3001
```

- [ ] **Step 5: 测试健康检查**

```bash
curl http://localhost:3001/health
# 预期: {"status":"ok","service":"auth-service",...}
```

- [ ] **Step 6: 测试注册**

```bash
curl -X POST http://localhost:3001/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{"username":"testuser","email":"test@example.com","password":"Test123456","user_type":"teacher"}'
```

- [ ] **Step 7: 测试登录**

```bash
curl -X POST http://localhost:3001/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"111","password":"Qwert12345"}'
# 预期返回包含 accessToken 和 refreshToken
```

- [ ] **Step 8: 使用前端测试**

1. 确保 Node.js auth-service 已停止 (端口 3001 释放)
2. 启动 Python auth-service
3. 打开前端 http://localhost:5173
4. 使用测试账号登录: 111 / Qwert12345
5. 验证登录成功

---

## Task 11: 提交完成

- [ ] **Step 1: 提交所有更改**

```bash
git add -A
git commit -m "feat(auth-service): 完成Node.js到Python的迁移

技术栈:
- FastAPI + SQLAlchemy 2.0 + asyncpg
- python-jose + passlib[bcrypt] for JWT
- 保持API兼容性

功能:
- 用户注册/登录
- JWT token 生成和验证
- 刷新令牌机制
- 依赖注入认证"
```

---

## 验证清单

迁移完成后，确认以下功能正常：

- [ ] 健康检查: `GET /health`
- [ ] 用户注册: `POST /api/v1/auth/register`
- [ ] 用户登录: `POST /api/v1/auth/login`
- [ ] 用户登出: `POST /api/v1/auth/logout`
- [ ] 刷新令牌: `POST /api/v1/auth/refresh`
- [ ] 前端登录功能
- [ ] JWT token 在后续请求中正常工作

---

## 后续步骤

auth-service 迁移完成后，继续迁移 business-service:

1. 创建 `backend/services/business-service/app/` 目录结构
2. 复用 auth-service 的 `dependencies.py` 实现 JWT 验证
3. 迁移路由、控制器、服务逻辑
4. 测试图片上传、简历管理等功能
