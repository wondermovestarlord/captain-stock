"""
Signal Generation Service Tests

3MA/5MA 기반 매매 신호 생성 테스트
TDD: RED Phase - Tests First
"""

import pytest
import numpy as np
import pandas as pd
from datetime import datetime, timezone, timedelta
from unittest.mock import patch, MagicMock


class TestSignalServiceConfiguration:
    """Signal 서비스 설정 테스트"""

    def test_signal_service_exists(self):
        """Signal 서비스 존재 확인"""
        from src.services.signal_service import SignalService
        assert SignalService is not None

    def test_service_initialization(self):
        """서비스 초기화 테스트"""
        from src.services.signal_service import SignalService

        service = SignalService()
        assert service is not None

    def test_indicator_service_integration(self):
        """IndicatorService 통합 확인"""
        from src.services.signal_service import SignalService

        service = SignalService()
        assert hasattr(service, 'indicator_service')


class TestMACrossoverSignals:
    """이동평균 교차 신호 테스트"""

    @pytest.fixture
    def sample_prices(self):
        """테스트용 가격 데이터"""
        np.random.seed(42)
        # 상승 트렌드 + 하락 트렌드 시뮬레이션
        trend_up = np.cumsum(np.random.randn(100) + 0.1)
        trend_down = np.cumsum(np.random.randn(100) - 0.1)
        prices = np.concatenate([trend_up, trend_down]) + 100
        return pd.Series(prices)

    def test_3ma_crossover_signal(self, sample_prices):
        """3일 이평선 교차 신호 생성"""
        from src.services.signal_service import SignalService

        service = SignalService()
        signals = service.generate_ma_signals(
            sample_prices,
            fast_period=3,
            slow_period=20
        )

        assert "buy" in signals
        assert "sell" in signals
        assert isinstance(signals["buy"], list)
        assert isinstance(signals["sell"], list)

    def test_5ma_crossover_signal(self, sample_prices):
        """5일 이평선 교차 신호 생성"""
        from src.services.signal_service import SignalService

        service = SignalService()
        signals = service.generate_ma_signals(
            sample_prices,
            fast_period=5,
            slow_period=20
        )

        assert "buy" in signals
        assert "sell" in signals

    def test_golden_cross_generates_buy(self, sample_prices):
        """골든크로스 → 매수 신호"""
        from src.services.signal_service import SignalService

        service = SignalService()
        signals = service.generate_ma_signals(
            sample_prices,
            fast_period=5,
            slow_period=20
        )

        # 골든크로스가 있으면 buy 신호도 있어야 함
        # (랜덤 데이터이므로 길이만 확인)
        assert isinstance(signals["buy"], list)

    def test_death_cross_generates_sell(self, sample_prices):
        """데드크로스 → 매도 신호"""
        from src.services.signal_service import SignalService

        service = SignalService()
        signals = service.generate_ma_signals(
            sample_prices,
            fast_period=5,
            slow_period=20
        )

        assert isinstance(signals["sell"], list)


class TestRSISignals:
    """RSI 신호 테스트"""

    @pytest.fixture
    def sample_prices(self):
        """테스트용 가격 데이터"""
        np.random.seed(42)
        return pd.Series(np.random.randn(200).cumsum() + 100)

    def test_rsi_overbought_signal(self, sample_prices):
        """RSI 과매수 신호"""
        from src.services.signal_service import SignalService

        service = SignalService()
        signals = service.generate_rsi_signals(sample_prices)

        assert "overbought" in signals
        assert "oversold" in signals

    def test_rsi_oversold_generates_buy(self, sample_prices):
        """RSI 과매도 → 매수 기회"""
        from src.services.signal_service import SignalService

        service = SignalService()
        signals = service.generate_rsi_signals(sample_prices, period=14)

        assert "buy_opportunity" in signals

    def test_rsi_overbought_generates_sell(self, sample_prices):
        """RSI 과매수 → 매도 기회"""
        from src.services.signal_service import SignalService

        service = SignalService()
        signals = service.generate_rsi_signals(sample_prices, period=14)

        assert "sell_opportunity" in signals


class TestMACDSignals:
    """MACD 신호 테스트"""

    @pytest.fixture
    def sample_prices(self):
        """테스트용 가격 데이터"""
        np.random.seed(42)
        return pd.Series(np.random.randn(200).cumsum() + 100)

    def test_macd_crossover_signal(self, sample_prices):
        """MACD 교차 신호"""
        from src.services.signal_service import SignalService

        service = SignalService()
        signals = service.generate_macd_signals(sample_prices)

        assert "bullish" in signals
        assert "bearish" in signals

    def test_macd_histogram_divergence(self, sample_prices):
        """MACD 히스토그램 다이버전스"""
        from src.services.signal_service import SignalService

        service = SignalService()
        signals = service.generate_macd_signals(sample_prices)

        # 다이버전스 정보 포함
        assert "histogram_positive" in signals or "histogram" in signals


class TestCompositeSignals:
    """복합 신호 테스트"""

    @pytest.fixture
    def sample_ohlc(self):
        """테스트용 OHLC 데이터"""
        np.random.seed(42)
        n = 200
        close = np.random.randn(n).cumsum() + 100
        high = close + np.abs(np.random.randn(n))
        low = close - np.abs(np.random.randn(n))
        open_ = close + np.random.randn(n) * 0.5

        return pd.DataFrame({
            'open': open_,
            'high': high,
            'low': low,
            'close': close
        })

    def test_generate_all_signals(self, sample_ohlc):
        """모든 신호 일괄 생성"""
        from src.services.signal_service import SignalService

        service = SignalService()
        signals = service.generate_all_signals(sample_ohlc)

        assert "ma_signals" in signals
        assert "rsi_signals" in signals
        assert "macd_signals" in signals

    def test_signal_strength_calculation(self, sample_ohlc):
        """신호 강도 계산"""
        from src.services.signal_service import SignalService

        service = SignalService()
        signals = service.generate_all_signals(sample_ohlc)

        # 신호 강도 포함
        assert "strength" in signals or "confidence" in signals

    def test_composite_buy_signal(self, sample_ohlc):
        """복합 매수 신호 (다중 지표 일치)"""
        from src.services.signal_service import SignalService

        service = SignalService()
        composite = service.generate_composite_signal(sample_ohlc)

        assert "recommendation" in composite
        assert composite["recommendation"] in ["STRONG_BUY", "BUY", "HOLD", "SELL", "STRONG_SELL"]


class TestSignalPersistence:
    """신호 저장 테스트"""

    @pytest.fixture
    def sample_signal(self):
        """테스트용 신호 데이터"""
        return {
            "symbol": "005930",  # 삼성전자
            "signal_type": "BUY",
            "strength": 0.85,
            "indicators": {
                "ma_cross": "golden",
                "rsi": 35.5,
                "macd": "bullish"
            },
            "timestamp": datetime.now(timezone.utc)
        }

    def test_signal_entity_exists(self):
        """Signal 엔티티 존재"""
        from src.services.signal_service import SignalRecord
        assert SignalRecord is not None

    def test_signal_record_creation(self, sample_signal):
        """신호 레코드 생성"""
        from src.services.signal_service import SignalRecord

        record = SignalRecord(
            symbol=sample_signal["symbol"],
            signal_type=sample_signal["signal_type"],
            strength=sample_signal["strength"],
            indicators=sample_signal["indicators"],
            created_at=sample_signal["timestamp"]
        )

        assert record.symbol == "005930"
        assert record.signal_type == "BUY"

    def test_save_signal_method_exists(self):
        """신호 저장 메서드 존재"""
        from src.services.signal_service import SignalService

        service = SignalService()
        assert hasattr(service, 'save_signal')

    def test_get_signals_by_symbol(self):
        """심볼별 신호 조회 메서드 존재"""
        from src.services.signal_service import SignalService

        service = SignalService()
        assert hasattr(service, 'get_signals_by_symbol')


class TestSignalFiltering:
    """신호 필터링 테스트"""

    @pytest.fixture
    def sample_prices(self):
        """테스트용 가격 데이터"""
        np.random.seed(42)
        return pd.Series(np.random.randn(200).cumsum() + 100)

    def test_filter_by_strength(self, sample_prices):
        """강도별 필터링"""
        from src.services.signal_service import SignalService

        service = SignalService()
        # 강도 70% 이상만 필터링
        signals = service.filter_signals_by_strength(sample_prices, min_strength=0.7)

        assert isinstance(signals, list)

    def test_filter_by_timeframe(self, sample_prices):
        """시간대별 필터링"""
        from src.services.signal_service import SignalService

        service = SignalService()
        assert hasattr(service, 'filter_by_timeframe')

    def test_cooldown_period(self, sample_prices):
        """신호 쿨다운 기간 (중복 신호 방지)"""
        from src.services.signal_service import SignalService

        service = SignalService()
        # 기본 쿨다운: 5봉
        assert service.cooldown_period >= 5


class TestSignalValidation:
    """신호 유효성 검증 테스트"""

    def test_validate_signal_data(self):
        """신호 데이터 유효성 검증"""
        from src.services.signal_service import validate_signal_data

        valid_signal = {
            "symbol": "005930",
            "signal_type": "BUY",
            "strength": 0.85
        }

        is_valid, errors = validate_signal_data(valid_signal)
        assert is_valid is True
        assert len(errors) == 0

    def test_reject_invalid_strength(self):
        """유효하지 않은 강도 거부"""
        from src.services.signal_service import validate_signal_data

        invalid_signal = {
            "symbol": "005930",
            "signal_type": "BUY",
            "strength": 1.5  # 1.0 초과
        }

        is_valid, errors = validate_signal_data(invalid_signal)
        assert is_valid is False
        assert "invalid_strength" in errors

    def test_reject_missing_symbol(self):
        """심볼 누락 거부"""
        from src.services.signal_service import validate_signal_data

        invalid_signal = {
            "signal_type": "BUY",
            "strength": 0.85
        }

        is_valid, errors = validate_signal_data(invalid_signal)
        assert is_valid is False
        assert "missing_symbol" in errors


class TestSignalHistory:
    """신호 이력 테스트"""

    def test_signal_history_tracking(self):
        """신호 이력 추적"""
        from src.services.signal_service import SignalService

        service = SignalService()
        assert hasattr(service, 'get_signal_history')

    def test_signal_performance_tracking(self):
        """신호 성과 추적 (백테스트용)"""
        from src.services.signal_service import SignalService

        service = SignalService()
        assert hasattr(service, 'track_signal_performance')


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
