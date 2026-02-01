"""
Security Module

JWT 토큰 생성/검증, 비밀번호 해싱, 2FA TOTP 처리
"""

from datetime import datetime, timedelta, timezone
from typing import Optional, Any
from jose import JWTError, jwt
import bcrypt
import pyotp
import secrets

from src.core.config import settings


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    비밀번호 검증

    Args:
        plain_password: 평문 비밀번호
        hashed_password: 해시된 비밀번호

    Returns:
        bool: 일치 여부
    """
    return bcrypt.checkpw(
        plain_password.encode('utf-8'),
        hashed_password.encode('utf-8')
    )


def get_password_hash(password: str) -> str:
    """
    비밀번호 해싱

    Args:
        password: 평문 비밀번호

    Returns:
        str: bcrypt 해시
    """
    salt = bcrypt.gensalt()
    return bcrypt.hashpw(password.encode('utf-8'), salt).decode('utf-8')


def create_access_token(
    subject: str | int,
    expires_delta: Optional[timedelta] = None,
    additional_claims: Optional[dict] = None
) -> str:
    """
    Access Token 생성
    
    Args:
        subject: 토큰 주체 (user_id)
        expires_delta: 만료 시간
        additional_claims: 추가 클레임
        
    Returns:
        str: JWT 토큰
    """
    now = datetime.now(timezone.utc)
    if expires_delta:
        expire = now + expires_delta
    else:
        expire = now + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)

    to_encode = {
        "sub": str(subject),
        "exp": expire,
        "type": "access",
        "iat": now,
    }
    
    if additional_claims:
        to_encode.update(additional_claims)
    
    return jwt.encode(to_encode, settings.JWT_SECRET_KEY, algorithm=settings.JWT_ALGORITHM)


def create_refresh_token(subject: str | int) -> str:
    """
    Refresh Token 생성

    Args:
        subject: 토큰 주체 (user_id)

    Returns:
        str: JWT Refresh 토큰
    """
    now = datetime.now(timezone.utc)
    expire = now + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)

    to_encode = {
        "sub": str(subject),
        "exp": expire,
        "type": "refresh",
        "iat": now,
        "jti": secrets.token_urlsafe(16),  # JWT ID for revocation
    }

    return jwt.encode(to_encode, settings.JWT_SECRET_KEY, algorithm=settings.JWT_ALGORITHM)


def create_temp_2fa_token(subject: str | int) -> str:
    """
    2FA 인증 대기용 임시 토큰 생성

    Args:
        subject: 토큰 주체 (user_id)

    Returns:
        str: JWT 임시 토큰 (5분 유효)
    """
    now = datetime.now(timezone.utc)
    expire = now + timedelta(minutes=5)  # 5분 유효

    to_encode = {
        "sub": str(subject),
        "exp": expire,
        "type": "temp_2fa",
        "iat": now,
    }

    return jwt.encode(to_encode, settings.JWT_SECRET_KEY, algorithm=settings.JWT_ALGORITHM)


def decode_token(token: str) -> dict[str, Any]:
    """
    JWT 토큰 디코딩
    
    Args:
        token: JWT 토큰
        
    Returns:
        dict: 디코딩된 페이로드
        
    Raises:
        JWTError: 토큰 검증 실패
    """
    return jwt.decode(token, settings.JWT_SECRET_KEY, algorithms=[settings.JWT_ALGORITHM])


def generate_totp_secret() -> str:
    """
    2FA TOTP 시크릿 생성
    
    Returns:
        str: Base32 인코딩된 시크릿
    """
    return pyotp.random_base32()


def get_totp_uri(secret: str, email: str) -> str:
    """
    2FA QR코드용 URI 생성
    
    Args:
        secret: TOTP 시크릿
        email: 사용자 이메일
        
    Returns:
        str: otpauth:// URI
    """
    totp = pyotp.TOTP(secret)
    return totp.provisioning_uri(name=email, issuer_name=settings.TOTP_ISSUER)


def verify_totp(secret: str, code: str) -> bool:
    """
    TOTP 코드 검증
    
    Args:
        secret: TOTP 시크릿
        code: 6자리 OTP 코드
        
    Returns:
        bool: 유효 여부
    """
    totp = pyotp.TOTP(secret)
    return totp.verify(code)
