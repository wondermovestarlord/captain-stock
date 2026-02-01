"""
US Market Data Collection Worker Tests

Polygon.io 기반 미국 주식 실시간 데이터 수집 테스트
"""

import pytest
from datetime import datetime, date
from unittest.mock import patch, MagicMock, AsyncMock
import asyncio


class TestUSWorkerConfiguration:
    """US 워커 설정 테스트"""

    def test_us_worker_exists(self):
        """US 워커 모듈 존재 확인"""
        from src.workers.us_worker import collect_us_market
        assert collect_us_market is not None

    def test_worker_queue_is_realtime(self):
        """realtime 큐에서 실행 확인"""
        from src.workers.us_worker import collect_us_market
        assert collect_us_market.queue == "realtime"


class TestPolygonClient:
    """Polygon.io 클라이언트 테스트"""

    def test_client_initialization(self):
        """클라이언트 초기화 테스트"""
        from src.workers.us_worker import PolygonClient

        client = PolygonClient(api_key="test_key")
        assert client is not None
        assert client.api_key == "test_key"

    def test_get_sp500_tickers(self):
        """S&P 500 종목 조회"""
        from src.workers.us_worker import get_sp500_tickers

        tickers = get_sp500_tickers()

        assert isinstance(tickers, list)
        assert len(tickers) > 0
        # 주요 종목 포함 확인
        assert "AAPL" in tickers
        assert "MSFT" in tickers
        assert "GOOGL" in tickers

    @patch('src.workers.us_worker.requests.get')
    def test_fetch_stock_bars(self, mock_get):
        """1분봉 데이터 조회 테스트"""
        from src.workers.us_worker import fetch_stock_bars

        # Mock 응답
        mock_response = MagicMock()
        mock_response.json.return_value = {
            "results": [
                {
                    "o": 150.0,
                    "h": 151.0,
                    "l": 149.0,
                    "c": 150.5,
                    "v": 1000000,
                    "t": 1706745600000,
                }
            ]
        }
        mock_response.status_code = 200
        mock_get.return_value = mock_response

        bars = fetch_stock_bars("AAPL", "2026-02-01", "2026-02-01")

        assert isinstance(bars, list)
        assert len(bars) > 0
        assert bars[0]["open"] == 150.0
        assert bars[0]["high"] == 151.0


class TestWebSocketConnection:
    """WebSocket 연결 테스트"""

    def test_websocket_manager_exists(self):
        """WebSocket 매니저 존재"""
        from src.workers.us_worker import PolygonWebSocketManager

        manager = PolygonWebSocketManager(api_key="test_key")
        assert manager is not None

    def test_reconnection_config(self):
        """재연결 설정 확인"""
        from src.workers.us_worker import PolygonWebSocketManager

        manager = PolygonWebSocketManager(api_key="test_key")

        # 3회 재시도
        assert manager.max_retries == 3
        # Exponential backoff
        assert hasattr(manager, 'get_backoff_delay')

    def test_exponential_backoff(self):
        """지수 백오프 테스트"""
        from src.workers.us_worker import PolygonWebSocketManager

        manager = PolygonWebSocketManager(api_key="test_key")

        # 1차: 1초, 2차: 2초, 3차: 4초
        assert manager.get_backoff_delay(1) == 1
        assert manager.get_backoff_delay(2) == 2
        assert manager.get_backoff_delay(3) == 4


class TestDataProcessing:
    """데이터 처리 테스트"""

    def test_parse_polygon_bar(self):
        """Polygon 바 데이터 파싱"""
        from src.workers.us_worker import parse_polygon_bar

        raw_bar = {
            "o": 150.0,
            "h": 151.0,
            "l": 149.0,
            "c": 150.5,
            "v": 1000000,
            "t": 1706745600000,  # Unix timestamp (ms)
        }

        parsed = parse_polygon_bar("AAPL", raw_bar)

        assert parsed["ticker"] == "AAPL"
        assert parsed["open"] == 150.0
        assert parsed["high"] == 151.0
        assert parsed["low"] == 149.0
        assert parsed["close"] == 150.5
        assert parsed["volume"] == 1000000
        assert "timestamp" in parsed

    def test_validate_bar_data(self):
        """바 데이터 유효성 검증"""
        from src.workers.us_worker import validate_bar_data

        valid_bar = {
            "ticker": "AAPL",
            "open": 150.0,
            "high": 151.0,
            "low": 149.0,
            "close": 150.5,
            "volume": 1000000,
        }

        is_valid, errors = validate_bar_data(valid_bar)
        assert is_valid is True
        assert len(errors) == 0

    def test_invalid_bar_rejected(self):
        """유효하지 않은 데이터 거부"""
        from src.workers.us_worker import validate_bar_data

        invalid_bar = {
            "ticker": "AAPL",
            "open": None,  # NULL 가격
            "high": 151.0,
            "low": 149.0,
            "close": 150.5,
            "volume": 1000000,
        }

        is_valid, errors = validate_bar_data(invalid_bar)
        assert is_valid is False
        assert "null_price" in errors

    def test_high_low_validation(self):
        """High/Low 관계 검증"""
        from src.workers.us_worker import validate_bar_data

        # High < Low (비정상)
        invalid_bar = {
            "ticker": "AAPL",
            "open": 150.0,
            "high": 149.0,  # High < Low
            "low": 151.0,
            "close": 150.5,
            "volume": 1000000,
        }

        is_valid, errors = validate_bar_data(invalid_bar)
        assert is_valid is False
        assert "invalid_high_low" in errors


class TestMarketHours:
    """거래 시간 테스트"""

    def test_is_market_open(self):
        """미국 시장 오픈 시간 확인"""
        from src.workers.us_worker import is_us_market_open

        # 뉴욕 시간 기준 9:30 AM ~ 4:00 PM (ET)
        # UTC 기준 14:30 ~ 21:00

        # 시장 오픈 시간 (가정)
        # 실제로는 timezone 변환 필요
        assert callable(is_us_market_open)

    def test_get_market_calendar(self):
        """미국 시장 캘린더 조회"""
        from src.workers.us_worker import get_us_market_calendar

        # 2026년 1월 휴장일 확인
        calendar = get_us_market_calendar("2026", "01")

        assert isinstance(calendar, dict)
        assert "holidays" in calendar
        # 신정 (1월 1일) 휴장
        assert "2026-01-01" in calendar["holidays"]


class TestLatencyRequirement:
    """지연 시간 요구사항 테스트"""

    def test_message_processing_latency(self):
        """메시지 처리 지연 < 500ms 확인"""
        import time
        from src.workers.us_worker import parse_polygon_bar

        raw_bar = {
            "o": 150.0, "h": 151.0, "l": 149.0, "c": 150.5,
            "v": 1000000, "t": 1706745600000,
        }

        start = time.time()
        for _ in range(100):  # 100회 처리
            parse_polygon_bar("AAPL", raw_bar)
        elapsed = time.time() - start

        avg_latency = (elapsed / 100) * 1000  # ms
        assert avg_latency < 500, f"Latency {avg_latency:.2f}ms > 500ms"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
