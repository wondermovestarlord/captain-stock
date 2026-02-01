"""
Authentication API Endpoints

/api/v1/auth/*
"""

from fastapi import APIRouter, Depends, HTTPException, Request, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.database import get_db
from src.core.security import decode_token
from src.core.rate_limiter import limiter
from src.services.auth_service import AuthService
from src.schemas.auth import (
    UserRegister,
    UserLogin,
    TokenResponse,
    TokenRefresh,
    TwoFactorSetup,
    TwoFactorVerify,
    TwoFactorLogin,
)
from src.schemas.user import UserResponse

router = APIRouter(prefix="/auth", tags=["Authentication"])

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")


async def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: AsyncSession = Depends(get_db),
) -> dict:
    """
    현재 로그인한 사용자 조회
    
    JWT 토큰에서 user_id 추출 후 사용자 정보 반환
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )

    try:
        payload = decode_token(token)
        user_id = int(payload.get("sub"))
    except Exception:
        raise credentials_exception

    auth_service = AuthService(db)
    user = await auth_service.get_user_by_id(user_id)

    if not user:
        raise credentials_exception

    return user


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
@limiter.limit("3/minute")
async def register(
    request: Request,
    data: UserRegister,
    db: AsyncSession = Depends(get_db),
):
    """
    회원가입

    - **email**: 이메일 (중복 불가)
    - **password**: 비밀번호 (8자 이상)
    - **name**: 이름

    Rate Limit: 3 requests/minute (보안상 엄격한 제한)
    """
    auth_service = AuthService(db)
    
    try:
        user = await auth_service.register(data)
        return user
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )


@router.post("/login", response_model=TokenResponse)
@limiter.limit("5/minute")
async def login(
    request: Request,
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: AsyncSession = Depends(get_db),
):
    """
    로그인

    - **username**: 이메일
    - **password**: 비밀번호

    2FA가 활성화된 경우 추가 인증 필요

    Rate Limit: 5 requests/minute (브루트포스 방어)
    """
    auth_service = AuthService(db)

    user = await auth_service.authenticate(form_data.username, form_data.password)

    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # 2FA 활성화 사용자는 임시 토큰 반환
    if user.is_2fa_enabled:
        return await auth_service.create_temp_2fa_response(user)

    # 2FA 미사용 사용자는 정식 토큰 발급
    return await auth_service.login(user)


@router.post("/refresh", response_model=TokenResponse)
async def refresh_token(
    data: TokenRefresh,
    db: AsyncSession = Depends(get_db),
):
    """
    토큰 갱신
    
    Access Token 만료 시 Refresh Token으로 새 토큰 발급
    """
    auth_service = AuthService(db)
    
    result = await auth_service.refresh_tokens(data.refresh_token)
    
    if not result:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token",
        )

    return result


@router.get("/me", response_model=UserResponse)
async def get_me(current_user = Depends(get_current_user)):
    """
    현재 사용자 정보
    
    JWT 토큰 필요
    """
    return current_user


@router.post("/2fa/setup", response_model=TwoFactorSetup)
async def setup_2fa(
    current_user = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    2FA 설정 시작
    
    QR코드 URI 반환 (Google Authenticator 등록용)
    """
    auth_service = AuthService(db)
    secret, qr_uri = await auth_service.setup_2fa(current_user.id)
    
    return TwoFactorSetup(secret=secret, qr_uri=qr_uri)


@router.post("/2fa/enable")
async def enable_2fa(
    data: TwoFactorVerify,
    current_user = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    2FA 활성화

    설정 후 첫 TOTP 코드로 검증하여 활성화
    """
    auth_service = AuthService(db)

    success = await auth_service.enable_2fa(current_user.id, data.code)

    if not success:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid verification code",
        )

    return {"message": "2FA enabled successfully"}


@router.post("/2fa/verify-login", response_model=TokenResponse)
@limiter.limit("10/minute")
async def verify_2fa_login(
    request: Request,
    data: TwoFactorLogin,
    db: AsyncSession = Depends(get_db),
):
    """
    2FA 로그인 검증

    1차 인증 후 받은 임시 토큰과 TOTP 코드로 정식 로그인 완료

    - **temp_token**: 로그인 시 받은 임시 토큰
    - **code**: Google Authenticator 6자리 코드

    Rate Limit: 10 requests/minute (TOTP 재시도 허용)
    """
    auth_service = AuthService(db)

    result = await auth_service.verify_2fa_and_login(data.temp_token, data.code)

    if not result:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid 2FA code or expired token",
        )

    return result
