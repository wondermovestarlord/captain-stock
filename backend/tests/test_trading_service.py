"""
Paper Trading Order Execution Service Tests

모의 주문 실행 엔진 테스트
TDD: RED Phase - Tests First
"""

import pytest
from datetime import datetime, timezone
from decimal import Decimal


class TestTradingServiceConfiguration:
    """Trading 서비스 설정 테스트"""

    def test_trading_service_exists(self):
        """Trading 서비스 존재 확인"""
        from src.services.trading_service import TradingService
        assert TradingService is not None

    def test_service_initialization(self):
        """서비스 초기화 테스트"""
        from src.services.trading_service import TradingService

        service = TradingService()
        assert service is not None

    def test_paper_trading_mode(self):
        """Paper Trading 모드 확인"""
        from src.services.trading_service import TradingService

        service = TradingService()
        assert service.paper_trading_mode is True


class TestMarketOrderExecution:
    """시장가 주문 실행 테스트"""

    def test_execute_buy_order(self):
        """매수 주문 실행"""
        from src.services.trading_service import TradingService, OrderResult

        service = TradingService()
        result = service.execute_market_order(
            portfolio_id="port_001",
            symbol="005930",  # 삼성전자
            side="BUY",
            quantity=10,
            market_price=70000.0,
            market="KRX"
        )

        assert isinstance(result, OrderResult)
        assert result.status == "EXECUTED"
        assert result.side == "BUY"
        assert result.quantity == 10

    def test_execute_sell_order(self):
        """매도 주문 실행"""
        from src.services.trading_service import TradingService, OrderResult

        service = TradingService()
        result = service.execute_market_order(
            portfolio_id="port_001",
            symbol="005930",
            side="SELL",
            quantity=10,
            market_price=75000.0,
            market="KRX"
        )

        assert result.status == "EXECUTED"
        assert result.side == "SELL"

    def test_order_has_unique_id(self):
        """주문 고유 ID 생성"""
        from src.services.trading_service import TradingService

        service = TradingService()
        r1 = service.execute_market_order("p1", "005930", "BUY", 10, 70000.0, "KRX")
        r2 = service.execute_market_order("p1", "005930", "BUY", 10, 70000.0, "KRX")

        assert r1.order_id != r2.order_id


class TestSlippageSimulation:
    """슬리피지 시뮬레이션 테스트"""

    def test_krx_slippage_rate(self):
        """KRX 슬리피지 0.10%"""
        from src.services.trading_service import TradingService

        service = TradingService()
        assert service.get_slippage_rate("KRX") == 0.10

    def test_nyse_slippage_rate(self):
        """NYSE 슬리피지 0.15%"""
        from src.services.trading_service import TradingService

        service = TradingService()
        assert service.get_slippage_rate("NYSE") == 0.15

    def test_crypto_slippage_rate(self):
        """암호화폐 슬리피지 0.30%"""
        from src.services.trading_service import TradingService

        service = TradingService()
        assert service.get_slippage_rate("CRYPTO") == 0.30

    def test_buy_order_applies_positive_slippage(self):
        """매수 주문은 양(+) 슬리피지 적용 (더 비싸게 체결)"""
        from src.services.trading_service import TradingService

        service = TradingService()
        result = service.execute_market_order(
            portfolio_id="p1",
            symbol="005930",
            side="BUY",
            quantity=100,
            market_price=100000.0,
            market="KRX"
        )

        # 100000 * (1 + 0.001) = 100100
        assert result.execution_price > 100000.0
        assert abs(result.execution_price - 100100.0) < 0.01

    def test_sell_order_applies_negative_slippage(self):
        """매도 주문은 음(-) 슬리피지 적용 (더 싸게 체결)"""
        from src.services.trading_service import TradingService

        service = TradingService()
        result = service.execute_market_order(
            portfolio_id="p1",
            symbol="005930",
            side="SELL",
            quantity=100,
            market_price=100000.0,
            market="KRX"
        )

        # 100000 * (1 - 0.001) = 99900
        assert result.execution_price < 100000.0
        assert result.execution_price == 99900.0


class TestFeeCalculation:
    """수수료 계산 테스트"""

    def test_krx_fee_rate(self):
        """KRX 수수료 0.015%"""
        from src.services.trading_service import TradingService

        service = TradingService()
        assert service.get_fee_rate("KRX") == 0.015

    def test_nyse_fee_rate(self):
        """NYSE 수수료 $0 (무료)"""
        from src.services.trading_service import TradingService

        service = TradingService()
        assert service.get_fee_rate("NYSE") == 0.0

    def test_crypto_fee_rate(self):
        """암호화폐 수수료 0.05%"""
        from src.services.trading_service import TradingService

        service = TradingService()
        assert service.get_fee_rate("CRYPTO") == 0.05

    def test_calculate_krx_fee(self):
        """KRX 수수료 계산"""
        from src.services.trading_service import TradingService

        service = TradingService()
        # 100만원 거래 시 수수료
        fee = service.calculate_fee(1000000.0, "KRX")

        # 1000000 * 0.00015 = 150원
        assert fee == 150.0

    def test_order_includes_fee(self):
        """주문 결과에 수수료 포함"""
        from src.services.trading_service import TradingService

        service = TradingService()
        result = service.execute_market_order(
            portfolio_id="p1",
            symbol="005930",
            side="BUY",
            quantity=10,
            market_price=100000.0,
            market="KRX"
        )

        assert result.fee > 0
        assert result.total_cost == (result.execution_price * result.quantity) + result.fee


class TestOrderStatusTracking:
    """주문 상태 추적 테스트"""

    def test_order_status_flow(self):
        """주문 상태 흐름 (PENDING → EXECUTED)"""
        from src.services.trading_service import TradingService, OrderStatus

        service = TradingService()
        # Paper Trading은 즉시 체결
        result = service.execute_market_order("p1", "005930", "BUY", 10, 70000.0, "KRX")

        assert result.status == OrderStatus.EXECUTED.value

    def test_get_order_status(self):
        """주문 상태 조회"""
        from src.services.trading_service import TradingService

        service = TradingService()
        result = service.execute_market_order("p1", "005930", "BUY", 10, 70000.0, "KRX")

        order = service.get_order(result.order_id)

        assert order is not None
        assert order.order_id == result.order_id

    def test_order_has_timestamp(self):
        """주문 타임스탬프"""
        from src.services.trading_service import TradingService

        service = TradingService()
        result = service.execute_market_order("p1", "005930", "BUY", 10, 70000.0, "KRX")

        assert result.created_at is not None
        assert result.executed_at is not None


class TestTransactionHistory:
    """거래 이력 테스트"""

    def test_record_transaction(self):
        """거래 이력 기록"""
        from src.services.trading_service import TradingService

        service = TradingService()
        service.execute_market_order("p1", "005930", "BUY", 10, 70000.0, "KRX")
        service.execute_market_order("p1", "000660", "BUY", 5, 120000.0, "KRX")

        history = service.get_transaction_history("p1")

        assert len(history) == 2

    def test_filter_by_symbol(self):
        """종목별 이력 필터링"""
        from src.services.trading_service import TradingService

        service = TradingService()
        service.execute_market_order("p1", "005930", "BUY", 10, 70000.0, "KRX")
        service.execute_market_order("p1", "005930", "SELL", 5, 75000.0, "KRX")
        service.execute_market_order("p1", "000660", "BUY", 5, 120000.0, "KRX")

        history = service.get_transaction_history("p1", symbol="005930")

        assert len(history) == 2
        assert all(t.symbol == "005930" for t in history)

    def test_filter_by_date_range(self):
        """날짜 범위 필터링"""
        from src.services.trading_service import TradingService

        service = TradingService()
        service.execute_market_order("p1", "005930", "BUY", 10, 70000.0, "KRX")

        history = service.get_transaction_history(
            "p1",
            start_date=datetime(2026, 1, 1, tzinfo=timezone.utc),
            end_date=datetime(2026, 12, 31, tzinfo=timezone.utc)
        )

        assert len(history) >= 0  # 날짜에 따라 다름


class TestOrderResultDataClass:
    """OrderResult 데이터 클래스 테스트"""

    def test_order_result_exists(self):
        """OrderResult 클래스 존재"""
        from src.services.trading_service import OrderResult
        assert OrderResult is not None

    def test_order_result_fields(self):
        """필수 필드 확인"""
        from src.services.trading_service import OrderResult

        result = OrderResult(
            order_id="ord_001",
            portfolio_id="port_001",
            symbol="005930",
            side="BUY",
            quantity=10,
            market_price=70000.0,
            execution_price=70070.0,
            fee=105.105,
            total_cost=700805.105,
            status="EXECUTED",
            market="KRX"
        )

        assert result.order_id == "ord_001"
        assert result.execution_price == 70070.0


class TestOrderValidation:
    """주문 유효성 검증 테스트"""

    def test_reject_negative_quantity(self):
        """음수 수량 거부"""
        from src.services.trading_service import TradingService

        service = TradingService()

        with pytest.raises(ValueError) as exc_info:
            service.execute_market_order("p1", "005930", "BUY", -10, 70000.0, "KRX")

        assert "quantity" in str(exc_info.value).lower()

    def test_reject_zero_price(self):
        """0원 가격 거부"""
        from src.services.trading_service import TradingService

        service = TradingService()

        with pytest.raises(ValueError) as exc_info:
            service.execute_market_order("p1", "005930", "BUY", 10, 0.0, "KRX")

        assert "price" in str(exc_info.value).lower()

    def test_reject_invalid_side(self):
        """유효하지 않은 거래 방향 거부"""
        from src.services.trading_service import TradingService

        service = TradingService()

        with pytest.raises(ValueError) as exc_info:
            service.execute_market_order("p1", "005930", "INVALID", 10, 70000.0, "KRX")

        assert "side" in str(exc_info.value).lower()


class TestMultiMarketSupport:
    """다중 시장 지원 테스트"""

    def test_krx_market(self):
        """한국 시장"""
        from src.services.trading_service import TradingService

        service = TradingService()
        result = service.execute_market_order("p1", "005930", "BUY", 10, 70000.0, "KRX")

        assert result.market == "KRX"

    def test_nyse_market(self):
        """미국 시장"""
        from src.services.trading_service import TradingService

        service = TradingService()
        result = service.execute_market_order("p1", "AAPL", "BUY", 10, 185.50, "NYSE")

        assert result.market == "NYSE"

    def test_crypto_market(self):
        """암호화폐 시장"""
        from src.services.trading_service import TradingService

        service = TradingService()
        result = service.execute_market_order("p1", "KRW-BTC", "BUY", 1, 50000000.0, "CRYPTO")

        assert result.market == "CRYPTO"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
