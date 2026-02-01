"""
Portfolio Schemas

포트폴리오 관련 Pydantic 모델
"""

from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from enum import Enum


class TransactionType(str, Enum):
    """거래 유형"""
    BUY = "BUY"
    SELL = "SELL"
    DIVIDEND = "DIVIDEND"
    DEPOSIT = "DEPOSIT"
    WITHDRAWAL = "WITHDRAWAL"


class TransactionStatus(str, Enum):
    """거래 상태"""
    COMPLETED = "COMPLETED"
    PENDING = "PENDING"
    CANCELLED = "CANCELLED"
    FAILED = "FAILED"


class AssetType(str, Enum):
    """자산 유형"""
    STOCK_KRX = "STOCK_KRX"
    STOCK_NYSE = "STOCK_NYSE"
    CRYPTO = "CRYPTO"
    CASH = "CASH"


class HoldingBase(BaseModel):
    """보유 종목 기본"""
    symbol: str
    name: str
    asset_type: AssetType
    quantity: int
    avg_price: float
    current_price: float


class HoldingResponse(HoldingBase):
    """보유 종목 응답"""
    id: int
    total_value: float
    profit_loss: float
    profit_loss_percent: float
    weight: float  # 포트폴리오 내 비중 (0-100)
    currency: str

    model_config = {"from_attributes": True}


class PortfolioSummary(BaseModel):
    """포트폴리오 요약"""
    total_value: float
    total_invested: float
    cash_balance: float
    total_profit_loss: float
    total_profit_loss_percent: float
    daily_profit_loss: float
    daily_profit_loss_percent: float
    monthly_profit_loss: float
    monthly_profit_loss_percent: float
    holdings_count: int
    last_updated: datetime


class PortfolioResponse(BaseModel):
    """포트폴리오 응답"""
    summary: PortfolioSummary
    holdings: List[HoldingResponse]


class AllocationItem(BaseModel):
    """자산 배분 항목"""
    asset_type: AssetType
    label: str
    value: float
    percent: float
    color: str


class AllocationResponse(BaseModel):
    """자산 배분 응답"""
    allocations: List[AllocationItem]
    total_value: float


class TransactionBase(BaseModel):
    """거래 기본"""
    transaction_type: TransactionType
    asset_type: AssetType
    symbol: Optional[str] = None
    name: Optional[str] = None
    quantity: Optional[int] = None
    price: Optional[float] = None
    amount: float
    fee: float = 0
    currency: str = "KRW"


class TransactionCreate(TransactionBase):
    """거래 생성"""
    memo: Optional[str] = None


class TransactionResponse(TransactionBase):
    """거래 응답"""
    id: str
    status: TransactionStatus
    memo: Optional[str] = None
    created_at: datetime
    completed_at: Optional[datetime] = None

    model_config = {"from_attributes": True}


class TransactionListRequest(BaseModel):
    """거래 목록 요청"""
    transaction_type: Optional[TransactionType] = None
    asset_type: Optional[AssetType] = None
    symbol: Optional[str] = None
    status: Optional[TransactionStatus] = None
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    page: int = Field(default=1, ge=1)
    page_size: int = Field(default=100, ge=1, le=100)


class TransactionListResponse(BaseModel):
    """거래 목록 응답"""
    transactions: List[TransactionResponse]
    total: int
    page: int
    page_size: int
    total_pages: int


class DepositRequest(BaseModel):
    """입금 요청"""
    amount: float = Field(..., gt=0)
    currency: str = "KRW"
    memo: Optional[str] = None


class WithdrawalRequest(BaseModel):
    """출금 요청"""
    amount: float = Field(..., gt=0)
    currency: str = "KRW"
    memo: Optional[str] = None
