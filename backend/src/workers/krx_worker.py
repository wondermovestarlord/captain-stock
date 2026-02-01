"""
KRX Data Collection Worker

pykrx 기반 한국 주식 시장 데이터 수집 워커
"""

from celery import shared_task
from typing import Dict, Any, List, Optional, Tuple
from datetime import date, datetime, timedelta
import logging
import pandas as pd
from pykrx import stock

from src.core.config import settings

logger = logging.getLogger(__name__)

# Redis 분산 락 (옵션)
_redis_client = None


def get_redis_client():
    """
    Redis 클라이언트 반환

    Returns:
        Redis: Redis 클라이언트
    """
    global _redis_client
    if _redis_client is None:
        import redis
        _redis_client = redis.from_url(settings.REDIS_URL)
    return _redis_client


def get_market_tickers(market: str = "KOSPI") -> List[str]:
    """
    시장별 종목 코드 조회

    Args:
        market: 시장 구분 (KOSPI, KOSDAQ, KONEX)

    Returns:
        List[str]: 종목 코드 목록
    """
    try:
        today = date.today().strftime("%Y%m%d")
        tickers = stock.get_market_ticker_list(today, market=market)
        return list(tickers)
    except Exception as e:
        logger.error(f"Failed to get {market} tickers: {e}")
        return []


def fetch_stock_ohlcv(
    ticker: str,
    start_date: str,
    end_date: str
) -> pd.DataFrame:
    """
    종목 OHLCV 데이터 조회

    Args:
        ticker: 종목 코드
        start_date: 시작일 (YYYYMMDD)
        end_date: 종료일 (YYYYMMDD)

    Returns:
        DataFrame: OHLCV 데이터
    """
    try:
        df = stock.get_market_ohlcv_by_date(start_date, end_date, ticker)
        return df
    except Exception as e:
        logger.error(f"Failed to fetch OHLCV for {ticker}: {e}")
        return pd.DataFrame()


def validate_ohlcv_data(data: pd.DataFrame) -> Tuple[bool, List[str]]:
    """
    OHLCV 데이터 유효성 검증

    Args:
        data: OHLCV DataFrame

    Returns:
        Tuple[bool, List[str]]: (유효 여부, 에러 목록)
    """
    errors = []

    if data.empty:
        return True, errors

    # 가격 컬럼 NULL 체크
    price_columns = ["시가", "고가", "저가", "종가"]
    for col in price_columns:
        if col in data.columns and data[col].isnull().any():
            errors.append("null_price")
            break

    # 거래량 0 체크
    if "거래량" in data.columns:
        if (data["거래량"] == 0).any():
            errors.append("zero_volume")

    return len(errors) == 0, errors


def is_trading_day(check_date: date) -> bool:
    """
    거래일 여부 확인

    Args:
        check_date: 확인할 날짜

    Returns:
        bool: 거래일 여부
    """
    # 주말 체크
    if check_date.weekday() >= 5:  # 토(5), 일(6)
        return False

    # pykrx로 거래일 확인
    try:
        date_str = check_date.strftime("%Y%m%d")
        trading_days = stock.get_previous_business_days(
            check_date.strftime("%Y"),
            check_date.strftime("%m")
        )
        return date_str in [d.strftime("%Y%m%d") for d in trading_days]
    except Exception:
        # pykrx 오류 시 주말만 체크
        return check_date.weekday() < 5


def get_trading_days(year: str, month: str) -> List[str]:
    """
    해당 월 거래일 목록 조회

    Args:
        year: 연도 (YYYY)
        month: 월 (MM)

    Returns:
        List[str]: 거래일 목록 (YYYYMMDD)
    """
    try:
        trading_days = stock.get_previous_business_days(year, month)
        return [d.strftime("%Y%m%d") for d in trading_days]
    except Exception as e:
        logger.error(f"Failed to get trading days: {e}")
        return []


def acquire_collection_lock(
    ticker: str,
    date_str: str,
    expire_seconds: int = 300
) -> Optional[Any]:
    """
    데이터 수집 분산 락 획득

    Args:
        ticker: 종목 코드
        date_str: 날짜 (YYYYMMDD)
        expire_seconds: 만료 시간 (초)

    Returns:
        Lock: 락 객체 또는 None
    """
    try:
        redis_client = get_redis_client()
        lock_key = f"krx_collect_lock:{ticker}:{date_str}"

        # SET NX (Not eXists) 사용
        acquired = redis_client.set(
            lock_key,
            "locked",
            nx=True,
            ex=expire_seconds
        )

        if acquired:
            # 간단한 락 객체 반환
            class SimpleLock:
                def __init__(self, client, key):
                    self.client = client
                    self.key = key

                def release(self):
                    self.client.delete(self.key)

            return SimpleLock(redis_client, lock_key)
        return None
    except Exception as e:
        logger.error(f"Failed to acquire lock: {e}")
        return None


def get_top_stocks(limit: int = 200) -> List[Dict[str, Any]]:
    """
    시가총액 상위 종목 조회

    Args:
        limit: 조회 개수

    Returns:
        List[Dict]: 종목 정보 목록
    """
    try:
        today = date.today().strftime("%Y%m%d")

        # KOSPI 시총 조회
        kospi_cap = stock.get_market_cap_by_ticker(today, market="KOSPI")
        kospi_cap["market"] = "KOSPI"

        # KOSDAQ 시총 조회
        kosdaq_cap = stock.get_market_cap_by_ticker(today, market="KOSDAQ")
        kosdaq_cap["market"] = "KOSDAQ"

        # 합치기
        all_stocks = pd.concat([kospi_cap, kosdaq_cap])
        all_stocks = all_stocks.sort_values("시가총액", ascending=False)

        # 상위 N개
        top = all_stocks.head(limit)

        result = []
        for ticker, row in top.iterrows():
            result.append({
                "ticker": ticker,
                "market": row["market"],
                "market_cap": row["시가총액"],
            })

        return result
    except Exception as e:
        logger.error(f"Failed to get top stocks: {e}")
        return []


@shared_task(
    bind=True,
    name="src.workers.krx_worker.collect_krx_daily",
    queue="realtime",
    autoretry_for=(Exception,),
    retry_kwargs={"max_retries": 3, "countdown": 60},
)
def collect_krx_daily(self, target_date: str = None) -> Dict[str, Any]:
    """
    KRX 일일 시세 수집

    Args:
        target_date: 수집 대상일 (YYYYMMDD, 기본: 오늘)

    Returns:
        Dict: 수집 결과
    """
    if target_date is None:
        target_date = date.today().strftime("%Y%m%d")

    logger.info(f"Starting KRX daily collection for {target_date}")

    # 거래일 확인
    target = datetime.strptime(target_date, "%Y%m%d").date()
    if not is_trading_day(target):
        logger.info(f"{target_date} is not a trading day, skipping")
        return {
            "status": "skipped",
            "reason": "not_trading_day",
            "date": target_date,
        }

    # 상위 200 종목
    top_stocks = get_top_stocks(limit=200)
    if not top_stocks:
        return {"status": "error", "reason": "no_stocks_found"}

    collected = 0
    errors = []

    for stock_info in top_stocks:
        ticker = stock_info["ticker"]

        # 분산 락 획득
        lock = acquire_collection_lock(ticker, target_date)
        if lock is None:
            logger.debug(f"Lock not acquired for {ticker}, skipping")
            continue

        try:
            # OHLCV 데이터 조회
            data = fetch_stock_ohlcv(ticker, target_date, target_date)

            if data.empty:
                continue

            # 데이터 검증
            is_valid, validation_errors = validate_ohlcv_data(data)
            if not is_valid:
                errors.append({
                    "ticker": ticker,
                    "errors": validation_errors
                })
                continue

            # TODO: DB 저장 (향후 구현)
            # await save_price_data(ticker, data)

            collected += 1

        except Exception as e:
            logger.error(f"Error collecting {ticker}: {e}")
            errors.append({"ticker": ticker, "error": str(e)})

        finally:
            if lock:
                lock.release()

    logger.info(f"KRX collection complete: {collected} stocks collected")

    return {
        "status": "success" if collected > 0 else "partial",
        "date": target_date,
        "collected": collected,
        "total": len(top_stocks),
        "errors": errors[:10],  # 상위 10개 에러만
        "task_id": self.request.id,
    }


@shared_task(
    bind=True,
    name="src.workers.krx_worker.collect_stock_history",
    queue="realtime",
)
def collect_stock_history(
    self,
    ticker: str,
    start_date: str,
    end_date: str
) -> Dict[str, Any]:
    """
    개별 종목 히스토리 수집

    Args:
        ticker: 종목 코드
        start_date: 시작일 (YYYYMMDD)
        end_date: 종료일 (YYYYMMDD)

    Returns:
        Dict: 수집 결과
    """
    logger.info(f"Collecting history for {ticker}: {start_date} ~ {end_date}")

    data = fetch_stock_ohlcv(ticker, start_date, end_date)

    if data.empty:
        return {
            "status": "empty",
            "ticker": ticker,
            "rows": 0,
        }

    is_valid, errors = validate_ohlcv_data(data)

    return {
        "status": "success" if is_valid else "invalid",
        "ticker": ticker,
        "rows": len(data),
        "start": start_date,
        "end": end_date,
        "validation_errors": errors,
        "task_id": self.request.id,
    }
