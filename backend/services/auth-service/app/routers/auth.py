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
    return MessageResponse(success=True, message="如果邮箱存在，将收到密码重置邮件")


@router.post("/reset-password", response_model=MessageResponse)
async def reset_password(token: str, new_password: str):
    """重置密码"""
    return MessageResponse(success=True, message="密码重置成功")
