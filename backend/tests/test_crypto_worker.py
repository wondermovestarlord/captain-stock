"""
Crypto Data Collection Worker Tests

Upbit WebSocket 기반 암호화폐 실시간 데이터 수집 테스트
"""

import pytest
from datetime import datetime, timezone
from unittest.mock import patch, MagicMock, AsyncMock
import asyncio
import json


class TestCryptoWorkerConfiguration:
    """Crypto 워커 설정 테스트"""

    def test_crypto_worker_exists(self):
        """Crypto 워커 모듈 존재 확인"""
        from src.workers.crypto_worker import collect_crypto_stream
        assert collect_crypto_stream is not None

    def test_worker_queue_is_realtime(self):
        """realtime 큐에서 실행 확인"""
        from src.workers.crypto_worker import collect_crypto_stream
        assert collect_crypto_stream.queue == "realtime"


class TestUpbitClient:
    """Upbit 클라이언트 테스트"""

    def test_get_top_cryptos(self):
        """상위 50 암호화폐 목록 조회"""
        from src.workers.crypto_worker import get_top_cryptos

        cryptos = get_top_cryptos()

        assert isinstance(cryptos, list)
        assert len(cryptos) >= 50
        # 주요 암호화폐 포함 확인
        assert "KRW-BTC" in cryptos
        assert "KRW-ETH" in cryptos
        assert "KRW-XRP" in cryptos

    def test_upbit_websocket_manager_exists(self):
        """Upbit WebSocket 매니저 존재"""
        from src.workers.crypto_worker import UpbitWebSocketManager

        manager = UpbitWebSocketManager()
        assert manager is not None


class TestWebSocketConnection:
    """WebSocket 연결 테스트"""

    def test_websocket_url(self):
        """WebSocket URL 확인"""
        from src.workers.crypto_worker import UpbitWebSocketManager

        manager = UpbitWebSocketManager()
        assert manager.ws_url == "wss://api.upbit.com/websocket/v1"

    def test_heartbeat_interval(self):
        """하트비트 간격 확인"""
        from src.workers.crypto_worker import UpbitWebSocketManager

        manager = UpbitWebSocketManager()
        # Upbit은 120초 PING 필요
        assert manager.heartbeat_interval <= 120

    def test_reconnection_logic(self):
        """재연결 로직 확인"""
        from src.workers.crypto_worker import UpbitWebSocketManager

        manager = UpbitWebSocketManager()
        assert hasattr(manager, 'reconnect')
        assert hasattr(manager, 'max_retries')


class TestSubscriptionFormats:
    """구독 메시지 형식 테스트"""

    def test_ticker_subscription_format(self):
        """체결(Ticker) 구독 메시지 형식"""
        from src.workers.crypto_worker import create_ticker_subscription

        subscription = create_ticker_subscription(["KRW-BTC", "KRW-ETH"])

        assert isinstance(subscription, list)
        # Upbit 형식: [ticket, type, codes]
        assert len(subscription) == 3
        assert subscription[0].get("ticket") is not None
        assert subscription[1].get("type") == "ticker"
        assert "KRW-BTC" in subscription[1].get("codes")

    def test_orderbook_subscription_format(self):
        """오더북 구독 메시지 형식"""
        from src.workers.crypto_worker import create_orderbook_subscription

        subscription = create_orderbook_subscription(["KRW-BTC"])

        assert isinstance(subscription, list)
        assert subscription[1].get("type") == "orderbook"

    def test_trade_subscription_format(self):
        """체결(Trade) 구독 메시지 형식"""
        from src.workers.crypto_worker import create_trade_subscription

        subscription = create_trade_subscription(["KRW-BTC"])

        assert isinstance(subscription, list)
        assert subscription[1].get("type") == "trade"


class TestDataProcessing:
    """데이터 처리 테스트"""

    def test_parse_ticker_message(self):
        """Ticker 메시지 파싱"""
        from src.workers.crypto_worker import parse_upbit_message

        raw_message = {
            "type": "ticker",
            "code": "KRW-BTC",
            "trade_price": 50000000.0,
            "trade_volume": 0.1,
            "timestamp": 1706745600000,
        }

        parsed = parse_upbit_message(raw_message)

        assert parsed["type"] == "ticker"
        assert parsed["symbol"] == "KRW-BTC"
        assert parsed["price"] == 50000000.0

    def test_parse_orderbook_message(self):
        """Orderbook 메시지 파싱"""
        from src.workers.crypto_worker import parse_upbit_message

        raw_message = {
            "type": "orderbook",
            "code": "KRW-BTC",
            "orderbook_units": [
                {"ask_price": 50001000, "bid_price": 49999000,
                 "ask_size": 1.0, "bid_size": 2.0}
            ],
            "timestamp": 1706745600000,
        }

        parsed = parse_upbit_message(raw_message)

        assert parsed["type"] == "orderbook"
        assert "orderbook_units" in parsed

    def test_validate_crypto_data(self):
        """암호화폐 데이터 유효성 검증"""
        from src.workers.crypto_worker import validate_crypto_data

        valid_data = {
            "symbol": "KRW-BTC",
            "price": 50000000.0,
            "volume": 0.1,
        }

        is_valid, errors = validate_crypto_data(valid_data)
        assert is_valid is True
        assert len(errors) == 0

    def test_invalid_price_rejected(self):
        """유효하지 않은 가격 거부"""
        from src.workers.crypto_worker import validate_crypto_data

        invalid_data = {
            "symbol": "KRW-BTC",
            "price": None,
            "volume": 0.1,
        }

        is_valid, errors = validate_crypto_data(invalid_data)
        assert is_valid is False
        assert "null_price" in errors


class Test24x7Streaming:
    """24/7 스트리밍 테스트"""

    def test_continuous_mode(self):
        """연속 스트리밍 모드 확인"""
        from src.workers.crypto_worker import UpbitWebSocketManager

        manager = UpbitWebSocketManager()
        # 24/7 스트리밍 플래그
        assert manager.continuous_mode is True

    def test_no_market_hours_check(self):
        """암호화폐는 시장 시간 체크 없음"""
        from src.workers.crypto_worker import is_crypto_market_open

        # 항상 True 반환 (24/7)
        assert is_crypto_market_open() is True
        assert is_crypto_market_open(datetime(2026, 1, 1, 0, 0, 0)) is True


class TestLatencyRequirement:
    """지연 시간 요구사항 테스트"""

    def test_message_processing_latency(self):
        """메시지 처리 지연 < 100ms 확인"""
        import time
        from src.workers.crypto_worker import parse_upbit_message

        raw_message = {
            "type": "ticker",
            "code": "KRW-BTC",
            "trade_price": 50000000.0,
            "trade_volume": 0.1,
            "timestamp": 1706745600000,
        }

        start = time.time()
        for _ in range(1000):  # 1000회 처리
            parse_upbit_message(raw_message)
        elapsed = time.time() - start

        avg_latency = (elapsed / 1000) * 1000  # ms
        assert avg_latency < 100, f"Latency {avg_latency:.2f}ms > 100ms"


class TestHealthMonitoring:
    """연결 상태 모니터링 테스트"""

    def test_health_check_method(self):
        """헬스체크 메서드 존재"""
        from src.workers.crypto_worker import UpbitWebSocketManager

        manager = UpbitWebSocketManager()
        assert hasattr(manager, 'is_healthy')
        assert hasattr(manager, 'last_message_time')

    def test_connection_status(self):
        """연결 상태 조회"""
        from src.workers.crypto_worker import UpbitWebSocketManager

        manager = UpbitWebSocketManager()
        status = manager.get_status()

        assert "connected" in status
        assert "uptime" in status
        assert "messages_received" in status


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
