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
