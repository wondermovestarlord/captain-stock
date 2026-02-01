"""
Technical Indicator Service

TA-Lib 기반 기술적 지표 계산 서비스
이동평균, RSI, MACD, 볼린저밴드, ATR 지원
"""

from typing import Dict, Any, List, Tuple, Optional
import numpy as np
import pandas as pd
import logging
from dataclasses import dataclass, field

from src.core.config import settings

logger = logging.getLogger(__name__)

# Redis 클라이언트 (lazy import)
_redis_client = None


def get_redis_client():
    """Redis 클라이언트 반환 (lazy initialization)"""
    global _redis_client
    if _redis_client is None:
        try:
            import redis
            _redis_client = redis.from_url(settings.REDIS_URL)
        except Exception as e:
            logger.warning(f"Redis not available: {e}")
            return None
    return _redis_client


@dataclass
class IndicatorService:
    """기술적 지표 계산 서비스"""

    cache_ttl: int = 900  # 15분

    def calculate_sma(self, prices: pd.Series, period: int = 20) -> pd.Series:
        """
        단순 이동평균(SMA) 계산

        Args:
            prices: 가격 시리즈
            period: 이동평균 기간

        Returns:
            pd.Series: SMA 값
        """
        return prices.rolling(window=period).mean()

    def calculate_ema(self, prices: pd.Series, period: int = 20) -> pd.Series:
        """
        지수 이동평균(EMA) 계산

        Args:
            prices: 가격 시리즈
            period: 이동평균 기간

        Returns:
            pd.Series: EMA 값
        """
        return prices.ewm(span=period, adjust=False).mean()

    def detect_ma_crossover(
        self,
        prices: pd.Series,
        fast_period: int = 5,
        slow_period: int = 20
    ) -> Dict[str, List[int]]:
        """
        이동평균 교차 감지

        Args:
            prices: 가격 시리즈
            fast_period: 단기 이평선 기간
            slow_period: 장기 이평선 기간

        Returns:
            Dict: 골든크로스/데드크로스 인덱스 목록
        """
        fast_ma = self.calculate_sma(prices, fast_period)
        slow_ma = self.calculate_sma(prices, slow_period)

        # 크로스오버 감지
        golden_cross = []  # 골든크로스: fast가 slow 상향 돌파
        death_cross = []   # 데드크로스: fast가 slow 하향 돌파

        for i in range(1, len(prices)):
            if np.isnan(fast_ma.iloc[i]) or np.isnan(slow_ma.iloc[i]):
                continue
            if np.isnan(fast_ma.iloc[i-1]) or np.isnan(slow_ma.iloc[i-1]):
                continue

            prev_diff = fast_ma.iloc[i-1] - slow_ma.iloc[i-1]
            curr_diff = fast_ma.iloc[i] - slow_ma.iloc[i]

            if prev_diff <= 0 and curr_diff > 0:
                golden_cross.append(i)
            elif prev_diff >= 0 and curr_diff < 0:
                death_cross.append(i)

        return {"golden_cross": golden_cross, "death_cross": death_cross}

    def calculate_rsi(self, prices: pd.Series, period: int = 14) -> pd.Series:
        """
        RSI (Relative Strength Index) 계산

        Args:
            prices: 가격 시리즈
            period: RSI 기간

        Returns:
            pd.Series: RSI 값 (0-100)
        """
        delta = prices.diff()

        gain = delta.where(delta > 0, 0.0)
        loss = (-delta).where(delta < 0, 0.0)

        avg_gain = gain.rolling(window=period).mean()
        avg_loss = loss.rolling(window=period).mean()

        rs = avg_gain / avg_loss
        rsi = 100 - (100 / (1 + rs))

        return rsi

    def detect_rsi_signals(
        self,
        prices: pd.Series,
        period: int = 14,
        overbought: float = 70.0,
        oversold: float = 30.0
    ) -> Dict[str, List[int]]:
        """
        RSI 과매수/과매도 신호 감지

        Args:
            prices: 가격 시리즈
            period: RSI 기간
            overbought: 과매수 기준
            oversold: 과매도 기준

        Returns:
            Dict: 과매수/과매도 인덱스 목록
        """
        rsi = self.calculate_rsi(prices, period)

        overbought_indices = list(rsi[rsi > overbought].index)
        oversold_indices = list(rsi[rsi < oversold].index)

        return {
            "overbought": overbought_indices,
            "oversold": oversold_indices
        }

    def calculate_macd(
        self,
        prices: pd.Series,
        fast: int = 12,
        slow: int = 26,
        signal: int = 9
    ) -> Tuple[pd.Series, pd.Series, pd.Series]:
        """
        MACD 계산

        Args:
            prices: 가격 시리즈
            fast: 빠른 EMA 기간
            slow: 느린 EMA 기간
            signal: 시그널 EMA 기간

        Returns:
            Tuple: (MACD 라인, 시그널 라인, 히스토그램)
        """
        ema_fast = self.calculate_ema(prices, fast)
        ema_slow = self.calculate_ema(prices, slow)

        macd_line = ema_fast - ema_slow
        signal_line = macd_line.ewm(span=signal, adjust=False).mean()
        histogram = macd_line - signal_line

        return macd_line, signal_line, histogram

    def detect_macd_crossover(
        self,
        prices: pd.Series,
        fast: int = 12,
        slow: int = 26,
        signal: int = 9
    ) -> Dict[str, List[int]]:
        """
        MACD 교차 감지

        Args:
            prices: 가격 시리즈
            fast, slow, signal: MACD 파라미터

        Returns:
            Dict: 강세/약세 교차 인덱스 목록
        """
        macd_line, signal_line, _ = self.calculate_macd(prices, fast, slow, signal)

        bullish = []  # MACD가 시그널 상향 돌파
        bearish = []  # MACD가 시그널 하향 돌파

        for i in range(1, len(prices)):
            if np.isnan(macd_line.iloc[i]) or np.isnan(signal_line.iloc[i]):
                continue
            if np.isnan(macd_line.iloc[i-1]) or np.isnan(signal_line.iloc[i-1]):
                continue

            prev_diff = macd_line.iloc[i-1] - signal_line.iloc[i-1]
            curr_diff = macd_line.iloc[i] - signal_line.iloc[i]

            if prev_diff <= 0 and curr_diff > 0:
                bullish.append(i)
            elif prev_diff >= 0 and curr_diff < 0:
                bearish.append(i)

        return {"bullish": bullish, "bearish": bearish}

    def calculate_bollinger_bands(
        self,
        prices: pd.Series,
        period: int = 20,
        std_dev: float = 2.0
    ) -> Tuple[pd.Series, pd.Series, pd.Series]:
        """
        볼린저 밴드 계산

        Args:
            prices: 가격 시리즈
            period: 이동평균 기간
            std_dev: 표준편차 배수

        Returns:
            Tuple: (상단 밴드, 중간 밴드, 하단 밴드)
        """
        middle = self.calculate_sma(prices, period)
        std = prices.rolling(window=period).std()

        upper = middle + (std * std_dev)
        lower = middle - (std * std_dev)

        return upper, middle, lower

    def detect_bollinger_signals(
        self,
        prices: pd.Series,
        period: int = 20,
        std_dev: float = 2.0
    ) -> Dict[str, List[int]]:
        """
        볼린저 밴드 신호 감지

        Args:
            prices: 가격 시리즈
            period: 이동평균 기간
            std_dev: 표준편차 배수

        Returns:
            Dict: 스퀴즈/이탈 인덱스 목록
        """
        upper, middle, lower = self.calculate_bollinger_bands(prices, period, std_dev)
        band_width = (upper - lower) / middle

        # 스퀴즈: 밴드 폭이 좁아짐
        squeeze = []
        # 이탈: 가격이 밴드 밖으로
        breakout = []

        avg_width = band_width.rolling(window=period).mean()

        for i in range(period, len(prices)):
            if np.isnan(band_width.iloc[i]) or np.isnan(avg_width.iloc[i]):
                continue

            # 스퀴즈: 밴드폭이 평균의 50% 미만
            if band_width.iloc[i] < avg_width.iloc[i] * 0.5:
                squeeze.append(i)

            # 이탈: 가격이 상/하단 밴드 돌파
            if prices.iloc[i] > upper.iloc[i] or prices.iloc[i] < lower.iloc[i]:
                breakout.append(i)

        return {"squeeze": squeeze, "breakout": breakout}

    def calculate_atr(
        self,
        high: pd.Series,
        low: pd.Series,
        close: pd.Series,
        period: int = 14
    ) -> pd.Series:
        """
        ATR (Average True Range) 계산

        Args:
            high: 고가 시리즈
            low: 저가 시리즈
            close: 종가 시리즈
            period: ATR 기간

        Returns:
            pd.Series: ATR 값
        """
        prev_close = close.shift(1)

        tr1 = high - low
        tr2 = (high - prev_close).abs()
        tr3 = (low - prev_close).abs()

        tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
        atr = tr.rolling(window=period).mean()

        return atr

    def calculate_all(
        self,
        prices: pd.Series,
        high: pd.Series = None,
        low: pd.Series = None
    ) -> Dict[str, Any]:
        """
        모든 지표 일괄 계산

        Args:
            prices: 종가 시리즈
            high: 고가 시리즈 (ATR용, 옵션)
            low: 저가 시리즈 (ATR용, 옵션)

        Returns:
            Dict: 모든 지표 결과
        """
        result = {
            "sma_20": self.calculate_sma(prices, 20),
            "ema_20": self.calculate_ema(prices, 20),
            "rsi_14": self.calculate_rsi(prices, 14),
        }

        macd, signal, histogram = self.calculate_macd(prices)
        result["macd"] = {
            "macd": macd,
            "signal": signal,
            "histogram": histogram
        }

        upper, middle, lower = self.calculate_bollinger_bands(prices)
        result["bollinger"] = {
            "upper": upper,
            "middle": middle,
            "lower": lower
        }

        if high is not None and low is not None:
            result["atr_14"] = self.calculate_atr(high, low, prices)

        return result

    def cache_result(
        self,
        key: str,
        data: Any,
        ttl: int = None
    ) -> bool:
        """
        결과 캐싱

        Args:
            key: 캐시 키
            data: 캐싱할 데이터
            ttl: TTL (초)

        Returns:
            bool: 캐싱 성공 여부
        """
        import json

        redis_client = get_redis_client()
        if redis_client is None:
            return False

        if ttl is None:
            ttl = self.cache_ttl

        try:
            # numpy/pandas를 JSON으로 변환
            if isinstance(data, (np.ndarray, pd.Series)):
                data = data.tolist()

            redis_client.setex(key, ttl, json.dumps(data))
            return True
        except Exception as e:
            logger.error(f"Cache error: {e}")
            return False

    def get_cached_result(self, key: str) -> Optional[Any]:
        """
        캐시된 결과 조회

        Args:
            key: 캐시 키

        Returns:
            Optional[Any]: 캐시된 데이터 또는 None
        """
        import json

        redis_client = get_redis_client()
        if redis_client is None:
            return None

        try:
            cached = redis_client.get(key)
            if cached:
                return json.loads(cached)
            return None
        except Exception as e:
            logger.error(f"Cache read error: {e}")
            return None
