"""
Application Configuration

환경 변수 기반 설정 관리
"""

from pydantic_settings import BaseSettings, SettingsConfigDict
from functools import lru_cache


class Settings(BaseSettings):
    """애플리케이션 설정"""

    model_config = SettingsConfigDict(
        env_file=".env",
        case_sensitive=True
    )

    # App
    APP_NAME: str = "Ultimate Trading System"
    DEBUG: bool = True
    API_V1_PREFIX: str = "/api/v1"

    # Database
    DATABASE_URL: str = "postgresql+asyncpg://trading_admin:trading_dev_password_2026@localhost:5432/trading_system"

    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"

    # JWT Settings
    JWT_SECRET_KEY: str = "your-super-secret-key-change-in-production-2026"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # Security
    BCRYPT_ROUNDS: int = 12
    MAX_LOGIN_ATTEMPTS: int = 5
    LOCKOUT_DURATION_MINUTES: int = 10

    # 2FA
    TOTP_ISSUER: str = "UltimateTradingSystem"

    # Polygon.io API
    POLYGON_API_KEY: str = "demo"  # Change in production

    # Monitoring
    SENTRY_DSN: str = ""  # Sentry DSN for error tracking
    ENVIRONMENT: str = "development"  # development, staging, production
    APP_VERSION: str = "1.0.0"
    PROMETHEUS_MULTIPROC_DIR: str = ""  # For gunicorn multiprocess


@lru_cache()
def get_settings() -> Settings:
    """설정 싱글톤 반환"""
    return Settings()


settings = get_settings()
