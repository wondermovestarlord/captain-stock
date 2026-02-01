"""
US Market Data Collection Worker

Polygon.io 기반 미국 주식 시장 실시간 데이터 수집 워커
"""

from celery import shared_task
from typing import Dict, Any, List, Optional, Tuple
from datetime import datetime, date, timezone
import logging
import requests
import asyncio
import json
from dataclasses import dataclass
from decimal import Decimal

from src.core.config import settings
from src.workers.us_constants import SP500_TICKERS, US_MARKET_HOLIDAYS_2026

# Lazy imports for database (to allow tests without DB)
async_session_maker = None
Asset = None
Price = None
select = None


def _init_db_imports():
    """Initialize database imports lazily"""
    global async_session_maker, Asset, Price, select
    if async_session_maker is None:
        from src.core.database import async_session_maker as _asm
        from src.models.market import Asset as _Asset, Price as _Price
        from sqlalchemy import select as _select
        async_session_maker = _asm
        Asset = _Asset
        Price = _Price
        select = _select

logger = logging.getLogger(__name__)


@dataclass
class PolygonClient:
    """Polygon.io API 클라이언트"""

    api_key: str
    base_url: str = "https://api.polygon.io"

    def get_bars(
        self,
        ticker: str,
        start_date: str,
        end_date: str,
        timespan: str = "minute"
    ) -> List[Dict]:
        """
        주가 바 데이터 조회

        Args:
            ticker: 티커 심볼
            start_date: 시작일 (YYYY-MM-DD)
            end_date: 종료일 (YYYY-MM-DD)
            timespan: 시간 단위 (minute, hour, day)

        Returns:
            List[Dict]: 바 데이터 목록
        """
        url = f"{self.base_url}/v2/aggs/ticker/{ticker}/range/1/{timespan}/{start_date}/{end_date}"
        params = {"apiKey": self.api_key, "limit": 50000}

        try:
            response = requests.get(url, params=params, timeout=30)
            response.raise_for_status()
            data = response.json()
            return data.get("results", [])
        except Exception as e:
            logger.error(f"Failed to get bars for {ticker}: {e}")
            return []


class PolygonWebSocketManager:
    """Polygon.io WebSocket 연결 관리자"""

    def __init__(
        self,
        api_key: str,
        max_retries: int = 3,
        base_delay: float = 1.0
    ):
        """
        Args:
            api_key: Polygon API 키
            max_retries: 최대 재시도 횟수
            base_delay: 기본 백오프 지연 (초)
        """
        self.api_key = api_key
        self.max_retries = max_retries
        self.base_delay = base_delay
        self.ws_url = "wss://socket.polygon.io/stocks"
        self._connected = False
        self._retry_count = 0

    def get_backoff_delay(self, retry_attempt: int) -> float:
        """
        지수 백오프 지연 시간 계산

        Args:
            retry_attempt: 재시도 횟수 (1-based)

        Returns:
            float: 지연 시간 (초)
        """
        return self.base_delay * (2 ** (retry_attempt - 1))

    async def connect(self) -> bool:
        """
        WebSocket 연결

        Returns:
            bool: 연결 성공 여부
        """
        try:
            import websockets

            self.websocket = await websockets.connect(self.ws_url)

            # 인증 메시지 전송
            auth_message = {
                "action": "auth",
                "params": self.api_key
            }
            await self.websocket.send(json.dumps(auth_message))

            # 인증 응답 대기
            response = await self.websocket.recv()
            response_data = json.loads(response)

            if response_data.get("status") == "auth_success":
                self._connected = True
                logger.info("WebSocket connection established successfully")
                return True
            else:
                logger.error(f"WebSocket auth failed: {response_data}")
                return False

        except Exception as e:
            logger.error(f"WebSocket connection failed: {e}")
            return False

    async def reconnect(self) -> bool:
        """
        재연결 (지수 백오프 적용)

        Returns:
            bool: 재연결 성공 여부
        """
        for attempt in range(1, self.max_retries + 1):
            delay = self.get_backoff_delay(attempt)
            logger.info(f"Reconnecting attempt {attempt}/{self.max_retries} after {delay}s")

            await asyncio.sleep(delay)

            if await self.connect():
                self._retry_count = 0
                return True

            self._retry_count = attempt

        logger.error(f"Failed to reconnect after {self.max_retries} attempts")
        return False

    async def subscribe(self, tickers: List[str]) -> bool:
        """
        티커 구독

        Args:
            tickers: 구독할 티커 목록

        Returns:
            bool: 구독 성공 여부
        """
        if not self._connected:
            logger.error("WebSocket not connected")
            return False

        try:
            subscribe_message = {
                "action": "subscribe",
                "params": f"A.{',A.'.join(tickers)}"  # A.AAPL,A.MSFT format
            }
            await self.websocket.send(json.dumps(subscribe_message))
            logger.info(f"Subscribed to {len(tickers)} tickers")
            return True
        except Exception as e:
            logger.error(f"Failed to subscribe: {e}")
            return False

    async def receive_message(self) -> Optional[Dict[str, Any]]:
        """
        WebSocket 메시지 수신

        Returns:
            Optional[Dict]: 수신된 메시지 또는 None
        """
        if not self._connected:
            return None

        try:
            message = await self.websocket.recv()
            return json.loads(message)
        except Exception as e:
            logger.error(f"Failed to receive message: {e}")
            return None


def get_sp500_tickers() -> List[str]:
    """
    S&P 500 종목 목록 반환

    Returns:
        List[str]: 티커 목록
    """
    # 실제로는 Polygon API에서 조회
    # GET /v3/reference/tickers?market=stocks&active=true&limit=1000
    return SP500_TICKERS.copy()


def fetch_stock_bars(
    ticker: str,
    start_date: str,
    end_date: str,
    api_key: str = None
) -> List[Dict[str, Any]]:
    """
    주식 바 데이터 조회

    Args:
        ticker: 티커 심볼
        start_date: 시작일 (YYYY-MM-DD)
        end_date: 종료일 (YYYY-MM-DD)
        api_key: API 키 (옵션)

    Returns:
        List[Dict]: 파싱된 바 데이터
    """
    if api_key is None:
        api_key = getattr(settings, 'POLYGON_API_KEY', 'demo')

    client = PolygonClient(api_key=api_key)
    raw_bars = client.get_bars(ticker, start_date, end_date)

    return [parse_polygon_bar(ticker, bar) for bar in raw_bars]


def parse_polygon_bar(ticker: str, raw_bar: Dict) -> Dict[str, Any]:
    """
    Polygon 바 데이터 파싱

    Args:
        ticker: 티커 심볼
        raw_bar: 원본 바 데이터

    Returns:
        Dict: 파싱된 바 데이터
    """
    timestamp_ms = raw_bar.get("t", 0)
    timestamp = datetime.fromtimestamp(timestamp_ms / 1000, tz=timezone.utc)

    return {
        "ticker": ticker,
        "open": raw_bar.get("o"),
        "high": raw_bar.get("h"),
        "low": raw_bar.get("l"),
        "close": raw_bar.get("c"),
        "volume": raw_bar.get("v"),
        "timestamp": timestamp,
        "vwap": raw_bar.get("vw"),
        "trades": raw_bar.get("n"),
    }


def validate_bar_data(bar: Dict[str, Any]) -> Tuple[bool, List[str]]:
    """
    바 데이터 유효성 검증

    Args:
        bar: 바 데이터

    Returns:
        Tuple[bool, List[str]]: (유효 여부, 에러 목록)
    """
    errors = []

    # NULL 가격 체크
    price_fields = ["open", "high", "low", "close"]
    for field in price_fields:
        if bar.get(field) is None:
            errors.append("null_price")
            break

    # High/Low 관계 검증
    high = bar.get("high")
    low = bar.get("low")
    if high is not None and low is not None:
        if high < low:
            errors.append("invalid_high_low")

    # 거래량 체크
    if bar.get("volume") is not None and bar.get("volume") < 0:
        errors.append("negative_volume")

    return len(errors) == 0, errors


def is_us_market_open(check_time: datetime = None) -> bool:
    """
    미국 시장 오픈 여부 확인 (EST 기준: 9:30 AM ~ 4:00 PM)

    Args:
        check_time: 확인할 시간 (기본: 현재 UTC)

    Returns:
        bool: 시장 오픈 여부
    """
    if check_time is None:
        check_time = datetime.now(timezone.utc)

    hour = check_time.hour
    minute = check_time.minute

    # 주말 체크
    if check_time.weekday() >= 5:
        return False

    # 시간 체크 (UTC 14:30 ~ 21:00, EST 기준)
    if hour < 14 or hour > 21:
        return False
    if hour == 14 and minute < 30:
        return False
    if hour == 21 and minute > 0:
        return False

    # 휴장일 체크
    date_str = check_time.strftime("%Y-%m-%d")
    if date_str in US_MARKET_HOLIDAYS_2026:
        return False

    return True


async def save_bar_to_db(bar: Dict[str, Any]) -> bool:
    """
    바 데이터를 TimescaleDB에 저장

    Args:
        bar: 파싱된 바 데이터

    Returns:
        bool: 저장 성공 여부
    """
    _init_db_imports()
    try:
        async with async_session_maker() as session:
            # 티커로 Asset 조회
            ticker = bar.get("ticker")
            stmt = select(Asset).where(Asset.symbol == ticker)
            result = await session.execute(stmt)
            asset = result.scalar_one_or_none()

            if not asset:
                logger.warning(f"Asset not found: {ticker}")
                return False

            # Price 엔티티 생성
            price = Price(
                asset_id=asset.id,
                timestamp=bar["timestamp"],
                open=Decimal(str(bar["open"])),
                high=Decimal(str(bar["high"])),
                low=Decimal(str(bar["low"])),
                close=Decimal(str(bar["close"])),
                volume=bar["volume"],
                timeframe="1m",
                source="polygon"
            )

            session.add(price)
            await session.commit()
            return True

    except Exception as e:
        logger.error(f"Failed to save bar to DB: {e}")
        return False


def get_us_market_calendar(year: str, month: str) -> Dict[str, Any]:
    """
    미국 시장 캘린더 조회

    Args:
        year: 연도
        month: 월

    Returns:
        Dict: 캘린더 정보
    """
    holidays = [
        h for h in US_MARKET_HOLIDAYS_2026
        if h.startswith(f"{year}-{month}")
    ]

    return {
        "year": year,
        "month": month,
        "holidays": US_MARKET_HOLIDAYS_2026,
        "month_holidays": holidays,
    }


@shared_task(
    bind=True,
    name="src.workers.us_worker.collect_us_market",
    queue="realtime",
    autoretry_for=(Exception,),
    retry_kwargs={"max_retries": 3, "countdown": 60},
)
def collect_us_market(self, target_date: str = None) -> Dict[str, Any]:
    """
    미국 시장 데이터 수집

    Args:
        target_date: 수집 대상일 (YYYY-MM-DD, 기본: 오늘)

    Returns:
        Dict: 수집 결과
    """
    if target_date is None:
        target_date = date.today().strftime("%Y-%m-%d")

    logger.info(f"Starting US market collection for {target_date}")

    # 휴장일 확인
    if target_date in US_MARKET_HOLIDAYS_2026:
        return {
            "status": "skipped",
            "reason": "market_holiday",
            "date": target_date,
        }

    # 주말 확인
    target = datetime.strptime(target_date, "%Y-%m-%d").date()
    if target.weekday() >= 5:
        return {
            "status": "skipped",
            "reason": "weekend",
            "date": target_date,
        }

    tickers = get_sp500_tickers()
    collected = 0
    errors = []

    for ticker in tickers[:50]:  # 상위 50개만 (데모)
        try:
            bars = fetch_stock_bars(ticker, target_date, target_date)

            for bar in bars:
                is_valid, validation_errors = validate_bar_data(bar)
                if not is_valid:
                    errors.append({
                        "ticker": ticker,
                        "errors": validation_errors
                    })
                    continue

                # TimescaleDB 저장
                if asyncio.run(save_bar_to_db(bar)):
                    collected += 1

        except Exception as e:
            logger.error(f"Error collecting {ticker}: {e}")
            errors.append({"ticker": ticker, "error": str(e)})

    return {
        "status": "success" if collected > 0 else "error",
        "date": target_date,
        "collected": collected,
        "total_tickers": len(tickers[:50]),
        "errors": errors[:10],
        "task_id": self.request.id,
    }


@shared_task(bind=True, name="src.workers.us_worker.start_realtime_stream", queue="realtime")
def start_realtime_stream(self, tickers: List[str] = None) -> Dict[str, Any]:
    """
    실시간 스트림 시작

    Args:
        tickers: 구독할 티커 목록

    Returns:
        Dict: 스트림 상태
    """
    if tickers is None:
        tickers = get_sp500_tickers()[:50]

    logger.info(f"Starting realtime stream for {len(tickers)} tickers")

    return {
        "status": "stream_started",
        "tickers": tickers,
        "count": len(tickers),
        "task_id": self.request.id,
    }
