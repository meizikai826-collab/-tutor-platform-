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
