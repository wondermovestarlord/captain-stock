"""
User Schemas

사용자 정보 관련 Pydantic 모델
"""

from pydantic import BaseModel, EmailStr
from datetime import datetime
from typing import Optional


class UserBase(BaseModel):
    """사용자 기본 정보"""
    email: EmailStr
    name: str


class UserCreate(UserBase):
    """사용자 생성 (내부용)"""
    password_hash: str


class UserResponse(UserBase):
    """사용자 정보 응답"""
    id: int
    is_active: bool
    is_2fa_enabled: bool
    created_at: datetime
    last_login: Optional[datetime] = None

    class Config:
        from_attributes = True


class UserProfile(UserResponse):
    """사용자 프로필 (상세 정보)"""
    risk_level: Optional[int] = None
    recommended_strategy: Optional[str] = None
