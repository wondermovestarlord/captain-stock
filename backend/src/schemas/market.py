"""
Market Data Schemas

시장 데이터 관련 Pydantic 모델
"""

from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from enum import Enum


class MarketType(str, Enum):
    """시장 유형"""
    KRX = "KRX"
    NYSE = "NYSE"
    CRYPTO = "CRYPTO"


class Timeframe(str, Enum):
    """시간프레임"""
    M1 = "1m"
    M5 = "5m"
    M15 = "15m"
    H1 = "1h"
    H4 = "4h"
    D1 = "1d"
    W1 = "1w"
    MN1 = "1M"


class OHLCVData(BaseModel):
    """OHLCV 캔들 데이터"""
    time: int  # Unix timestamp
    open: float
    high: float
    low: float
    close: float
    volume: float


class StockBase(BaseModel):
    """종목 기본 정보"""
    symbol: str
    name: str
    market: MarketType
    sector: Optional[str] = None
    industry: Optional[str] = None


class StockPrice(BaseModel):
    """종목 현재가"""
    symbol: str
    name: str
    market: MarketType
    price: float
    change: float
    change_percent: float
    volume: int
    market_cap: Optional[float] = None
    high_52w: Optional[float] = None
    low_52w: Optional[float] = None
    updated_at: datetime


class StockSearch(BaseModel):
    """종목 검색 결과"""
    symbol: str
    name: str
    market: MarketType
    price: Optional[float] = None
    change_percent: Optional[float] = None


class StockListRequest(BaseModel):
    """종목 목록 요청"""
    market: Optional[MarketType] = None
    sector: Optional[str] = None
    sort_by: Optional[str] = "symbol"
    sort_order: Optional[str] = "asc"
    page: int = Field(default=1, ge=1)
    page_size: int = Field(default=50, ge=1, le=100)


class StockListResponse(BaseModel):
    """종목 목록 응답"""
    stocks: List[StockPrice]
    total: int
    page: int
    page_size: int
    total_pages: int


class ChartDataRequest(BaseModel):
    """차트 데이터 요청"""
    symbol: str
    timeframe: Timeframe = Timeframe.H1
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    limit: int = Field(default=100, ge=1, le=1000)


class ChartDataResponse(BaseModel):
    """차트 데이터 응답"""
    symbol: str
    name: str
    timeframe: str
    candles: List[OHLCVData]
    last_updated: datetime


class WatchlistItem(BaseModel):
    """워치리스트 항목"""
    symbol: str
    name: str
    market: MarketType
    price: float
    change_percent: float
    added_at: datetime


class WatchlistCreate(BaseModel):
    """워치리스트 추가 요청"""
    symbol: str


class WatchlistResponse(BaseModel):
    """워치리스트 응답"""
    items: List[WatchlistItem]
    total: int
