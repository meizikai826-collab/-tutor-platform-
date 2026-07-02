"""
依赖注入
JWT 认证和授权
"""
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import JWTError, jwt
from pydantic import BaseModel

from app.config import settings

# HTTP Bearer 认证
security = HTTPBearer()


class TokenPayload(BaseModel):
    """JWT Token 载荷"""
    userId: int
    userType: str  # "teacher" or "parent"


class CurrentUser(BaseModel):
    """当前用户信息"""
    user_id: int
    user_type: str


def decode_token(token: str) -> TokenPayload:
    """解码 JWT Token"""
    try:
        payload = jwt.decode(
            token,
            settings.auth_service_secret_key,
            algorithms=["HS256"]
        )
        return TokenPayload(
            userId=payload.get("userId"),
            userType=payload.get("userType")
        )
    except JWTError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Invalid token: {str(e)}",
            headers={"WWW-Authenticate": "Bearer"},
        )


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security)
) -> CurrentUser:
    """获取当前登录用户"""
    token = credentials.credentials
    payload = decode_token(token)

    return CurrentUser(
        user_id=payload.userId,
        user_type=payload.userType
    )


async def get_current_teacher(
    current_user: CurrentUser = Depends(get_current_user)
) -> CurrentUser:
    """获取当前登录的教师用户"""
    if current_user.user_type != "teacher":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only teachers can access this resource"
        )
    return current_user


async def get_current_parent(
    current_user: CurrentUser = Depends(get_current_user)
) -> CurrentUser:
    """获取当前登录的家长用户"""
    if current_user.user_type != "parent":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only parents can access this resource"
        )
    return current_user
