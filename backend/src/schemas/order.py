"""
Order Schemas

주문 관련 Pydantic 모델
"""

from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from enum import Enum


class OrderType(str, Enum):
    """주문 유형"""
    MARKET = "MARKET"
    LIMIT = "LIMIT"


class OrderSide(str, Enum):
    """주문 방향"""
    BUY = "BUY"
    SELL = "SELL"


class OrderStatus(str, Enum):
    """주문 상태"""
    PENDING = "PENDING"
    FILLED = "FILLED"
    PARTIAL = "PARTIAL"
    CANCELLED = "CANCELLED"
    REJECTED = "REJECTED"


class OrderCreate(BaseModel):
    """주문 생성 요청"""
    symbol: str
    side: OrderSide
    order_type: OrderType
    quantity: int = Field(..., gt=0)
    limit_price: Optional[float] = Field(default=None, gt=0)


class OrderResponse(BaseModel):
    """주문 응답"""
    id: str  # UUID
    symbol: str
    name: str
    side: OrderSide
    order_type: OrderType
    quantity: int
    limit_price: Optional[float] = None
    filled_price: Optional[float] = None
    filled_quantity: int = 0
    fee: float = 0
    total_amount: float = 0
    status: OrderStatus
    created_at: datetime
    updated_at: datetime
    filled_at: Optional[datetime] = None
    error_message: Optional[str] = None

    model_config = {"from_attributes": True}


class OrderEstimate(BaseModel):
    """주문 예상 결과"""
    estimated_price: float
    estimated_amount: float
    estimated_fee: float
    estimated_slippage: float
    total_cost: float


class OrderEstimateRequest(BaseModel):
    """주문 예상 요청"""
    symbol: str
    side: OrderSide
    order_type: OrderType
    quantity: int = Field(..., gt=0)
    limit_price: Optional[float] = Field(default=None, gt=0)


class OrderListRequest(BaseModel):
    """주문 목록 요청"""
    symbol: Optional[str] = None
    side: Optional[OrderSide] = None
    status: Optional[OrderStatus] = None
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    page: int = Field(default=1, ge=1)
    page_size: int = Field(default=50, ge=1, le=100)


class OrderListResponse(BaseModel):
    """주문 목록 응답"""
    orders: List[OrderResponse]
    total: int
    page: int
    page_size: int
    total_pages: int


class OrderCancelRequest(BaseModel):
    """주문 취소 요청"""
    order_id: str
    reason: Optional[str] = None
