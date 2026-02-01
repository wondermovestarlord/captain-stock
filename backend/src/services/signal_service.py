"""Signal Generation Service - 3MA/5MA 기반 매매 신호 생성 서비스"""
from typing import Dict, Any, List, Tuple, Optional
import numpy as np
import pandas as pd
import logging
from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from src.services.indicator_service import IndicatorService

logger = logging.getLogger(__name__)

class SignalType(Enum):
    """신호 유형"""
    STRONG_BUY = "STRONG_BUY"
    BUY = "BUY"
    HOLD = "HOLD"
    SELL = "SELL"
    STRONG_SELL = "STRONG_SELL"

@dataclass
class SignalRecord:
    """신호 레코드 데이터 클래스 - 신호 생성 결과를 저장하기 위한 구조체"""
    symbol: str
    signal_type: str
    strength: float
    indicators: Dict[str, Any] = field(default_factory=dict)
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))

    def to_dict(self) -> Dict[str, Any]:
        """딕셔너리 변환"""
        return {
            "symbol": self.symbol,
            "signal_type": self.signal_type,
            "strength": self.strength,
            "indicators": self.indicators,
            "created_at": self.created_at.isoformat()
        }

def validate_signal_data(signal: Dict[str, Any]) -> Tuple[bool, List[str]]:
    """신호 데이터 유효성 검증"""
    errors = []
    if "symbol" not in signal or not signal["symbol"]:
        errors.append("missing_symbol")
    if "signal_type" not in signal or not signal["signal_type"]:
        errors.append("missing_signal_type")
    strength = signal.get("strength")
    if strength is not None:
        if not isinstance(strength, (int, float)):
            errors.append("invalid_strength")
        elif strength < 0.0 or strength > 1.0:
            errors.append("invalid_strength")
    return len(errors) == 0, errors

@dataclass
class SignalService:
    """매매 신호 생성 서비스 - 3MA/5MA 이동평균 교차, RSI, MACD 기반 복합 신호 생성"""
    # Thresholds for signal recommendation (extracted from magic numbers)
    STRONG_BUY_THRESHOLD: float = 0.8
    BUY_THRESHOLD: float = 0.6
    HOLD_THRESHOLD: float = 0.4
    SELL_THRESHOLD: float = 0.2

    indicator_service: IndicatorService = field(default_factory=IndicatorService)
    cooldown_period: int = 5  # 신호 쿨다운 (5봉)
    _signal_history: List[SignalRecord] = field(default_factory=list, init=False)
    _last_signal_timestamp: Dict[str, datetime] = field(default_factory=dict, init=False)

    def generate_ma_signals(
        self,
        prices: pd.Series,
        fast_period: int = 5,
        slow_period: int = 20
    ) -> Dict[str, List[int]]:
        """이동평균 교차 매매 신호 생성"""
        min_required = max(fast_period, slow_period) + 1
        if len(prices) < min_required:
            logger.warning(f"Insufficient data for MA signals: {len(prices)} < {min_required}")
            return {"buy": [], "sell": []}
        crossovers = self.indicator_service.detect_ma_crossover(prices, fast_period, slow_period)
        return {
            "buy": crossovers.get("golden_cross", []),
            "sell": crossovers.get("death_cross", [])
        }

    def generate_rsi_signals(
        self,
        prices: pd.Series,
        period: int = 14,
        overbought: float = 70.0,
        oversold: float = 30.0
    ) -> Dict[str, Any]:
        """RSI 기반 매매 신호 생성"""
        min_required = period + 1
        if len(prices) < min_required:
            logger.warning(f"Insufficient data for RSI signals: {len(prices)} < {min_required}")
            return {
                "overbought": [], "oversold": [], "buy_opportunity": [],
                "sell_opportunity": [], "current_rsi": None
            }
        rsi = self.indicator_service.calculate_rsi(prices, period)
        rsi_signals = self.indicator_service.detect_rsi_signals(prices, period, overbought, oversold)
        buy_opportunities = []
        sell_opportunities = []
        for i in range(1, len(rsi)):
            if np.isnan(rsi.iloc[i]) or np.isnan(rsi.iloc[i-1]):
                continue
            if rsi.iloc[i-1] <= oversold and rsi.iloc[i] > oversold:
                buy_opportunities.append(i)
            if rsi.iloc[i-1] >= overbought and rsi.iloc[i] < overbought:
                sell_opportunities.append(i)
        return {
            "overbought": rsi_signals.get("overbought", []),
            "oversold": rsi_signals.get("oversold", []),
            "buy_opportunity": buy_opportunities,
            "sell_opportunity": sell_opportunities,
            "current_rsi": rsi.iloc[-1] if len(rsi) > 0 else None
        }

    def generate_macd_signals(
        self,
        prices: pd.Series,
        fast: int = 12,
        slow: int = 26,
        signal: int = 9
    ) -> Dict[str, Any]:
        """MACD 기반 매매 신호 생성"""
        min_required = slow + signal
        if len(prices) < min_required:
            logger.warning(f"Insufficient data for MACD signals: {len(prices)} < {min_required}")
            return {
                "bullish": [], "bearish": [], "histogram_positive": [],
                "histogram_negative": [], "histogram": [],
                "current_macd": None, "current_signal": None
            }
        macd_line, signal_line, histogram = self.indicator_service.calculate_macd(prices, fast, slow, signal)
        crossovers = self.indicator_service.detect_macd_crossover(prices, fast, slow, signal)
        histogram_positive = []
        histogram_negative = []
        for i in range(len(histogram)):
            if np.isnan(histogram.iloc[i]):
                continue
            if histogram.iloc[i] > 0:
                histogram_positive.append(i)
            elif histogram.iloc[i] < 0:
                histogram_negative.append(i)
        return {
            "bullish": crossovers.get("bullish", []),
            "bearish": crossovers.get("bearish", []),
            "histogram_positive": histogram_positive,
            "histogram_negative": histogram_negative,
            "histogram": histogram.tolist(),
            "current_macd": macd_line.iloc[-1] if len(macd_line) > 0 else None,
            "current_signal": signal_line.iloc[-1] if len(signal_line) > 0 else None
        }

    def generate_all_signals(self, ohlc: pd.DataFrame) -> Dict[str, Any]:
        """모든 신호 일괄 생성"""
        prices = ohlc['close']
        ma_signals = self.generate_ma_signals(prices, fast_period=5, slow_period=20)
        rsi_signals = self.generate_rsi_signals(prices)
        macd_signals = self.generate_macd_signals(prices)
        strength = self._calculate_signal_strength(ma_signals, rsi_signals, macd_signals, len(prices) - 1)
        return {
            "ma_signals": ma_signals,
            "rsi_signals": rsi_signals,
            "macd_signals": macd_signals,
            "strength": strength,
            "confidence": strength
        }

    def _calculate_signal_strength(
        self,
        ma_signals: Dict,
        rsi_signals: Dict,
        macd_signals: Dict,
        current_idx: int
    ) -> float:
        """신호 강도 계산 (0.0 ~ 1.0) - 최근 5봉 내 신호 개수를 기반으로 계산"""
        lookback = 5
        min_idx = max(0, current_idx - lookback)
        score = 0.0
        max_score = 3.0
        recent_ma_buy = [i for i in ma_signals.get("buy", []) if min_idx <= i <= current_idx]
        recent_ma_sell = [i for i in ma_signals.get("sell", []) if min_idx <= i <= current_idx]
        if recent_ma_buy:
            score += 1.0
        elif recent_ma_sell:
            score -= 0.5
        current_rsi = rsi_signals.get("current_rsi")
        if current_rsi is not None and not np.isnan(current_rsi):
            if current_rsi < 30:
                score += 1.0
            elif current_rsi > 70:
                score -= 0.5
            elif 40 <= current_rsi <= 60:
                score += 0.3
        recent_bullish = [i for i in macd_signals.get("bullish", []) if min_idx <= i <= current_idx]
        recent_bearish = [i for i in macd_signals.get("bearish", []) if min_idx <= i <= current_idx]
        if recent_bullish:
            score += 1.0
        elif recent_bearish:
            score -= 0.5
        normalized = (score + max_score) / (2 * max_score)
        return max(0.0, min(1.0, normalized))

    def generate_composite_signal(self, ohlc: pd.DataFrame) -> Dict[str, Any]:
        """복합 매매 신호 생성 - 다중 지표를 종합하여 최종 추천 생성"""
        all_signals = self.generate_all_signals(ohlc)
        strength = all_signals["strength"]
        if strength >= self.STRONG_BUY_THRESHOLD:
            recommendation = SignalType.STRONG_BUY.value
        elif strength >= self.BUY_THRESHOLD:
            recommendation = SignalType.BUY.value
        elif strength >= self.HOLD_THRESHOLD:
            recommendation = SignalType.HOLD.value
        elif strength >= self.SELL_THRESHOLD:
            recommendation = SignalType.SELL.value
        else:
            recommendation = SignalType.STRONG_SELL.value
        return {
            "recommendation": recommendation,
            "strength": strength,
            "ma_signals": all_signals["ma_signals"],
            "rsi_signals": all_signals["rsi_signals"],
            "macd_signals": all_signals["macd_signals"],
            "timestamp": datetime.now(timezone.utc).isoformat()
        }

    def filter_signals_by_strength(self, prices: pd.Series, min_strength: float = 0.7) -> List[Dict[str, Any]]:
        """강도별 신호 필터링"""
        filtered_signals = []
        ma_signals = self.generate_ma_signals(prices)
        rsi_signals = self.generate_rsi_signals(prices)
        macd_signals = self.generate_macd_signals(prices)
        for idx in ma_signals.get("buy", []):
            strength = self._calculate_signal_strength(ma_signals, rsi_signals, macd_signals, idx)
            if strength >= min_strength:
                filtered_signals.append({
                    "index": idx,
                    "type": "BUY",
                    "strength": strength,
                    "trigger": "MA_CROSSOVER"
                })
        return filtered_signals

    def filter_by_timeframe(self, signals: List[Dict], start_idx: int, end_idx: int) -> List[Dict]:
        """시간대별 신호 필터링"""
        return [s for s in signals if start_idx <= s.get("index", 0) <= end_idx]

    def save_signal(self, signal: SignalRecord) -> bool:
        """신호 저장 (메모리) - 쿨다운 기간 체크: 동일 종목에 대해 5봉 이내 중복 신호 방지"""
        try:
            last_signal_time = self._last_signal_timestamp.get(signal.symbol)
            if last_signal_time is not None:
                recent_signals = [
                    s for s in self._signal_history
                    if s.symbol == signal.symbol and s.created_at > last_signal_time
                ]
                if len(recent_signals) < self.cooldown_period:
                    logger.info(
                        f"Signal rejected due to cooldown: {signal.symbol} "
                        f"({len(recent_signals)}/{self.cooldown_period} bars)"
                    )
                    return False
            self._signal_history.append(signal)
            self._last_signal_timestamp[signal.symbol] = signal.created_at
            logger.info(f"Signal saved: {signal.symbol} - {signal.signal_type}")
            return True
        except Exception as e:
            logger.error(f"Failed to save signal: {e}")
            return False

    def get_signals_by_symbol(self, symbol: str, limit: int = 100) -> List[SignalRecord]:
        """심볼별 신호 조회"""
        filtered = [s for s in self._signal_history if s.symbol == symbol]
        return sorted(filtered, key=lambda x: x.created_at, reverse=True)[:limit]

    def get_signal_history(self, limit: int = 100) -> List[SignalRecord]:
        """전체 신호 이력 조회"""
        return sorted(self._signal_history, key=lambda x: x.created_at, reverse=True)[:limit]

    def track_signal_performance(self, signal: SignalRecord, entry_price: float, exit_price: float) -> Dict[str, Any]:
        """신호 성과 추적 (백테스트용)"""
        if signal.signal_type in ["BUY", "STRONG_BUY"]:
            profit_pct = (exit_price - entry_price) / entry_price * 100
        else:
            profit_pct = (entry_price - exit_price) / entry_price * 100
        return {
            "symbol": signal.symbol,
            "signal_type": signal.signal_type,
            "entry_price": entry_price,
            "exit_price": exit_price,
            "profit_pct": profit_pct,
            "is_profitable": profit_pct > 0,
            "signal_strength": signal.strength
        }
