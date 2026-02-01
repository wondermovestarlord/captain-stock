"""
User Domain Models

사용자 및 리스크 프로파일 모델
"""

from datetime import datetime
from sqlalchemy import String, Boolean, Integer, DateTime, ForeignKey, JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship
from src.core.database import Base


class User(Base):
    """사용자 모델"""
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False, index=True)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    is_2fa_enabled: Mapped[bool] = mapped_column(Boolean, default=False)
    totp_secret: Mapped[str | None] = mapped_column(String(32), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    last_login: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)

    # Relationships
    risk_profile: Mapped["RiskProfile"] = relationship(back_populates="user", uselist=False)
    portfolios: Mapped[list["Portfolio"]] = relationship(back_populates="user")
    alerts: Mapped[list["Alert"]] = relationship(back_populates="user")


class RiskProfile(Base):
    """리스크 프로파일 모델 (투자 성향 진단 결과)"""
    __tablename__ = "risk_profiles"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id", ondelete="CASCADE"), unique=True)
    risk_level: Mapped[int] = mapped_column(Integer, default=3)  # 1-5 (안정형~공격형)
    investment_goal: Mapped[str] = mapped_column(String(50), default="balanced")
    loss_tolerance: Mapped[int] = mapped_column(Integer, default=10)  # 손실 감내 %
    recommended_strategy: Mapped[str] = mapped_column(String(50), default="smart_balance")
    answers: Mapped[dict] = mapped_column(JSON, default=dict)  # 설문 응답
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    user: Mapped["User"] = relationship(back_populates="risk_profile")
