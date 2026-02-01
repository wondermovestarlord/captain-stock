"""
KRX Data Collection Worker Tests

pykrx 기반 한국 주식 데이터 수집 테스트
"""

import pytest
from datetime import date, datetime, timedelta
from unittest.mock import patch, MagicMock, AsyncMock
import pandas as pd


class TestKRXWorkerConfiguration:
    """KRX 워커 설정 테스트"""

    def test_krx_worker_exists(self):
        """KRX 워커 모듈 존재 확인"""
        from src.workers.krx_worker import collect_krx_daily
        assert collect_krx_daily is not None

    def test_worker_queue_is_realtime(self):
        """realtime 큐에서 실행 확인"""
        from src.workers.krx_worker import collect_krx_daily
        assert collect_krx_daily.queue == "realtime"


class TestKRXDataCollection:
    """KRX 데이터 수집 테스트"""

    def test_fetch_kospi_tickers(self):
        """KOSPI 종목 코드 조회"""
        from src.workers.krx_worker import get_market_tickers

        tickers = get_market_tickers("KOSPI")

        assert isinstance(tickers, list)
        assert len(tickers) > 0
        # 삼성전자 (005930) 포함 확인
        assert "005930" in tickers

    def test_fetch_kosdaq_tickers(self):
        """KOSDAQ 종목 코드 조회"""
        from src.workers.krx_worker import get_market_tickers

        tickers = get_market_tickers("KOSDAQ")

        assert isinstance(tickers, list)
        assert len(tickers) > 0

    def test_fetch_ohlcv_data(self):
        """OHLCV 데이터 조회 테스트"""
        from src.workers.krx_worker import fetch_stock_ohlcv

        # 삼성전자 (005930) 데이터 조회
        today = date.today()
        start_date = today - timedelta(days=30)

        data = fetch_stock_ohlcv(
            ticker="005930",
            start_date=start_date.strftime("%Y%m%d"),
            end_date=today.strftime("%Y%m%d")
        )

        assert isinstance(data, pd.DataFrame)
        if not data.empty:
            # OHLCV 컬럼 확인
            expected_columns = ["시가", "고가", "저가", "종가", "거래량"]
            for col in expected_columns:
                assert col in data.columns

    def test_data_validation_no_null_prices(self):
        """가격 데이터 NULL 검증"""
        from src.workers.krx_worker import validate_ohlcv_data

        # 유효한 데이터
        valid_data = pd.DataFrame({
            "시가": [50000, 51000],
            "고가": [52000, 53000],
            "저가": [49000, 50000],
            "종가": [51000, 52000],
            "거래량": [100000, 150000]
        })

        is_valid, errors = validate_ohlcv_data(valid_data)
        assert is_valid is True
        assert len(errors) == 0

    def test_data_validation_null_price_rejected(self):
        """NULL 가격 데이터 거부"""
        from src.workers.krx_worker import validate_ohlcv_data

        # NULL 가격 포함 데이터
        invalid_data = pd.DataFrame({
            "시가": [50000, None],
            "고가": [52000, 53000],
            "저가": [49000, 50000],
            "종가": [51000, 52000],
            "거래량": [100000, 150000]
        })

        is_valid, errors = validate_ohlcv_data(invalid_data)
        assert is_valid is False
        assert "null_price" in errors

    def test_data_validation_zero_volume_rejected(self):
        """거래량 0 데이터 거부"""
        from src.workers.krx_worker import validate_ohlcv_data

        # 거래량 0 포함 데이터
        invalid_data = pd.DataFrame({
            "시가": [50000, 51000],
            "고가": [52000, 53000],
            "저가": [49000, 50000],
            "종가": [51000, 52000],
            "거래량": [100000, 0]
        })

        is_valid, errors = validate_ohlcv_data(invalid_data)
        assert is_valid is False
        assert "zero_volume" in errors


class TestTradingCalendar:
    """거래일 캘린더 테스트"""

    def test_is_trading_day(self):
        """거래일 확인"""
        from src.workers.krx_worker import is_trading_day

        # 평일 테스트 (실제 공휴일은 pykrx가 처리)
        # 토요일은 항상 비거래일
        saturday = date(2026, 1, 31)  # 토요일
        assert is_trading_day(saturday) is False

        # 일요일도 비거래일
        sunday = date(2026, 2, 1)  # 일요일
        assert is_trading_day(sunday) is False

    def test_skip_holidays(self):
        """공휴일 스킵 확인"""
        from src.workers.krx_worker import get_trading_days

        # 2026년 1월 거래일 조회
        days = get_trading_days("2026", "01")

        assert isinstance(days, list)
        # 1월 1일 (신정) 제외 확인
        assert "20260101" not in days


def _is_redis_available():
    """Redis 연결 가능 여부 확인"""
    try:
        import redis
        r = redis.from_url("redis://localhost:6379/0")
        r.ping()
        return True
    except Exception:
        return False


class TestDistributedLock:
    """분산 락 테스트"""

    @pytest.mark.skipif(
        not _is_redis_available(),
        reason="Redis not available"
    )
    def test_redlock_prevents_duplicate(self):
        """Redlock으로 중복 실행 방지"""
        from src.workers.krx_worker import acquire_collection_lock

        # 첫 번째 락 획득 성공
        lock1 = acquire_collection_lock("005930", "20260101")
        assert lock1 is not None

        # 두 번째 락 획득 실패 (이미 락 보유)
        lock2 = acquire_collection_lock("005930", "20260101")
        assert lock2 is None

        # 락 해제
        if lock1:
            lock1.release()


class TestTop200Coverage:
    """상위 200 종목 커버리지 테스트"""

    def test_get_top_200_by_market_cap(self):
        """시가총액 상위 200 종목 조회"""
        from src.workers.krx_worker import get_top_stocks

        # KOSPI + KOSDAQ 합쳐서 200개
        top_stocks = get_top_stocks(limit=200)

        assert isinstance(top_stocks, list)
        # API가 정상 응답하면 최소 1개 이상
        if len(top_stocks) > 0:
            assert len(top_stocks) <= 200
            # 종목 구조 확인
            assert "ticker" in top_stocks[0]
            assert "market" in top_stocks[0]
            assert "market_cap" in top_stocks[0]


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
