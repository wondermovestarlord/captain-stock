"""
Notification Domain Models

알림 모델
"""

from datetime import datetime
from sqlalchemy import String, Integer, DateTime, ForeignKey, Boolean, Enum, JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship
from src.core.database import Base
import enum


class AlertType(str, enum.Enum):
    """알림 유형"""
    PRICE = "price"       # 가격 알림
    SIGNAL = "signal"     # AI 신호 알림
    PNL = "pnl"          # 손익 알림
    NEWS = "news"        # 뉴스 알림
    SYSTEM = "system"    # 시스템 알림


class Alert(Base):
    """알림 모델"""
    __tablename__ = "alerts"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id", ondelete="CASCADE"))
    alert_type: Mapped[AlertType] = mapped_column(Enum(AlertType), nullable=False)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    message: Mapped[str] = mapped_column(String(1000), nullable=True)
    data: Mapped[dict] = mapped_column(JSON, default=dict)
    is_read: Mapped[bool] = mapped_column(Boolean, default=False)
    is_sent: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, index=True)
    read_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)

    # Relationships
    user: Mapped["User"] = relationship(back_populates="alerts")
