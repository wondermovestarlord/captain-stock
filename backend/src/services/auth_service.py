"""
Authentication Service

회원가입, 로그인, 2FA 비즈니스 로직
"""

from datetime import datetime, timedelta
from typing import Optional, Tuple
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update

from src.models.user import User, RiskProfile
from src.schemas.auth import UserRegister, TokenResponse
from src.core.security import (
    get_password_hash,
    verify_password,
    create_access_token,
    create_refresh_token,
    create_temp_2fa_token,
    generate_totp_secret,
    get_totp_uri,
    verify_totp,
    decode_token,
)
from src.core.config import settings


class AuthService:
    """인증 서비스"""

    def __init__(self, db: AsyncSession):
        """
        Args:
            db: 데이터베이스 세션
        """
        self.db = db

    async def register(self, data: UserRegister) -> User:
        """
        회원가입
        
        Args:
            data: 회원가입 정보
            
        Returns:
            User: 생성된 사용자
            
        Raises:
            ValueError: 이메일 중복
        """
        # Check existing email
        existing = await self.db.execute(
            select(User).where(User.email == data.email)
        )
        if existing.scalar_one_or_none():
            raise ValueError("Email already registered")

        # Create user
        user = User(
            email=data.email,
            password_hash=get_password_hash(data.password),
            name=data.name,
        )
        self.db.add(user)
        await self.db.commit()
        await self.db.refresh(user)

        # Create default risk profile
        risk_profile = RiskProfile(user_id=user.id)
        self.db.add(risk_profile)
        await self.db.commit()

        return user

    async def authenticate(self, email: str, password: str) -> Optional[User]:
        """
        사용자 인증
        
        Args:
            email: 이메일
            password: 비밀번호
            
        Returns:
            User: 인증된 사용자 또는 None
        """
        result = await self.db.execute(
            select(User).where(User.email == email, User.is_active == True)
        )
        user = result.scalar_one_or_none()

        if not user or not verify_password(password, user.password_hash):
            return None

        return user

    async def login(self, user: User) -> TokenResponse:
        """
        로그인 처리 (토큰 발급)

        Args:
            user: 인증된 사용자

        Returns:
            TokenResponse: JWT 토큰
        """
        # Update last login
        await self.db.execute(
            update(User).where(User.id == user.id).values(last_login=datetime.utcnow())
        )
        await self.db.commit()

        # Generate tokens
        access_token = create_access_token(user.id)
        refresh_token = create_refresh_token(user.id)

        return TokenResponse(
            access_token=access_token,
            refresh_token=refresh_token,
            expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        )

    async def create_temp_2fa_response(self, user: User) -> TokenResponse:
        """
        2FA 인증 대기용 임시 토큰 응답 생성

        Args:
            user: 인증된 사용자 (2FA 활성화)

        Returns:
            TokenResponse: 임시 토큰 (requires_2fa=True)
        """
        temp_token = create_temp_2fa_token(user.id)

        return TokenResponse(
            access_token=temp_token,
            refresh_token="",  # 2FA 완료 전까지 refresh token 미발급
            token_type="bearer",
            expires_in=300,  # 5분
            requires_2fa=True,
        )

    async def verify_2fa_and_login(self, temp_token: str, code: str) -> Optional[TokenResponse]:
        """
        2FA 코드 검증 후 정식 로그인 처리

        Args:
            temp_token: 임시 2FA 토큰
            code: TOTP 코드

        Returns:
            TokenResponse: 정식 JWT 토큰 또는 None (검증 실패)
        """
        try:
            payload = decode_token(temp_token)
            if payload.get("type") != "temp_2fa":
                return None

            user_id = int(payload.get("sub"))
            user = await self.get_user_by_id(user_id)

            if not user or not user.is_active or not user.is_2fa_enabled:
                return None

            # Verify 2FA code
            if not verify_totp(user.totp_secret, code):
                return None

            # Issue full tokens
            return await self.login(user)

        except Exception:
            return None

    async def setup_2fa(self, user_id: int) -> Tuple[str, str]:
        """
        2FA 설정
        
        Args:
            user_id: 사용자 ID
            
        Returns:
            Tuple[str, str]: (secret, qr_uri)
        """
        result = await self.db.execute(select(User).where(User.id == user_id))
        user = result.scalar_one()

        secret = generate_totp_secret()
        qr_uri = get_totp_uri(secret, user.email)

        # Save secret (not enabled yet)
        await self.db.execute(
            update(User).where(User.id == user_id).values(totp_secret=secret)
        )
        await self.db.commit()

        return secret, qr_uri

    async def enable_2fa(self, user_id: int, code: str) -> bool:
        """
        2FA 활성화 (코드 검증 후)
        
        Args:
            user_id: 사용자 ID
            code: TOTP 코드
            
        Returns:
            bool: 성공 여부
        """
        result = await self.db.execute(select(User).where(User.id == user_id))
        user = result.scalar_one()

        if not user.totp_secret:
            return False

        if not verify_totp(user.totp_secret, code):
            return False

        await self.db.execute(
            update(User).where(User.id == user_id).values(is_2fa_enabled=True)
        )
        await self.db.commit()

        return True

    async def verify_2fa(self, user_id: int, code: str) -> bool:
        """
        2FA 코드 검증
        
        Args:
            user_id: 사용자 ID
            code: TOTP 코드
            
        Returns:
            bool: 유효 여부
        """
        result = await self.db.execute(select(User).where(User.id == user_id))
        user = result.scalar_one()

        if not user.totp_secret or not user.is_2fa_enabled:
            return True  # 2FA not enabled, always pass

        return verify_totp(user.totp_secret, code)

    async def get_user_by_id(self, user_id: int) -> Optional[User]:
        """
        ID로 사용자 조회
        
        Args:
            user_id: 사용자 ID
            
        Returns:
            User: 사용자 또는 None
        """
        result = await self.db.execute(select(User).where(User.id == user_id))
        return result.scalar_one_or_none()

    async def refresh_tokens(self, refresh_token: str) -> Optional[TokenResponse]:
        """
        토큰 갱신
        
        Args:
            refresh_token: Refresh 토큰
            
        Returns:
            TokenResponse: 새 토큰 또는 None
        """
        try:
            payload = decode_token(refresh_token)
            if payload.get("type") != "refresh":
                return None

            user_id = int(payload.get("sub"))
            user = await self.get_user_by_id(user_id)

            if not user or not user.is_active:
                return None

            return await self.login(user)

        except Exception:
            return None
