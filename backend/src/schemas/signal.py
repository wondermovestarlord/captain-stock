"""
Signal Schemas

트레이딩 시그널 관련 Pydantic 모델
"""

from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from enum import Enum


class SignalType(str, Enum):
    """시그널 유형"""
    BUY = "BUY"
    SELL = "SELL"
    HOLD = "HOLD"


class SignalStrength(str, Enum):
    """시그널 강도"""
    STRONG = "STRONG"
    MODERATE = "MODERATE"
    WEAK = "WEAK"


class StrategyType(str, Enum):
    """전략 유형"""
    MA_CROSS = "MA_CROSS"
    RSI_OVERSOLD = "RSI_OVERSOLD"
    RSI_OVERBOUGHT = "RSI_OVERBOUGHT"
    MACD_CROSS = "MACD_CROSS"
    BOLLINGER_BAND = "BOLLINGER_BAND"


class SignalBase(BaseModel):
    """시그널 기본"""
    symbol: str
    signal_type: SignalType
    strength: SignalStrength
    strategy: StrategyType
    price: float
    confidence: float = Field(..., ge=0, le=1)  # 0-1


class SignalCreate(SignalBase):
    """시그널 생성"""
    target_price: Optional[float] = None
    stop_loss: Optional[float] = None
    reason: Optional[str] = None


class SignalResponse(SignalBase):
    """시그널 응답"""
    id: int
    name: str  # 종목명
    target_price: Optional[float] = None
    stop_loss: Optional[float] = None
    reason: Optional[str] = None
    created_at: datetime
    is_active: bool = True

    model_config = {"from_attributes": True}


class SignalListRequest(BaseModel):
    """시그널 목록 요청"""
    signal_type: Optional[SignalType] = None
    strength: Optional[SignalStrength] = None
    strategy: Optional[StrategyType] = None
    symbol: Optional[str] = None
    min_confidence: Optional[float] = Field(default=None, ge=0, le=1)
    active_only: bool = True
    page: int = Field(default=1, ge=1)
    page_size: int = Field(default=20, ge=1, le=100)


class SignalListResponse(BaseModel):
    """시그널 목록 응답"""
    signals: List[SignalResponse]
    total: int
    page: int
    page_size: int
    total_pages: int


class SignalSummary(BaseModel):
    """시그널 요약"""
    total_buy: int
    total_sell: int
    total_hold: int
    strong_signals: int
    avg_confidence: float
    last_updated: datetime
