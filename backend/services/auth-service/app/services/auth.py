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