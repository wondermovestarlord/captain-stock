"""
Authentication Schemas

로그인, 회원가입, 토큰 관련 Pydantic 모델
"""

from pydantic import BaseModel, EmailStr, Field
from typing import Optional


class UserRegister(BaseModel):
    """회원가입 요청"""
    email: EmailStr
    password: str = Field(..., min_length=8, max_length=100)
    name: str = Field(..., min_length=2, max_length=100)


class UserLogin(BaseModel):
    """로그인 요청"""
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    """토큰 응답"""
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int  # seconds
    requires_2fa: Optional[bool] = None  # 2FA 추가 인증 필요 여부


class TokenRefresh(BaseModel):
    """토큰 갱신 요청"""
    refresh_token: str


class TwoFactorSetup(BaseModel):
    """2FA 설정 응답"""
    secret: str
    qr_uri: str


class TwoFactorVerify(BaseModel):
    """2FA 검증 요청"""
    code: str = Field(..., min_length=6, max_length=6)


class TwoFactorLogin(BaseModel):
    """2FA 로그인 요청 (1차 인증 후)"""
    temp_token: str
    code: str = Field(..., min_length=6, max_length=6)


class PasswordChange(BaseModel):
    """비밀번호 변경 요청"""
    current_password: str
    new_password: str = Field(..., min_length=8, max_length=100)
