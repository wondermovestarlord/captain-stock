"""
Portfolio API Endpoints

/api/v1/portfolio/*
"""

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional
from datetime import datetime
import uuid

from src.core.database import get_db
from src.api.v1.auth import get_current_user
from src.schemas.portfolio import (
    AssetType,
    TransactionType,
    TransactionStatus,
    HoldingResponse,
    PortfolioSummary,
    PortfolioResponse,
    AllocationItem,
    AllocationResponse,
    TransactionResponse,
    TransactionListResponse,
    DepositRequest,
    WithdrawalRequest,
)

router = APIRouter(prefix="/portfolio", tags=["Portfolio"])


# 자산 유형별 색상 맵핑
ASSET_COLORS = {
    AssetType.STOCK_KRX: "#3B82F6",  # blue
    AssetType.STOCK_NYSE: "#10B981",  # green
    AssetType.CRYPTO: "#F59E0B",  # amber
    AssetType.CASH: "#6B7280",  # gray
}


@router.get("", response_model=PortfolioResponse)
async def get_portfolio(
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    포트폴리오 요약 및 보유 종목 조회

    JWT 토큰 필요
    """
    # Mock 보유 종목 데이터
    holdings = [
        HoldingResponse(
            id=1,
            symbol="005930",
            name="삼성전자",
            asset_type=AssetType.STOCK_KRX,
            quantity=100,
            avg_price=68000,
            current_price=72000,
            total_value=7200000,
            profit_loss=400000,
            profit_loss_percent=5.88,
            weight=45.0,
            currency="KRW",
        ),
        HoldingResponse(
            id=2,
            symbol="AAPL",
            name="Apple Inc.",
            asset_type=AssetType.STOCK_NYSE,
            quantity=10,
            avg_price=175.00,
            current_price=185.50,
            total_value=1855.00,
            profit_loss=105.00,
            profit_loss_percent=6.00,
            weight=30.0,
            currency="USD",
        ),
        HoldingResponse(
            id=3,
            symbol="BTC",
            name="Bitcoin",
            asset_type=AssetType.CRYPTO,
            quantity=0.05,
            avg_price=40000000,
            current_price=42000000,
            total_value=2100000,
            profit_loss=100000,
            profit_loss_percent=5.00,
            weight=15.0,
            currency="KRW",
        ),
    ]

    # Mock 포트폴리오 요약
    summary = PortfolioSummary(
        total_value=16000000,
        total_invested=15000000,
        cash_balance=1600000,
        total_profit_loss=1000000,
        total_profit_loss_percent=6.67,
        daily_profit_loss=150000,
        daily_profit_loss_percent=0.95,
        monthly_profit_loss=800000,
        monthly_profit_loss_percent=5.33,
        holdings_count=3,
        last_updated=datetime.now(),
    )

    return PortfolioResponse(summary=summary, holdings=holdings)


@router.get("/allocation", response_model=AllocationResponse)
async def get_allocation(
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    자산 배분 현황 조회

    자산 유형별 배분 비율
    """
    # Mock 자산 배분 데이터
    allocations = [
        AllocationItem(
            asset_type=AssetType.STOCK_KRX,
            label="국내 주식",
            value=7200000,
            percent=45.0,
            color=ASSET_COLORS[AssetType.STOCK_KRX],
        ),
        AllocationItem(
            asset_type=AssetType.STOCK_NYSE,
            label="해외 주식",
            value=4800000,
            percent=30.0,
            color=ASSET_COLORS[AssetType.STOCK_NYSE],
        ),
        AllocationItem(
            asset_type=AssetType.CRYPTO,
            label="암호화폐",
            value=2400000,
            percent=15.0,
            color=ASSET_COLORS[AssetType.CRYPTO],
        ),
        AllocationItem(
            asset_type=AssetType.CASH,
            label="현금",
            value=1600000,
            percent=10.0,
            color=ASSET_COLORS[AssetType.CASH],
        ),
    ]

    return AllocationResponse(allocations=allocations, total_value=16000000)


@router.get("/transactions", response_model=TransactionListResponse)
async def get_transactions(
    transaction_type: Optional[TransactionType] = None,
    asset_type: Optional[AssetType] = None,
    symbol: Optional[str] = None,
    status: Optional[TransactionStatus] = None,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(100, ge=1, le=100),
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    거래 내역 조회

    - **transaction_type**: 거래 유형 필터
    - **asset_type**: 자산 유형 필터
    - **symbol**: 종목 필터
    - **status**: 상태 필터
    - **start_date**: 시작일
    - **end_date**: 종료일
    """
    # Mock 거래 내역 데이터
    mock_transactions = [
        TransactionResponse(
            id=str(uuid.uuid4()),
            transaction_type=TransactionType.BUY,
            asset_type=AssetType.STOCK_KRX,
            symbol="005930",
            name="삼성전자",
            quantity=10,
            price=72000,
            amount=720000,
            fee=108,
            currency="KRW",
            status=TransactionStatus.COMPLETED,
            created_at=datetime.now(),
            completed_at=datetime.now(),
        ),
        TransactionResponse(
            id=str(uuid.uuid4()),
            transaction_type=TransactionType.DEPOSIT,
            asset_type=AssetType.CASH,
            amount=1000000,
            fee=0,
            currency="KRW",
            status=TransactionStatus.COMPLETED,
            memo="초기 입금",
            created_at=datetime.now(),
            completed_at=datetime.now(),
        ),
    ]

    # 필터링 적용
    filtered = mock_transactions
    if transaction_type:
        filtered = [t for t in filtered if t.transaction_type == transaction_type]
    if asset_type:
        filtered = [t for t in filtered if t.asset_type == asset_type]
    if symbol:
        filtered = [t for t in filtered if t.symbol == symbol]
    if status:
        filtered = [t for t in filtered if t.status == status]

    return TransactionListResponse(
        transactions=filtered,
        total=len(filtered),
        page=page,
        page_size=page_size,
        total_pages=1,
    )


@router.post("/deposit", status_code=status.HTTP_201_CREATED)
async def deposit(
    data: DepositRequest,
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    입금 처리

    - **amount**: 입금 금액
    - **currency**: 통화 (기본: KRW)
    - **memo**: 메모 (선택)
    """
    # TODO: 실제 서비스 연동
    transaction_id = str(uuid.uuid4())

    return {
        "transaction_id": transaction_id,
        "amount": data.amount,
        "currency": data.currency,
        "status": "COMPLETED",
        "message": f"입금 완료: {data.amount:,.0f} {data.currency}",
    }


@router.post("/withdraw", status_code=status.HTTP_201_CREATED)
async def withdraw(
    data: WithdrawalRequest,
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    출금 처리

    - **amount**: 출금 금액
    - **currency**: 통화 (기본: KRW)
    - **memo**: 메모 (선택)
    """
    # TODO: 실제 잔고 확인 및 출금 처리
    # 현재는 Mock으로 항상 성공
    cash_balance = 1600000  # Mock 잔고

    if data.amount > cash_balance:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"잔고 부족: 요청 {data.amount:,.0f}, 잔고 {cash_balance:,.0f}",
        )

    transaction_id = str(uuid.uuid4())

    return {
        "transaction_id": transaction_id,
        "amount": data.amount,
        "currency": data.currency,
        "remaining_balance": cash_balance - data.amount,
        "status": "COMPLETED",
        "message": f"출금 완료: {data.amount:,.0f} {data.currency}",
    }


@router.get("/holdings/{symbol}", response_model=HoldingResponse)
async def get_holding(
    symbol: str,
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    특정 종목 보유 현황 조회

    - **symbol**: 종목 코드
    """
    # TODO: 실제 서비스 연동
    # Mock: 삼성전자만 반환
    if symbol == "005930":
        return HoldingResponse(
            id=1,
            symbol="005930",
            name="삼성전자",
            asset_type=AssetType.STOCK_KRX,
            quantity=100,
            avg_price=68000,
            current_price=72000,
            total_value=7200000,
            profit_loss=400000,
            profit_loss_percent=5.88,
            weight=45.0,
            currency="KRW",
        )

    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail=f"보유 종목을 찾을 수 없습니다: {symbol}",
    )
