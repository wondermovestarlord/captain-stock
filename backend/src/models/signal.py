"""
Signal Domain Models

전략 및 AI 신호 모델
"""

from datetime import datetime
from decimal import Decimal
from sqlalchemy import String, Integer, DateTime, ForeignKey, Numeric, Enum, JSON, Index
from sqlalchemy.orm import Mapped, mapped_column, relationship
from src.core.database import Base
import enum


class SignalType(str, enum.Enum):
    """신호 유형"""
    STRONG_BUY = "strong_buy"
    BUY = "buy"
    HOLD = "hold"
    SELL = "sell"
    STRONG_SELL = "strong_sell"


class Strategy(Base):
    """전략 모델"""
    __tablename__ = "strategies"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    description: Mapped[str] = mapped_column(String(500), nullable=True)
    parameters: Mapped[dict] = mapped_column(JSON, default=dict)
    # 예: {"ma_short": 3, "ma_long": 5, "rsi_period": 14}
    expected_return: Mapped[Decimal] = mapped_column(Numeric(5, 2), default=15)  # 연 기대수익률 %
    risk_level: Mapped[int] = mapped_column(Integer, default=3)  # 1-5
    is_active: Mapped[bool] = mapped_column(default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    # Relationships
    signals: Mapped[list["Signal"]] = relationship(back_populates="strategy")


class Signal(Base):
    """AI 매매 신호 모델"""
    __tablename__ = "signals"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    asset_id: Mapped[int] = mapped_column(Integer, ForeignKey("assets.id", ondelete="CASCADE"))
    strategy_id: Mapped[int] = mapped_column(Integer, ForeignKey("strategies.id", ondelete="CASCADE"))
    signal_type: Mapped[SignalType] = mapped_column(Enum(SignalType), nullable=False)
    confidence: Mapped[Decimal] = mapped_column(Numeric(5, 4), nullable=False)  # 0.0000-1.0000
    reasons: Mapped[dict] = mapped_column(JSON, default=list)
    # 예: ["3MA/5MA 골든크로스", "RSI 과매도 탈출", "외국인 순매수"]
    metadata: Mapped[dict] = mapped_column(JSON, default=dict)
    # 예: {"ma_3": 50000, "ma_5": 49500, "rsi": 35}
    generated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, index=True)
    expires_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)

    # Relationships
    asset: Mapped["Asset"] = relationship(back_populates="signals")
    strategy: Mapped["Strategy"] = relationship(back_populates="signals")

    __table_args__ = (
        Index("ix_signals_asset_generated", "asset_id", "generated_at"),
    )
