"""
Order API Endpoints

/api/v1/orders/*
"""

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional
from datetime import datetime
import uuid

from src.core.database import get_db
from src.api.v1.auth import get_current_user
from src.schemas.order import (
    OrderType,
    OrderSide,
    OrderStatus,
    OrderCreate,
    OrderResponse,
    OrderEstimate,
    OrderEstimateRequest,
    OrderListRequest,
    OrderListResponse,
    OrderCancelRequest,
)

router = APIRouter(prefix="/orders", tags=["Orders"])


# 수수료율 설정
FEE_RATES = {
    "KRX": 0.00015,  # 0.015%
    "NYSE": 0,
    "CRYPTO": 0.0005,  # 0.05%
}

# 슬리피지 기본값
DEFAULT_SLIPPAGE = {
    "KRX": 0.001,  # 0.10%
    "NYSE": 0.0015,  # 0.15%
    "CRYPTO": 0.003,  # 0.30%
}


@router.post("/estimate", response_model=OrderEstimate)
async def estimate_order(
    data: OrderEstimateRequest,
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    주문 예상 계산

    주문 실행 전 예상 비용/수익 계산

    - **symbol**: 종목 코드
    - **side**: 주문 방향 (BUY, SELL)
    - **order_type**: 주문 유형 (MARKET, LIMIT)
    - **quantity**: 수량
    - **limit_price**: 지정가 (LIMIT 주문 시)
    """
    # TODO: 실제 현재가 조회
    current_price = 72000  # Mock
    market = "KRX"  # TODO: 심볼로 시장 판별

    if data.order_type == OrderType.LIMIT and data.limit_price:
        estimated_price = data.limit_price
        slippage = 0
    else:
        slippage_rate = DEFAULT_SLIPPAGE.get(market, 0.001)
        if data.side == OrderSide.BUY:
            slippage = current_price * slippage_rate
            estimated_price = current_price + slippage
        else:
            slippage = -current_price * slippage_rate
            estimated_price = current_price + slippage

    amount = estimated_price * data.quantity
    fee = amount * FEE_RATES.get(market, 0.00015)

    if data.side == OrderSide.BUY:
        total_cost = amount + fee
    else:
        total_cost = amount - fee

    return OrderEstimate(
        estimated_price=round(estimated_price, 2),
        estimated_amount=round(amount, 2),
        estimated_fee=round(fee, 2),
        estimated_slippage=round(abs(slippage), 2),
        total_cost=round(total_cost, 2),
    )


@router.post("", response_model=OrderResponse, status_code=status.HTTP_201_CREATED)
async def create_order(
    data: OrderCreate,
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    주문 생성 (Paper Trading)

    - **symbol**: 종목 코드
    - **side**: 주문 방향 (BUY, SELL)
    - **order_type**: 주문 유형 (MARKET, LIMIT)
    - **quantity**: 수량
    - **limit_price**: 지정가 (LIMIT 주문 시)
    """
    # TODO: 실제 TradingService 연동
    order_id = str(uuid.uuid4())
    now = datetime.now()

    # Mock 체결 가격
    filled_price = data.limit_price if data.limit_price else 72000
    fee = filled_price * data.quantity * 0.00015

    return OrderResponse(
        id=order_id,
        symbol=data.symbol,
        name="삼성전자",
        side=data.side,
        order_type=data.order_type,
        quantity=data.quantity,
        limit_price=data.limit_price,
        filled_price=filled_price,
        filled_quantity=data.quantity,
        fee=round(fee, 2),
        total_amount=round(filled_price * data.quantity, 2),
        status=OrderStatus.FILLED,
        created_at=now,
        updated_at=now,
        filled_at=now,
    )


@router.get("", response_model=OrderListResponse)
async def get_orders(
    symbol: Optional[str] = None,
    side: Optional[OrderSide] = None,
    status: Optional[OrderStatus] = None,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=100),
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    주문 목록 조회

    - **symbol**: 종목 필터
    - **side**: 주문 방향 필터
    - **status**: 상태 필터
    - **start_date**: 시작일
    - **end_date**: 종료일
    """
    # TODO: 실제 서비스 연동
    return OrderListResponse(
        orders=[],
        total=0,
        page=page,
        page_size=page_size,
        total_pages=0,
    )


@router.get("/{order_id}", response_model=OrderResponse)
async def get_order(
    order_id: str,
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    주문 상세 조회

    - **order_id**: 주문 ID
    """
    # TODO: 실제 서비스 연동
    now = datetime.now()

    return OrderResponse(
        id=order_id,
        symbol="005930",
        name="삼성전자",
        side=OrderSide.BUY,
        order_type=OrderType.MARKET,
        quantity=10,
        filled_price=72000,
        filled_quantity=10,
        fee=108,
        total_amount=720000,
        status=OrderStatus.FILLED,
        created_at=now,
        updated_at=now,
        filled_at=now,
    )


@router.post("/{order_id}/cancel")
async def cancel_order(
    order_id: str,
    data: Optional[OrderCancelRequest] = None,
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    주문 취소

    PENDING 상태의 주문만 취소 가능

    - **order_id**: 주문 ID
    - **reason**: 취소 사유 (선택)
    """
    # TODO: 실제 서비스 연동
    return {"message": f"Order {order_id} cancelled", "status": "CANCELLED"}
