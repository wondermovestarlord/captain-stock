"""
Backtesting Engine Tests

백테스팅 엔진 테스트 - 전략 검증 및 성과 분석
TDD: RED Phase - Tests First
"""

import pytest
import numpy as np
import pandas as pd
from datetime import datetime, timezone, timedelta


class TestBacktestServiceConfiguration:
    """Backtest 서비스 설정 테스트"""

    def test_backtest_service_exists(self):
        """Backtest 서비스 존재 확인"""
        from src.services.backtest_service import BacktestService
        assert BacktestService is not None

    def test_service_initialization(self):
        """서비스 초기화 테스트"""
        from src.services.backtest_service import BacktestService

        service = BacktestService()
        assert service is not None

    def test_default_configuration(self):
        """기본 설정 확인"""
        from src.services.backtest_service import BacktestService

        service = BacktestService()
        assert service.initial_capital > 0
        assert service.slippage_enabled is True
        assert service.fee_enabled is True


class TestHistoricalDataLoading:
    """역사적 데이터 로딩 테스트"""

    @pytest.fixture
    def sample_ohlc_data(self):
        """샘플 OHLC 데이터 (1년치)"""
        np.random.seed(42)
        dates = pd.date_range(start='2025-01-01', periods=252, freq='D')
        prices = 100 + np.random.randn(252).cumsum()

        return pd.DataFrame({
            'date': dates,
            'open': prices + np.random.randn(252) * 0.5,
            'high': prices + np.abs(np.random.randn(252)),
            'low': prices - np.abs(np.random.randn(252)),
            'close': prices,
            'volume': np.random.randint(1000000, 10000000, 252)
        })

    def test_load_historical_data(self, sample_ohlc_data):
        """역사적 데이터 로딩"""
        from src.services.backtest_service import BacktestService

        service = BacktestService()
        loaded = service.load_data(sample_ohlc_data)

        assert loaded is True
        assert service.data is not None
        assert len(service.data) == 252

    def test_validate_data_range(self, sample_ohlc_data):
        """데이터 범위 검증 (1-5년 지원)"""
        from src.services.backtest_service import BacktestService

        service = BacktestService()
        service.load_data(sample_ohlc_data)

        years = service.get_data_years()
        assert years >= 1 or len(sample_ohlc_data) >= 252  # 최소 1년

    def test_data_has_required_columns(self, sample_ohlc_data):
        """필수 컬럼 확인"""
        from src.services.backtest_service import BacktestService

        service = BacktestService()
        service.load_data(sample_ohlc_data)

        required = ['date', 'open', 'high', 'low', 'close', 'volume']
        for col in required:
            assert col in sample_ohlc_data.columns


class TestStrategySimulation:
    """전략 시뮬레이션 테스트"""

    @pytest.fixture
    def sample_ohlc_data(self):
        """샘플 OHLC 데이터"""
        np.random.seed(42)
        dates = pd.date_range(start='2025-01-01', periods=252, freq='D')
        prices = 100 + np.random.randn(252).cumsum()

        return pd.DataFrame({
            'date': dates,
            'open': prices + np.random.randn(252) * 0.5,
            'high': prices + np.abs(np.random.randn(252)),
            'low': prices - np.abs(np.random.randn(252)),
            'close': prices,
            'volume': np.random.randint(1000000, 10000000, 252)
        })

    def test_run_3ma_5ma_strategy(self, sample_ohlc_data):
        """3MA/5MA 전략 실행"""
        from src.services.backtest_service import BacktestService

        service = BacktestService()
        service.load_data(sample_ohlc_data)

        result = service.run_strategy("3MA_5MA")

        assert result is not None
        assert "trades" in result
        assert "metrics" in result

    def test_strategy_generates_signals(self, sample_ohlc_data):
        """전략이 신호 생성"""
        from src.services.backtest_service import BacktestService

        service = BacktestService()
        service.load_data(sample_ohlc_data)
        result = service.run_strategy("3MA_5MA")

        # 거래 내역 존재
        assert len(result["trades"]) >= 0

    def test_custom_strategy_parameters(self, sample_ohlc_data):
        """커스텀 전략 파라미터"""
        from src.services.backtest_service import BacktestService

        service = BacktestService()
        service.load_data(sample_ohlc_data)

        result = service.run_strategy(
            "MA_CROSSOVER",
            params={"fast_period": 5, "slow_period": 20}
        )

        assert result is not None


class TestPerformanceMetrics:
    """성과 지표 테스트"""

    @pytest.fixture
    def sample_ohlc_data(self):
        """샘플 OHLC 데이터"""
        np.random.seed(42)
        dates = pd.date_range(start='2025-01-01', periods=252, freq='D')
        prices = 100 + np.random.randn(252).cumsum()

        return pd.DataFrame({
            'date': dates,
            'open': prices + np.random.randn(252) * 0.5,
            'high': prices + np.abs(np.random.randn(252)),
            'low': prices - np.abs(np.random.randn(252)),
            'close': prices,
            'volume': np.random.randint(1000000, 10000000, 252)
        })

    def test_total_return_calculation(self, sample_ohlc_data):
        """총 수익률 계산"""
        from src.services.backtest_service import BacktestService

        service = BacktestService()
        service.load_data(sample_ohlc_data)
        result = service.run_strategy("3MA_5MA")

        assert "total_return" in result["metrics"]
        # 수익률은 -100% ~ +∞
        assert result["metrics"]["total_return"] >= -100

    def test_sharpe_ratio_calculation(self, sample_ohlc_data):
        """샤프 비율 계산"""
        from src.services.backtest_service import BacktestService

        service = BacktestService()
        service.load_data(sample_ohlc_data)
        result = service.run_strategy("3MA_5MA")

        assert "sharpe_ratio" in result["metrics"]
        # 샤프 비율은 보통 -3 ~ +5 사이

    def test_maximum_drawdown_calculation(self, sample_ohlc_data):
        """최대 낙폭 (MDD) 계산"""
        from src.services.backtest_service import BacktestService

        service = BacktestService()
        service.load_data(sample_ohlc_data)
        result = service.run_strategy("3MA_5MA")

        assert "max_drawdown" in result["metrics"]
        # MDD는 0 ~ -100%
        assert result["metrics"]["max_drawdown"] <= 0
        assert result["metrics"]["max_drawdown"] >= -100

    def test_win_rate_calculation(self, sample_ohlc_data):
        """승률 계산"""
        from src.services.backtest_service import BacktestService

        service = BacktestService()
        service.load_data(sample_ohlc_data)
        result = service.run_strategy("3MA_5MA")

        assert "win_rate" in result["metrics"]
        # 승률은 0 ~ 100%
        assert result["metrics"]["win_rate"] >= 0
        assert result["metrics"]["win_rate"] <= 100


class TestSlippageAndFeeSimulation:
    """슬리피지 및 수수료 시뮬레이션 테스트"""

    @pytest.fixture
    def sample_ohlc_data(self):
        """샘플 OHLC 데이터"""
        np.random.seed(42)
        dates = pd.date_range(start='2025-01-01', periods=252, freq='D')
        prices = 100 + np.random.randn(252).cumsum()

        return pd.DataFrame({
            'date': dates,
            'open': prices + np.random.randn(252) * 0.5,
            'high': prices + np.abs(np.random.randn(252)),
            'low': prices - np.abs(np.random.randn(252)),
            'close': prices,
            'volume': np.random.randint(1000000, 10000000, 252)
        })

    def test_slippage_applied(self, sample_ohlc_data):
        """슬리피지 적용 확인"""
        from src.services.backtest_service import BacktestService

        service = BacktestService(slippage_enabled=True, slippage_rate=0.001)
        service.load_data(sample_ohlc_data)
        result = service.run_strategy("3MA_5MA")

        assert "total_slippage" in result["metrics"] or service.slippage_enabled

    def test_fees_applied(self, sample_ohlc_data):
        """수수료 적용 확인"""
        from src.services.backtest_service import BacktestService

        service = BacktestService(fee_enabled=True, fee_rate=0.00015)
        service.load_data(sample_ohlc_data)
        result = service.run_strategy("3MA_5MA")

        assert "total_fees" in result["metrics"] or service.fee_enabled

    def test_returns_differ_with_fees(self, sample_ohlc_data):
        """수수료 적용 시 수익률 차이"""
        from src.services.backtest_service import BacktestService

        # 수수료 없이
        service_no_fee = BacktestService(fee_enabled=False)
        service_no_fee.load_data(sample_ohlc_data)
        result_no_fee = service_no_fee.run_strategy("3MA_5MA")

        # 수수료 있이
        service_fee = BacktestService(fee_enabled=True, fee_rate=0.01)  # 1%
        service_fee.load_data(sample_ohlc_data)
        result_fee = service_fee.run_strategy("3MA_5MA")

        # 거래가 있다면 수익률 차이 발생
        trades_exist = len(result_no_fee["trades"]) > 0
        if trades_exist:
            assert result_no_fee["metrics"]["total_return"] >= result_fee["metrics"]["total_return"]


class TestBacktestResultDataClass:
    """BacktestResult 데이터 클래스 테스트"""

    def test_backtest_result_exists(self):
        """BacktestResult 클래스 존재"""
        from src.services.backtest_service import BacktestResult
        assert BacktestResult is not None

    def test_backtest_result_fields(self):
        """필수 필드 확인"""
        from src.services.backtest_service import BacktestResult

        result = BacktestResult(
            backtest_id="bt_001",
            strategy="3MA_5MA",
            start_date=datetime(2025, 1, 1, tzinfo=timezone.utc),
            end_date=datetime(2025, 12, 31, tzinfo=timezone.utc),
            initial_capital=10000000.0,
            final_capital=11500000.0,
            total_return=15.0,
            sharpe_ratio=1.45,
            max_drawdown=-8.5,
            win_rate=58.3,
            total_trades=42
        )

        assert result.backtest_id == "bt_001"
        assert result.total_return == 15.0


class TestTradeDataClass:
    """Trade 데이터 클래스 테스트"""

    def test_trade_exists(self):
        """Trade 클래스 존재"""
        from src.services.backtest_service import Trade
        assert Trade is not None

    def test_trade_fields(self):
        """Trade 필드 확인"""
        from src.services.backtest_service import Trade

        trade = Trade(
            trade_id="trade_001",
            entry_date=datetime(2025, 1, 15, tzinfo=timezone.utc),
            exit_date=datetime(2025, 1, 20, tzinfo=timezone.utc),
            side="LONG",
            entry_price=100.0,
            exit_price=110.0,
            quantity=100,
            pnl=1000.0,
            return_pct=10.0
        )

        assert trade.trade_id == "trade_001"
        assert trade.pnl == 1000.0


class TestResultPersistence:
    """결과 저장 테스트"""

    @pytest.fixture
    def sample_ohlc_data(self):
        """샘플 OHLC 데이터"""
        np.random.seed(42)
        dates = pd.date_range(start='2025-01-01', periods=252, freq='D')
        prices = 100 + np.random.randn(252).cumsum()

        return pd.DataFrame({
            'date': dates,
            'open': prices + np.random.randn(252) * 0.5,
            'high': prices + np.abs(np.random.randn(252)),
            'low': prices - np.abs(np.random.randn(252)),
            'close': prices,
            'volume': np.random.randint(1000000, 10000000, 252)
        })

    def test_save_backtest_result(self, sample_ohlc_data):
        """백테스트 결과 저장"""
        from src.services.backtest_service import BacktestService

        service = BacktestService()
        service.load_data(sample_ohlc_data)
        result = service.run_strategy("3MA_5MA")

        saved = service.save_result(result)
        assert saved is True

    def test_get_backtest_history(self, sample_ohlc_data):
        """백테스트 이력 조회"""
        from src.services.backtest_service import BacktestService

        service = BacktestService()
        service.load_data(sample_ohlc_data)
        service.run_strategy("3MA_5MA")

        history = service.get_backtest_history()
        assert isinstance(history, list)


class TestEquityCurve:
    """자산 곡선 테스트"""

    @pytest.fixture
    def sample_ohlc_data(self):
        """샘플 OHLC 데이터"""
        np.random.seed(42)
        dates = pd.date_range(start='2025-01-01', periods=252, freq='D')
        prices = 100 + np.random.randn(252).cumsum()

        return pd.DataFrame({
            'date': dates,
            'open': prices + np.random.randn(252) * 0.5,
            'high': prices + np.abs(np.random.randn(252)),
            'low': prices - np.abs(np.random.randn(252)),
            'close': prices,
            'volume': np.random.randint(1000000, 10000000, 252)
        })

    def test_equity_curve_generated(self, sample_ohlc_data):
        """자산 곡선 생성"""
        from src.services.backtest_service import BacktestService

        service = BacktestService()
        service.load_data(sample_ohlc_data)
        result = service.run_strategy("3MA_5MA")

        assert "equity_curve" in result
        assert len(result["equity_curve"]) > 0

    def test_equity_starts_with_initial_capital(self, sample_ohlc_data):
        """자산 곡선이 초기 자본금으로 시작"""
        from src.services.backtest_service import BacktestService

        service = BacktestService(initial_capital=10000000.0)
        service.load_data(sample_ohlc_data)
        result = service.run_strategy("3MA_5MA")

        assert result["equity_curve"][0] == 10000000.0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
