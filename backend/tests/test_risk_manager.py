"""
Risk Management Service Tests

자동 손절/익절 관리 시스템 테스트
TDD: RED Phase - Tests First
"""

import pytest
from datetime import datetime, timezone, timedelta
from unittest.mock import patch, MagicMock, AsyncMock


class TestRiskServiceConfiguration:
    """Risk 서비스 설정 테스트"""

    def test_risk_service_exists(self):
        """Risk 서비스 존재 확인"""
        from src.services.risk_manager import RiskManager
        assert RiskManager is not None

    def test_service_initialization(self):
        """서비스 초기화 테스트"""
        from src.services.risk_manager import RiskManager

        manager = RiskManager()
        assert manager is not None

    def test_default_tp_sl_configuration(self):
        """기본 TP/SL 설정 (TP: 13%, SL: 5%)"""
        from src.services.risk_manager import RiskManager

        manager = RiskManager()
        assert manager.default_tp_percent == 13.0
        assert manager.default_sl_percent == 5.0


class TestTPSLCalculation:
    """TP/SL 자동 계산 테스트"""

    def test_calculate_tp_price_long(self):
        """롱 포지션 TP 가격 계산"""
        from src.services.risk_manager import RiskManager

        manager = RiskManager()
        entry_price = 100000.0  # 10만원

        tp_price = manager.calculate_take_profit(entry_price, "LONG", 13.0)

        # 100000 * 1.13 = 113000
        assert abs(tp_price - 113000.0) < 0.01

    def test_calculate_sl_price_long(self):
        """롱 포지션 SL 가격 계산"""
        from src.services.risk_manager import RiskManager

        manager = RiskManager()
        entry_price = 100000.0

        sl_price = manager.calculate_stop_loss(entry_price, "LONG", 5.0)

        # 100000 * 0.95 = 95000
        assert sl_price == 95000.0

    def test_calculate_tp_price_short(self):
        """숏 포지션 TP 가격 계산 (가격 하락)"""
        from src.services.risk_manager import RiskManager

        manager = RiskManager()
        entry_price = 100000.0

        tp_price = manager.calculate_take_profit(entry_price, "SHORT", 13.0)

        # 100000 * 0.87 = 87000 (숏은 가격 하락 = 이익)
        assert tp_price == 87000.0

    def test_calculate_sl_price_short(self):
        """숏 포지션 SL 가격 계산 (가격 상승)"""
        from src.services.risk_manager import RiskManager

        manager = RiskManager()
        entry_price = 100000.0

        sl_price = manager.calculate_stop_loss(entry_price, "SHORT", 5.0)

        # 100000 * 1.05 = 105000 (숏은 가격 상승 = 손실)
        assert sl_price == 105000.0

    def test_auto_calculate_on_position_entry(self):
        """포지션 진입 시 자동 TP/SL 계산"""
        from src.services.risk_manager import RiskManager

        manager = RiskManager()

        tp_sl = manager.calculate_auto_tpsl(
            entry_price=70000.0,
            side="LONG"
        )

        assert "take_profit" in tp_sl
        assert "stop_loss" in tp_sl
        assert tp_sl["take_profit"] == 70000.0 * 1.13
        assert tp_sl["stop_loss"] == 70000.0 * 0.95


class TestPriceMonitoring:
    """실시간 가격 모니터링 테스트"""

    def test_monitoring_interval_1_second(self):
        """1초 간격 모니터링 확인"""
        from src.services.risk_manager import RiskManager

        manager = RiskManager()
        assert manager.monitoring_interval == 1.0

    def test_register_position_for_monitoring(self):
        """포지션 모니터링 등록"""
        from src.services.risk_manager import RiskManager, MonitoredPosition

        manager = RiskManager()

        position = manager.register_position(
            position_id="pos_001",
            symbol="005930",
            entry_price=70000.0,
            side="LONG",
            take_profit=79100.0,
            stop_loss=66500.0
        )

        assert isinstance(position, MonitoredPosition)
        assert position.position_id == "pos_001"

    def test_check_tp_trigger(self):
        """TP 트리거 확인"""
        from src.services.risk_manager import RiskManager

        manager = RiskManager()
        manager.register_position(
            position_id="pos_001",
            symbol="005930",
            entry_price=70000.0,
            side="LONG",
            take_profit=79100.0,
            stop_loss=66500.0
        )

        # 가격이 TP 도달
        triggered = manager.check_triggers("pos_001", current_price=80000.0)

        assert triggered is not None
        assert triggered["type"] == "TAKE_PROFIT"

    def test_check_sl_trigger(self):
        """SL 트리거 확인"""
        from src.services.risk_manager import RiskManager

        manager = RiskManager()
        manager.register_position(
            position_id="pos_001",
            symbol="005930",
            entry_price=70000.0,
            side="LONG",
            take_profit=79100.0,
            stop_loss=66500.0
        )

        # 가격이 SL 도달
        triggered = manager.check_triggers("pos_001", current_price=65000.0)

        assert triggered is not None
        assert triggered["type"] == "STOP_LOSS"


class TestAutoOrderExecution:
    """자동 주문 실행 테스트"""

    def test_execution_latency_requirement(self):
        """< 3초 실행 시간 요구사항"""
        from src.services.risk_manager import RiskManager

        manager = RiskManager()
        assert manager.max_execution_latency <= 3.0

    def test_execute_tp_order(self):
        """TP 주문 실행"""
        from src.services.risk_manager import RiskManager

        manager = RiskManager()
        manager.register_position(
            position_id="pos_001",
            symbol="005930",
            entry_price=70000.0,
            side="LONG",
            take_profit=79100.0,
            stop_loss=66500.0
        )

        result = manager.execute_exit_order(
            position_id="pos_001",
            trigger_type="TAKE_PROFIT",
            execution_price=79100.0
        )

        assert result["status"] == "EXECUTED"
        assert result["trigger_type"] == "TAKE_PROFIT"

    def test_execute_sl_order(self):
        """SL 주문 실행"""
        from src.services.risk_manager import RiskManager

        manager = RiskManager()
        manager.register_position(
            position_id="pos_001",
            symbol="005930",
            entry_price=70000.0,
            side="LONG",
            take_profit=79100.0,
            stop_loss=66500.0
        )

        result = manager.execute_exit_order(
            position_id="pos_001",
            trigger_type="STOP_LOSS",
            execution_price=66500.0
        )

        assert result["status"] == "EXECUTED"
        assert result["trigger_type"] == "STOP_LOSS"


class TestDailyLossLimit:
    """일일 손실 한도 테스트 (3%)"""

    def test_daily_loss_limit_configured(self):
        """일일 손실 한도 3% 설정"""
        from src.services.risk_manager import RiskManager

        manager = RiskManager()
        assert manager.daily_loss_limit_percent == 3.0

    def test_calculate_daily_loss(self):
        """일일 손실 계산"""
        from src.services.risk_manager import RiskManager

        manager = RiskManager()

        # 오늘 손익: -50,000원, 포트폴리오 가치: 10,000,000원
        daily_loss = manager.calculate_daily_loss_percent(
            realized_pnl=-50000.0,
            portfolio_value=10000000.0
        )

        assert daily_loss == 0.5  # 0.5%

    def test_reject_new_position_on_daily_limit(self):
        """일일 한도 초과 시 신규 포지션 거부"""
        from src.services.risk_manager import RiskManager

        manager = RiskManager()
        manager.update_daily_pnl(-350000.0, 10000000.0)  # -3.5% 손실

        with pytest.raises(Exception) as exc_info:
            manager.validate_new_position(
                portfolio_value=10000000.0,
                position_cost=100000.0
            )

        assert "daily loss limit" in str(exc_info.value).lower()


class TestMonthlyLossLimit:
    """월간 손실 한도 테스트 (8%)"""

    def test_monthly_loss_limit_configured(self):
        """월간 손실 한도 8% 설정"""
        from src.services.risk_manager import RiskManager

        manager = RiskManager()
        assert manager.monthly_loss_limit_percent == 8.0

    def test_calculate_monthly_loss(self):
        """월간 손실 계산"""
        from src.services.risk_manager import RiskManager

        manager = RiskManager()

        monthly_loss = manager.calculate_monthly_loss_percent(
            realized_pnl=-500000.0,
            portfolio_value=10000000.0
        )

        assert monthly_loss == 5.0  # 5%

    def test_reject_new_position_on_monthly_limit(self):
        """월간 한도 초과 시 신규 포지션 거부"""
        from src.services.risk_manager import RiskManager

        manager = RiskManager()
        manager.update_monthly_pnl(-900000.0, 10000000.0)  # -9% 손실

        with pytest.raises(Exception) as exc_info:
            manager.validate_new_position(
                portfolio_value=10000000.0,
                position_cost=100000.0
            )

        assert "monthly loss limit" in str(exc_info.value).lower()


class TestMonitoredPositionDataClass:
    """MonitoredPosition 데이터 클래스 테스트"""

    def test_monitored_position_exists(self):
        """MonitoredPosition 클래스 존재"""
        from src.services.risk_manager import MonitoredPosition
        assert MonitoredPosition is not None

    def test_monitored_position_fields(self):
        """필수 필드 확인"""
        from src.services.risk_manager import MonitoredPosition

        position = MonitoredPosition(
            position_id="pos_001",
            symbol="005930",
            entry_price=70000.0,
            side="LONG",
            take_profit=79100.0,
            stop_loss=66500.0
        )

        assert position.position_id == "pos_001"
        assert position.take_profit == 79100.0
        assert position.stop_loss == 66500.0


class TestRiskValidation:
    """리스크 검증 테스트"""

    def test_validate_tp_sl_ratio(self):
        """TP/SL 비율 검증 (최소 2:1 권장)"""
        from src.services.risk_manager import RiskManager

        manager = RiskManager()

        # 13% TP / 5% SL = 2.6:1 (양호)
        is_valid = manager.validate_tpsl_ratio(
            tp_percent=13.0,
            sl_percent=5.0
        )

        assert is_valid is True

    def test_reject_bad_risk_reward_ratio(self):
        """불량한 리스크/리워드 비율 경고"""
        from src.services.risk_manager import RiskManager

        manager = RiskManager()

        # 5% TP / 10% SL = 0.5:1 (불량)
        is_valid = manager.validate_tpsl_ratio(
            tp_percent=5.0,
            sl_percent=10.0
        )

        assert is_valid is False


class TestRiskReporting:
    """리스크 보고 테스트"""

    def test_get_risk_summary(self):
        """리스크 요약 조회"""
        from src.services.risk_manager import RiskManager

        manager = RiskManager()

        summary = manager.get_risk_summary(portfolio_value=10000000.0)

        assert "daily_loss_percent" in summary
        assert "monthly_loss_percent" in summary
        assert "daily_limit_remaining" in summary
        assert "monthly_limit_remaining" in summary

    def test_get_active_positions(self):
        """활성 모니터링 포지션 조회"""
        from src.services.risk_manager import RiskManager

        manager = RiskManager()
        manager.register_position(
            position_id="pos_001",
            symbol="005930",
            entry_price=70000.0,
            side="LONG",
            take_profit=79100.0,
            stop_loss=66500.0
        )

        active = manager.get_monitored_positions()

        assert len(active) == 1
        assert active[0].position_id == "pos_001"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
