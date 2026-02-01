"""
Technical Indicator Service Tests

TA-Lib 기반 기술적 지표 계산 테스트
"""

import pytest
import numpy as np
import pandas as pd
from datetime import datetime, timedelta


class TestIndicatorServiceConfiguration:
    """Indicator 서비스 설정 테스트"""

    def test_indicator_service_exists(self):
        """Indicator 서비스 존재 확인"""
        from src.services.indicator_service import IndicatorService
        assert IndicatorService is not None

    def test_service_initialization(self):
        """서비스 초기화 테스트"""
        from src.services.indicator_service import IndicatorService
        
        service = IndicatorService()
        assert service is not None


class TestMovingAverages:
    """이동평균 테스트"""

    @pytest.fixture
    def sample_prices(self):
        """테스트용 가격 데이터"""
        np.random.seed(42)
        return pd.Series(np.random.randn(200).cumsum() + 100)

    def test_sma_calculation(self, sample_prices):
        """단순 이동평균 계산"""
        from src.services.indicator_service import IndicatorService
        
        service = IndicatorService()
        ma_20 = service.calculate_sma(sample_prices, period=20)
        
        assert len(ma_20) == len(sample_prices)
        assert np.isnan(ma_20[:19]).all()  # 첫 19개는 NaN
        assert not np.isnan(ma_20[19:]).any()

    def test_sma_periods(self, sample_prices):
        """다양한 이평선 기간 테스트"""
        from src.services.indicator_service import IndicatorService
        
        service = IndicatorService()
        periods = [3, 5, 20, 60, 120]
        
        for period in periods:
            ma = service.calculate_sma(sample_prices, period=period)
            assert len(ma) == len(sample_prices)

    def test_ema_calculation(self, sample_prices):
        """지수 이동평균 계산"""
        from src.services.indicator_service import IndicatorService
        
        service = IndicatorService()
        ema_20 = service.calculate_ema(sample_prices, period=20)
        
        assert len(ema_20) == len(sample_prices)

    def test_ma_crossover_detection(self, sample_prices):
        """이평선 교차 감지"""
        from src.services.indicator_service import IndicatorService
        
        service = IndicatorService()
        crossovers = service.detect_ma_crossover(
            sample_prices, 
            fast_period=5, 
            slow_period=20
        )
        
        assert "golden_cross" in crossovers
        assert "death_cross" in crossovers


class TestRSI:
    """RSI 테스트"""

    @pytest.fixture
    def sample_prices(self):
        """테스트용 가격 데이터"""
        np.random.seed(42)
        return pd.Series(np.random.randn(200).cumsum() + 100)

    def test_rsi_calculation(self, sample_prices):
        """RSI 계산 테스트"""
        from src.services.indicator_service import IndicatorService
        
        service = IndicatorService()
        rsi = service.calculate_rsi(sample_prices, period=14)
        
        assert len(rsi) == len(sample_prices)
        # RSI는 0~100 사이
        valid_rsi = rsi[~np.isnan(rsi)]
        assert (valid_rsi >= 0).all()
        assert (valid_rsi <= 100).all()

    def test_rsi_overbought(self, sample_prices):
        """과매수 감지"""
        from src.services.indicator_service import IndicatorService
        
        service = IndicatorService()
        signals = service.detect_rsi_signals(sample_prices, period=14)
        
        assert "overbought" in signals  # RSI > 70
        assert "oversold" in signals    # RSI < 30


class TestMACD:
    """MACD 테스트"""

    @pytest.fixture
    def sample_prices(self):
        """테스트용 가격 데이터"""
        np.random.seed(42)
        return pd.Series(np.random.randn(200).cumsum() + 100)

    def test_macd_calculation(self, sample_prices):
        """MACD 계산 테스트"""
        from src.services.indicator_service import IndicatorService
        
        service = IndicatorService()
        macd, signal, histogram = service.calculate_macd(
            sample_prices, 
            fast=12, 
            slow=26, 
            signal=9
        )
        
        assert len(macd) == len(sample_prices)
        assert len(signal) == len(sample_prices)
        assert len(histogram) == len(sample_prices)

    def test_macd_crossover(self, sample_prices):
        """MACD 교차 감지"""
        from src.services.indicator_service import IndicatorService
        
        service = IndicatorService()
        crossovers = service.detect_macd_crossover(sample_prices)
        
        assert "bullish" in crossovers
        assert "bearish" in crossovers


class TestBollingerBands:
    """볼린저 밴드 테스트"""

    @pytest.fixture
    def sample_prices(self):
        """테스트용 가격 데이터"""
        np.random.seed(42)
        return pd.Series(np.random.randn(200).cumsum() + 100)

    def test_bollinger_bands_calculation(self, sample_prices):
        """볼린저 밴드 계산"""
        from src.services.indicator_service import IndicatorService
        
        service = IndicatorService()
        upper, middle, lower = service.calculate_bollinger_bands(
            sample_prices, 
            period=20, 
            std_dev=2.0
        )
        
        assert len(upper) == len(sample_prices)
        assert len(middle) == len(sample_prices)
        assert len(lower) == len(sample_prices)
        
        # upper > middle > lower
        valid_idx = ~np.isnan(upper)
        assert (upper[valid_idx] >= middle[valid_idx]).all()
        assert (middle[valid_idx] >= lower[valid_idx]).all()

    def test_bollinger_band_signals(self, sample_prices):
        """볼린저 밴드 신호 감지"""
        from src.services.indicator_service import IndicatorService
        
        service = IndicatorService()
        signals = service.detect_bollinger_signals(sample_prices)
        
        assert "squeeze" in signals  # 밴드 수축
        assert "breakout" in signals  # 밴드 이탈


class TestATR:
    """ATR 테스트"""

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

    def test_atr_calculation(self, sample_ohlc):
        """ATR 계산"""
        from src.services.indicator_service import IndicatorService
        
        service = IndicatorService()
        atr = service.calculate_atr(
            sample_ohlc['high'],
            sample_ohlc['low'],
            sample_ohlc['close'],
            period=14
        )
        
        assert len(atr) == len(sample_ohlc)
        # ATR은 항상 양수
        valid_atr = atr[~np.isnan(atr)]
        assert (valid_atr >= 0).all()


class TestCaching:
    """캐싱 테스트"""

    def test_redis_cache_exists(self):
        """Redis 캐시 메서드 존재"""
        from src.services.indicator_service import IndicatorService
        
        service = IndicatorService()
        assert hasattr(service, 'cache_result')
        assert hasattr(service, 'get_cached_result')

    def test_cache_ttl(self):
        """캐시 TTL 설정 확인 (15분)"""
        from src.services.indicator_service import IndicatorService
        
        service = IndicatorService()
        assert service.cache_ttl == 900  # 15분 = 900초


class TestBatchCalculation:
    """배치 계산 테스트"""

    @pytest.fixture
    def sample_prices(self):
        """테스트용 가격 데이터"""
        np.random.seed(42)
        return pd.Series(np.random.randn(200).cumsum() + 100)

    def test_calculate_all_indicators(self, sample_prices):
        """모든 지표 일괄 계산"""
        from src.services.indicator_service import IndicatorService
        
        service = IndicatorService()
        indicators = service.calculate_all(sample_prices)
        
        assert "sma_20" in indicators
        assert "ema_20" in indicators
        assert "rsi_14" in indicators
        assert "macd" in indicators
        assert "bollinger" in indicators


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
