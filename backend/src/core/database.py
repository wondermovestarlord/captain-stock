"""
Database Configuration Module

데이터베이스 연결 및 세션 관리를 담당합니다.
PostgreSQL + TimescaleDB 연동을 지원합니다.
"""

from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase
from sqlalchemy import text
import os

# Database URL from environment
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql+asyncpg://trading_admin:trading_dev_password_2026@localhost:5432/trading_system"
)

# Create async engine
engine = create_async_engine(
    DATABASE_URL,
    echo=True,  # SQL logging (개발용)
    pool_size=10,
    max_overflow=20,
    pool_pre_ping=True,
)

# Session factory
async_session_maker = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


class Base(DeclarativeBase):
    """SQLAlchemy declarative base class"""
    pass


async def get_db() -> AsyncSession:
    """
    Dependency injection for database session.
    
    FastAPI route에서 사용:
        @app.get("/users")
        async def get_users(db: AsyncSession = Depends(get_db)):
            ...
    """
    async with async_session_maker() as session:
        try:
            yield session
        finally:
            await session.close()


async def init_db():
    """
    Initialize database and enable TimescaleDB extension.
    
    앱 시작 시 한 번 호출됩니다.
    """
    async with engine.begin() as conn:
        # Enable TimescaleDB extension
        await conn.execute(text("CREATE EXTENSION IF NOT EXISTS timescaledb CASCADE"))
        # Create all tables
        await conn.run_sync(Base.metadata.create_all)
