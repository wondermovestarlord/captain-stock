"""
Ultimate Trading System - FastAPI Application

메인 애플리케이션 엔트리포인트
"""

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded

from src.core.config import settings
from src.core.database import init_db
from src.core.rate_limiter import limiter
from src.middleware.auth import JWTAuthMiddleware
from src.api.v1.auth import router as auth_router
from src.api.v1.market import router as market_router
from src.api.v1.signals import router as signals_router
from src.api.v1.orders import router as orders_router
from src.api.v1.portfolio import router as portfolio_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    """애플리케이션 라이프사이클 관리"""
    # Startup
    await init_db()
    yield
    # Shutdown
    pass


app = FastAPI(
    title=settings.APP_NAME,
    description="한국/미국 주식 + 암호화폐 통합 트레이딩 플랫폼 API",
    version="1.0.0",
    lifespan=lifespan,
)

# Rate Limiter 등록
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# JWT 인증 미들웨어 등록 (CORS보다 먼저)
# 예외 경로: 회원가입, 로그인, 헬스체크
app.add_middleware(
    JWTAuthMiddleware,
    excluded_paths=[
        "/",
        "/health",
        "/api/v1/auth/register",
        "/api/v1/auth/login",
        "/api/v1/auth/2fa/verify-login",
    ],
)

# CORS 설정
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 프로덕션에서는 특정 도메인만
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# API 라우터 등록
app.include_router(auth_router, prefix=settings.API_V1_PREFIX)
app.include_router(market_router, prefix=settings.API_V1_PREFIX)
app.include_router(signals_router, prefix=settings.API_V1_PREFIX)
app.include_router(orders_router, prefix=settings.API_V1_PREFIX)
app.include_router(portfolio_router, prefix=settings.API_V1_PREFIX)


@app.get("/")
@limiter.limit("100/minute")
async def root(request: Request):
    """
    헬스 체크

    Rate Limit: 100 requests/minute
    """
    return {"message": "Ultimate Trading System API", "status": "healthy"}


@app.get("/health")
@limiter.limit("200/minute")
async def health_check(request: Request):
    """
    헬스 체크 상세

    Rate Limit: 200 requests/minute
    """
    return {
        "status": "healthy",
        "version": "1.0.0",
        "debug": settings.DEBUG,
    }
