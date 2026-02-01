"""
Signal API Endpoints

/api/v1/signals/*
"""

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional
from datetime import datetime

from src.core.database import get_db
from src.api.v1.auth import get_current_user
from src.schemas.signal import (
    SignalType,
    SignalStrength,
    StrategyType,
    SignalResponse,
    SignalListRequest,
    SignalListResponse,
    SignalSummary,
)

router = APIRouter(prefix="/signals", tags=["Signals"])


@router.get("", response_model=SignalListResponse)
async def get_signals(
    signal_type: Optional[SignalType] = None,
    strength: Optional[SignalStrength] = None,
    strategy: Optional[StrategyType] = None,
    symbol: Optional[str] = None,
    min_confidence: Optional[float] = Query(None, ge=0, le=1),
    active_only: bool = True,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    시그널 목록 조회

    - **signal_type**: 시그널 유형 필터 (BUY, SELL, HOLD)
    - **strength**: 강도 필터 (STRONG, MODERATE, WEAK)
    - **strategy**: 전략 필터
    - **symbol**: 종목 필터
    - **min_confidence**: 최소 신뢰도
    - **active_only**: 활성 시그널만
    """
    # Mock 시그널 데이터
    mock_signals = [
        SignalResponse(
            id=1,
            symbol="005930",
            name="삼성전자",
            signal_type=SignalType.BUY,
            strength=SignalStrength.STRONG,
            strategy=StrategyType.MA_CROSS,
            price=72000,
            confidence=0.85,
            target_price=78000,
            stop_loss=68000,
            reason="5일선이 20일선을 상향 돌파",
            created_at=datetime.now(),
            is_active=True,
        ),
        SignalResponse(
            id=2,
            symbol="AAPL",
            name="Apple Inc.",
            signal_type=SignalType.SELL,
            strength=SignalStrength.MODERATE,
            strategy=StrategyType.RSI_OVERBOUGHT,
            price=185.50,
            confidence=0.72,
            target_price=175.00,
            stop_loss=190.00,
            reason="RSI가 70을 하향 돌파",
            created_at=datetime.now(),
            is_active=True,
        ),
    ]

    # 필터링 적용
    filtered = mock_signals
    if signal_type:
        filtered = [s for s in filtered if s.signal_type == signal_type]
    if strength:
        filtered = [s for s in filtered if s.strength == strength]
    if symbol:
        filtered = [s for s in filtered if s.symbol == symbol]
    if min_confidence:
        filtered = [s for s in filtered if s.confidence >= min_confidence]

    return SignalListResponse(
        signals=filtered,
        total=len(filtered),
        page=page,
        page_size=page_size,
        total_pages=1,
    )


@router.get("/summary", response_model=SignalSummary)
async def get_signal_summary(
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    시그널 요약 통계

    현재 활성 시그널의 통계 요약
    """
    return SignalSummary(
        total_buy=5,
        total_sell=3,
        total_hold=2,
        strong_signals=4,
        avg_confidence=0.78,
        last_updated=datetime.now(),
    )


@router.get("/{signal_id}", response_model=SignalResponse)
async def get_signal(
    signal_id: int,
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    시그널 상세 조회

    - **signal_id**: 시그널 ID
    """
    # TODO: 실제 서비스 연동
    return SignalResponse(
        id=signal_id,
        symbol="005930",
        name="삼성전자",
        signal_type=SignalType.BUY,
        strength=SignalStrength.STRONG,
        strategy=StrategyType.MA_CROSS,
        price=72000,
        confidence=0.85,
        target_price=78000,
        stop_loss=68000,
        reason="5일선이 20일선을 상향 돌파",
        created_at=datetime.now(),
        is_active=True,
    )


@router.get("/symbol/{symbol}", response_model=list[SignalResponse])
async def get_signals_by_symbol(
    symbol: str,
    active_only: bool = True,
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    종목별 시그널 조회

    - **symbol**: 종목 코드
    - **active_only**: 활성 시그널만
    """
    # TODO: 실제 서비스 연동
    return [
        SignalResponse(
            id=1,
            symbol=symbol,
            name="삼성전자",
            signal_type=SignalType.BUY,
            strength=SignalStrength.STRONG,
            strategy=StrategyType.MA_CROSS,
            price=72000,
            confidence=0.85,
            created_at=datetime.now(),
            is_active=True,
        )
    ]
