"""
Portfolio Management Service Tests

포트폴리오 관리 서비스 테스트
TDD: RED Phase - Tests First
"""

import pytest
import numpy as np
from datetime import datetime, timezone
from decimal import Decimal
from unittest.mock import patch, MagicMock, AsyncMock


class TestPortfolioServiceConfiguration:
    """Portfolio 서비스 설정 테스트"""

    def test_portfolio_service_exists(self):
        """Portfolio 서비스 존재 확인"""
        from src.services.portfolio_manager import PortfolioManager
        assert PortfolioManager is not None

    def test_service_initialization(self):
        """서비스 초기화 테스트"""
        from src.services.portfolio_manager import PortfolioManager

        manager = PortfolioManager()
        assert manager is not None

    def test_position_limit_configured(self):
        """20 포지션 제한 설정 확인"""
        from src.services.portfolio_manager import PortfolioManager

        manager = PortfolioManager()
        assert manager.max_positions == 20


class TestPortfolioCreation:
    """포트폴리오 생성 테스트"""

    def test_create_portfolio(self):
        """포트폴리오 생성"""
        from src.services.portfolio_manager import PortfolioManager, Portfolio

        manager = PortfolioManager()
        portfolio = manager.create_portfolio(
            user_id="user_001",
            name="My Portfolio",
            currency="KRW"
        )

        assert portfolio is not None
        assert portfolio.user_id == "user_001"
        assert portfolio.name == "My Portfolio"
        assert portfolio.currency == "KRW"

    def test_portfolio_has_unique_id(self):
        """포트폴리오 고유 ID 생성"""
        from src.services.portfolio_manager import PortfolioManager

        manager = PortfolioManager()
        p1 = manager.create_portfolio("user_001", "Portfolio 1", "KRW")
        p2 = manager.create_portfolio("user_001", "Portfolio 2", "KRW")

        assert p1.id != p2.id

    def test_portfolio_initial_balance(self):
        """포트폴리오 초기 잔고"""
        from src.services.portfolio_manager import PortfolioManager

        manager = PortfolioManager()
        portfolio = manager.create_portfolio(
            user_id="user_001",
            name="Test",
            currency="KRW",
            initial_balance=10000000.0  # 1000만원
        )

        assert portfolio.cash_balance == 10000000.0


class TestPositionManagement:
    """포지션 관리 테스트"""

    @pytest.fixture
    def manager_with_portfolio(self):
        """포트폴리오가 있는 매니저"""
        from src.services.portfolio_manager import PortfolioManager

        manager = PortfolioManager()
        portfolio = manager.create_portfolio("user_001", "Test", "KRW", 10000000.0)
        return manager, portfolio

    def test_open_position(self, manager_with_portfolio):
        """포지션 오픈"""
        from src.services.portfolio_manager import PositionStatus

        manager, portfolio = manager_with_portfolio

        position = manager.open_position(
            portfolio_id=portfolio.id,
            symbol="005930",  # 삼성전자
            quantity=10,
            entry_price=70000.0,
            side="LONG"
        )

        assert position is not None
        assert position.symbol == "005930"
        assert position.quantity == 10
        assert position.entry_price == 70000.0
        assert position.status == PositionStatus.OPEN

    def test_position_tracking(self, manager_with_portfolio):
        """포지션 추적"""
        manager, portfolio = manager_with_portfolio

        manager.open_position(portfolio.id, "005930", 10, 70000.0, "LONG")
        manager.open_position(portfolio.id, "000660", 5, 120000.0, "LONG")

        positions = manager.get_open_positions(portfolio.id)

        assert len(positions) == 2

    def test_close_position(self, manager_with_portfolio):
        """포지션 클로즈"""
        from src.services.portfolio_manager import PositionStatus

        manager, portfolio = manager_with_portfolio

        position = manager.open_position(portfolio.id, "005930", 10, 70000.0, "LONG")

        closed = manager.close_position(
            position_id=position.id,
            exit_price=75000.0
        )

        assert closed.status == PositionStatus.CLOSED
        assert closed.exit_price == 75000.0

    def test_position_profit_calculation(self, manager_with_portfolio):
        """포지션 손익 계산"""
        manager, portfolio = manager_with_portfolio

        position = manager.open_position(portfolio.id, "005930", 10, 70000.0, "LONG")
        closed = manager.close_position(position.id, 75000.0)

        # 10주 x (75000 - 70000) = 50000원 이익
        assert closed.realized_pnl == 50000.0


class TestPositionLimit:
    """포지션 제한 테스트 (핵심 AC)"""

    @pytest.fixture
    def manager_with_portfolio(self):
        """포트폴리오가 있는 매니저"""
        from src.services.portfolio_manager import PortfolioManager

        manager = PortfolioManager()
        portfolio = manager.create_portfolio(
            "user_001", "Test", "KRW", 100000000.0  # 1억
        )
        return manager, portfolio

    def test_20_position_limit(self, manager_with_portfolio):
        """20 포지션 제한 확인"""
        manager, portfolio = manager_with_portfolio

        # 20개 포지션 생성 성공
        for i in range(20):
            symbol = f"00{i:04d}"
            position = manager.open_position(
                portfolio.id, symbol, 1, 10000.0, "LONG"
            )
            assert position is not None

        # 21번째 포지션 거부
        with pytest.raises(Exception) as exc_info:
            manager.open_position(portfolio.id, "EXTRA", 1, 10000.0, "LONG")

        assert "position limit" in str(exc_info.value).lower()

    def test_closed_positions_not_counted(self, manager_with_portfolio):
        """클로즈된 포지션은 제한에 포함 안됨"""
        manager, portfolio = manager_with_portfolio

        # 20개 포지션 생성
        positions = []
        for i in range(20):
            symbol = f"00{i:04d}"
            pos = manager.open_position(portfolio.id, symbol, 1, 10000.0, "LONG")
            positions.append(pos)

        # 1개 클로즈
        manager.close_position(positions[0].id, 10500.0)

        # 새 포지션 열 수 있음
        new_pos = manager.open_position(portfolio.id, "NEW01", 1, 10000.0, "LONG")
        assert new_pos is not None


class TestPortfolioValue:
    """포트폴리오 가치 계산 테스트"""

    @pytest.fixture
    def manager_with_positions(self):
        """포지션이 있는 매니저"""
        from src.services.portfolio_manager import PortfolioManager

        manager = PortfolioManager()
        portfolio = manager.create_portfolio("user_001", "Test", "KRW", 10000000.0)
        manager.open_position(portfolio.id, "005930", 10, 70000.0, "LONG")
        manager.open_position(portfolio.id, "000660", 5, 120000.0, "LONG")
        return manager, portfolio

    def test_calculate_portfolio_value(self, manager_with_positions):
        """포트폴리오 총 가치 계산"""
        manager, portfolio = manager_with_positions

        # 현재가 설정
        current_prices = {
            "005930": 75000.0,
            "000660": 125000.0
        }

        value = manager.calculate_portfolio_value(portfolio.id, current_prices)

        # 포지션 가치: 10 * 75000 + 5 * 125000 = 750000 + 625000 = 1,375,000
        # 초기 잔고: 10,000,000 - (10 * 70000) - (5 * 120000) = 10,000,000 - 700,000 - 600,000 = 8,700,000
        # 총 가치: 8,700,000 + 1,375,000 = 10,075,000
        expected_cash = 10000000.0 - (10 * 70000.0) - (5 * 120000.0)
        expected_positions = (10 * 75000.0) + (5 * 125000.0)

        assert value["cash"] == expected_cash
        assert value["positions_value"] == expected_positions
        assert value["total_value"] == expected_cash + expected_positions

    def test_unrealized_pnl(self, manager_with_positions):
        """미실현 손익 계산"""
        manager, portfolio = manager_with_positions

        current_prices = {
            "005930": 75000.0,  # +5000 per share
            "000660": 115000.0  # -5000 per share
        }

        pnl = manager.calculate_unrealized_pnl(portfolio.id, current_prices)

        # 005930: 10 * (75000 - 70000) = +50000
        # 000660: 5 * (115000 - 120000) = -25000
        # Total: +25000
        assert pnl == 25000.0


class TestMultiCurrency:
    """다중 통화 지원 테스트"""

    def test_usd_portfolio_creation(self):
        """USD 포트폴리오 생성"""
        from src.services.portfolio_manager import PortfolioManager

        manager = PortfolioManager()
        portfolio = manager.create_portfolio(
            "user_001", "US Stocks", "USD", 10000.0
        )

        assert portfolio.currency == "USD"

    def test_currency_conversion(self):
        """통화 변환"""
        from src.services.portfolio_manager import PortfolioManager

        manager = PortfolioManager()
        manager.set_exchange_rate("USD", "KRW", 1350.0)

        converted = manager.convert_currency(100.0, "USD", "KRW")

        assert converted == 135000.0

    def test_portfolio_value_in_different_currency(self):
        """다른 통화로 포트폴리오 가치 조회"""
        from src.services.portfolio_manager import PortfolioManager

        manager = PortfolioManager()
        manager.set_exchange_rate("USD", "KRW", 1350.0)

        portfolio = manager.create_portfolio("user_001", "US", "USD", 10000.0)

        # KRW로 변환된 가치
        value_krw = manager.get_portfolio_value_in_currency(portfolio.id, "KRW")

        assert value_krw == 13500000.0  # 10000 * 1350


class TestPositionValidation:
    """포지션 유효성 검증 테스트"""

    @pytest.fixture
    def manager_with_portfolio(self):
        """포트폴리오가 있는 매니저"""
        from src.services.portfolio_manager import PortfolioManager

        manager = PortfolioManager()
        portfolio = manager.create_portfolio("user_001", "Test", "KRW", 1000000.0)
        return manager, portfolio

    def test_reject_negative_quantity(self, manager_with_portfolio):
        """음수 수량 거부"""
        manager, portfolio = manager_with_portfolio

        with pytest.raises(ValueError) as exc_info:
            manager.open_position(portfolio.id, "005930", -10, 70000.0, "LONG")

        assert "quantity" in str(exc_info.value).lower()

    def test_reject_zero_price(self, manager_with_portfolio):
        """0원 가격 거부"""
        manager, portfolio = manager_with_portfolio

        with pytest.raises(ValueError) as exc_info:
            manager.open_position(portfolio.id, "005930", 10, 0.0, "LONG")

        assert "price" in str(exc_info.value).lower()

    def test_reject_insufficient_balance(self, manager_with_portfolio):
        """잔고 부족 거부"""
        manager, portfolio = manager_with_portfolio

        # 잔고: 1,000,000원, 주문: 100 * 70000 = 7,000,000원
        with pytest.raises(Exception) as exc_info:
            manager.open_position(portfolio.id, "005930", 100, 70000.0, "LONG")

        assert "balance" in str(exc_info.value).lower() or "insufficient" in str(exc_info.value).lower()


class TestPositionDataClass:
    """Position 데이터 클래스 테스트"""

    def test_position_entity_exists(self):
        """Position 엔티티 존재"""
        from src.services.portfolio_manager import Position
        assert Position is not None

    def test_position_fields(self):
        """Position 필수 필드"""
        from src.services.portfolio_manager import Position, PositionStatus

        position = Position(
            id="pos_001",
            portfolio_id="port_001",
            symbol="005930",
            quantity=10,
            entry_price=70000.0,
            side="LONG",
            status=PositionStatus.OPEN
        )

        assert position.id == "pos_001"
        assert position.symbol == "005930"
        assert position.quantity == 10


class TestPortfolioDataClass:
    """Portfolio 데이터 클래스 테스트"""

    def test_portfolio_entity_exists(self):
        """Portfolio 엔티티 존재"""
        from src.services.portfolio_manager import Portfolio
        assert Portfolio is not None

    def test_portfolio_fields(self):
        """Portfolio 필수 필드"""
        from src.services.portfolio_manager import Portfolio

        portfolio = Portfolio(
            id="port_001",
            user_id="user_001",
            name="My Portfolio",
            currency="KRW",
            cash_balance=10000000.0
        )

        assert portfolio.id == "port_001"
        assert portfolio.user_id == "user_001"


class TestPortfolioHistory:
    """포트폴리오 이력 테스트"""

    def test_get_transaction_history(self):
        """거래 이력 조회"""
        from src.services.portfolio_manager import PortfolioManager

        manager = PortfolioManager()
        portfolio = manager.create_portfolio("user_001", "Test", "KRW", 10000000.0)

        pos = manager.open_position(portfolio.id, "005930", 10, 70000.0, "LONG")
        manager.close_position(pos.id, 75000.0)

        history = manager.get_transaction_history(portfolio.id)

        assert len(history) >= 2  # OPEN + CLOSE

    def test_get_closed_positions(self):
        """종료된 포지션 조회"""
        from src.services.portfolio_manager import PortfolioManager

        manager = PortfolioManager()
        portfolio = manager.create_portfolio("user_001", "Test", "KRW", 10000000.0)

        pos1 = manager.open_position(portfolio.id, "005930", 10, 70000.0, "LONG")
        pos2 = manager.open_position(portfolio.id, "000660", 5, 120000.0, "LONG")
        manager.close_position(pos1.id, 75000.0)

        closed = manager.get_closed_positions(portfolio.id)

        assert len(closed) == 1
        assert closed[0].symbol == "005930"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
