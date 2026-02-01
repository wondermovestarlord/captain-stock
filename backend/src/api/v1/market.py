"""
Market Data API Endpoints

/api/v1/market/*
"""

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional
from datetime import datetime

from src.core.database import get_db
from src.api.v1.auth import get_current_user
from src.schemas.market import (
    MarketType,
    Timeframe,
    StockPrice,
    StockSearch,
    StockListRequest,
    StockListResponse,
    ChartDataRequest,
    ChartDataResponse,
    WatchlistCreate,
    WatchlistResponse,
    OHLCVData,
)

router = APIRouter(prefix="/market", tags=["Market Data"])


@router.get("/stocks", response_model=StockListResponse)
async def get_stocks(
    market: Optional[MarketType] = None,
    sector: Optional[str] = None,
    sort_by: str = "symbol",
    sort_order: str = "asc",
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    """
    종목 목록 조회

    - **market**: 시장 필터 (KRX, NYSE, CRYPTO)
    - **sector**: 섹터 필터
    - **sort_by**: 정렬 필드 (symbol, name, price, change_percent)
    - **sort_order**: 정렬 방향 (asc, desc)
    """
    # TODO: 실제 서비스 연동
    mock_stocks = [
        StockPrice(
            symbol="005930",
            name="삼성전자",
            market=MarketType.KRX,
            price=72000,
            change=1500,
            change_percent=2.13,
            volume=15000000,
            market_cap=430000000000000,
            high_52w=80000,
            low_52w=58000,
            updated_at=datetime.now(),
        ),
        StockPrice(
            symbol="AAPL",
            name="Apple Inc.",
            market=MarketType.NYSE,
            price=185.50,
            change=2.30,
            change_percent=1.26,
            volume=50000000,
            market_cap=2900000000000,
            high_52w=199.62,
            low_52w=164.08,
            updated_at=datetime.now(),
        ),
    ]

    return StockListResponse(
        stocks=mock_stocks,
        total=2,
        page=page,
        page_size=page_size,
        total_pages=1,
    )


@router.get("/stocks/search", response_model=list[StockSearch])
async def search_stocks(
    q: str = Query(..., min_length=1, max_length=50),
    market: Optional[MarketType] = None,
    limit: int = Query(10, ge=1, le=50),
    db: AsyncSession = Depends(get_db),
):
    """
    종목 검색

    - **q**: 검색어 (종목코드 또는 종목명)
    - **market**: 시장 필터
    - **limit**: 결과 수 제한
    """
    # TODO: 실제 검색 로직
    return [
        StockSearch(
            symbol="005930",
            name="삼성전자",
            market=MarketType.KRX,
            price=72000,
            change_percent=2.13,
        )
    ]


@router.get("/stocks/{symbol}", response_model=StockPrice)
async def get_stock(
    symbol: str,
    db: AsyncSession = Depends(get_db),
):
    """
    종목 상세 조회

    - **symbol**: 종목 코드
    """
    # TODO: 실제 서비스 연동
    return StockPrice(
        symbol=symbol,
        name="삼성전자" if symbol == "005930" else "Unknown",
        market=MarketType.KRX,
        price=72000,
        change=1500,
        change_percent=2.13,
        volume=15000000,
        market_cap=430000000000000,
        high_52w=80000,
        low_52w=58000,
        updated_at=datetime.now(),
    )


@router.get("/chart/{symbol}", response_model=ChartDataResponse)
async def get_chart_data(
    symbol: str,
    timeframe: Timeframe = Timeframe.H1,
    limit: int = Query(100, ge=1, le=1000),
    db: AsyncSession = Depends(get_db),
):
    """
    차트 데이터 조회 (OHLCV)

    - **symbol**: 종목 코드
    - **timeframe**: 시간프레임 (1m, 5m, 15m, 1h, 4h, 1d, 1w, 1M)
    - **limit**: 캔들 수
    """
    import time
    import random

    # Mock 캔들 데이터 생성
    candles = []
    base_time = int(time.time()) - limit * 3600
    price = 72000

    for i in range(limit):
        change = (random.random() - 0.5) * 1000
        open_price = price
        close_price = price + change
        high = max(open_price, close_price) + random.random() * 500
        low = min(open_price, close_price) - random.random() * 500
        volume = random.randint(100000, 1000000)

        candles.append(OHLCVData(
            time=base_time + i * 3600,
            open=round(open_price, 2),
            high=round(high, 2),
            low=round(low, 2),
            close=round(close_price, 2),
            volume=volume,
        ))
        price = close_price

    return ChartDataResponse(
        symbol=symbol,
        name="삼성전자",
        timeframe=timeframe.value,
        candles=candles,
        last_updated=datetime.now(),
    )


@router.get("/watchlist", response_model=WatchlistResponse)
async def get_watchlist(
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    워치리스트 조회

    JWT 토큰 필요
    """
    # TODO: 실제 서비스 연동
    return WatchlistResponse(items=[], total=0)


@router.post("/watchlist", status_code=status.HTTP_201_CREATED)
async def add_to_watchlist(
    data: WatchlistCreate,
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    워치리스트에 종목 추가

    - **symbol**: 종목 코드
    """
    # TODO: 실제 서비스 연동
    return {"message": f"Added {data.symbol} to watchlist"}


@router.delete("/watchlist/{symbol}")
async def remove_from_watchlist(
    symbol: str,
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    워치리스트에서 종목 제거

    - **symbol**: 종목 코드
    """
    # TODO: 실제 서비스 연동
    return {"message": f"Removed {symbol} from watchlist"}
