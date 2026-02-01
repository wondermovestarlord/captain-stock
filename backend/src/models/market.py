"""
Market Domain Models

시장, 자산, 가격 데이터 모델
"""

from datetime import datetime
from decimal import Decimal
from sqlalchemy import String, Integer, DateTime, ForeignKey, Numeric, BigInteger, JSON, Index
from sqlalchemy.orm import Mapped, mapped_column, relationship
from src.core.database import Base


class Market(Base):
    """시장 모델 (KRX, NYSE, CRYPTO)"""
    __tablename__ = "markets"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    code: Mapped[str] = mapped_column(String(10), unique=True, nullable=False)  # KRX, NYSE, CRYPTO
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    timezone: Mapped[str] = mapped_column(String(50), default="UTC")
    trading_hours: Mapped[dict] = mapped_column(JSON, default=dict)  # {"open": "09:00", "close": "15:30"}
    settlement_days: Mapped[int] = mapped_column(Integer, default=2)  # T+2
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    # Relationships
    assets: Mapped[list["Asset"]] = relationship(back_populates="market")


class Asset(Base):
    """자산 모델 (주식, ETF, 암호화폐)"""
    __tablename__ = "assets"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    symbol: Mapped[str] = mapped_column(String(20), nullable=False, index=True)
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    market_id: Mapped[int] = mapped_column(Integer, ForeignKey("markets.id", ondelete="CASCADE"))
    asset_type: Mapped[str] = mapped_column(String(20), default="STOCK")  # STOCK, ETF, CRYPTO
    currency: Mapped[str] = mapped_column(String(10), default="KRW")  # KRW, USD
    market_cap: Mapped[Decimal | None] = mapped_column(Numeric(20, 2), nullable=True)
    is_active: Mapped[bool] = mapped_column(default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    # Relationships
    market: Mapped["Market"] = relationship(back_populates="assets")
    prices: Mapped[list["Price"]] = relationship(back_populates="asset")
    signals: Mapped[list["Signal"]] = relationship(back_populates="asset")

    __table_args__ = (
        Index("ix_assets_market_symbol", "market_id", "symbol", unique=True),
    )


class Price(Base):
    """
    가격 데이터 모델 (TimescaleDB Hypertable)
    
    1분봉, 5분봉, 일봉 등 시계열 데이터 저장
    """
    __tablename__ = "prices"

    asset_id: Mapped[int] = mapped_column(Integer, ForeignKey("assets.id", ondelete="CASCADE"), primary_key=True)
    timestamp: Mapped[datetime] = mapped_column(DateTime, primary_key=True, index=True)
    open: Mapped[Decimal] = mapped_column(Numeric(20, 8), nullable=False)
    high: Mapped[Decimal] = mapped_column(Numeric(20, 8), nullable=False)
    low: Mapped[Decimal] = mapped_column(Numeric(20, 8), nullable=False)
    close: Mapped[Decimal] = mapped_column(Numeric(20, 8), nullable=False)
    volume: Mapped[int] = mapped_column(BigInteger, default=0)
    timeframe: Mapped[str] = mapped_column(String(10), default="1m")  # 1m, 5m, 1h, 1d
    source: Mapped[str] = mapped_column(String(20), default="pykrx")  # pykrx, polygon, upbit

    # Relationships
    asset: Mapped["Asset"] = relationship(back_populates="prices")

    __table_args__ = (
        Index("ix_prices_asset_timeframe", "asset_id", "timeframe", "timestamp"),
    )
