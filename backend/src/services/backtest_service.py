"""
Backtesting Engine Service

백테스팅 엔진 - 전략 검증, 성과 분석, 슬리피지/수수료 시뮬레이션
"""

from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field
from datetime import datetime, timezone
import numpy as np
import pandas as pd
import uuid
import logging

from src.services.signal_service import SignalService

logger = logging.getLogger(__name__)


@dataclass
class Trade:
    """개별 거래 기록"""
    trade_id: str
    entry_date: datetime
    exit_date: Optional[datetime]
    side: str  # LONG or SHORT
    entry_price: float
    exit_price: Optional[float]
    quantity: int
    pnl: float = 0.0
    return_pct: float = 0.0
    slippage_cost: float = 0.0
    fee_cost: float = 0.0

    def to_dict(self) -> Dict[str, Any]:
        """딕셔너리 변환"""
        return {
            "trade_id": self.trade_id,
            "entry_date": self.entry_date.isoformat(),
            "exit_date": self.exit_date.isoformat() if self.exit_date else None,
            "side": self.side,
            "entry_price": self.entry_price,
            "exit_price": self.exit_price,
            "quantity": self.quantity,
            "pnl": self.pnl,
            "return_pct": self.return_pct
        }


@dataclass
class BacktestResult:
    """백테스트 결과"""
    backtest_id: str
    strategy: str
    start_date: datetime
    end_date: datetime
    initial_capital: float
    final_capital: float
    total_return: float
    sharpe_ratio: float
    max_drawdown: float
    win_rate: float
    total_trades: int
    total_fees: float = 0.0
    total_slippage: float = 0.0
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))

    def to_dict(self) -> Dict[str, Any]:
        """딕셔너리 변환"""
        return {
            "backtest_id": self.backtest_id,
            "strategy": self.strategy,
            "start_date": self.start_date.isoformat(),
            "end_date": self.end_date.isoformat(),
            "initial_capital": self.initial_capital,
            "final_capital": self.final_capital,
            "total_return": self.total_return,
            "sharpe_ratio": self.sharpe_ratio,
            "max_drawdown": self.max_drawdown,
            "win_rate": self.win_rate,
            "total_trades": self.total_trades
        }


@dataclass
class BacktestService:
    """백테스팅 서비스 - 전략 검증 및 성과 분석"""
    initial_capital: float = 10000000.0  # 1000만원
    slippage_enabled: bool = True
    slippage_rate: float = 0.001  # 0.1%
    fee_enabled: bool = True
    fee_rate: float = 0.00015  # 0.015%
    signal_service: SignalService = field(default_factory=SignalService)
    data: Optional[pd.DataFrame] = field(default=None, init=False)
    _results: List[BacktestResult] = field(default_factory=list, init=False)

    def load_data(self, ohlc_data: pd.DataFrame) -> bool:
        """OHLC 데이터 로딩"""
        required_cols = ['date', 'open', 'high', 'low', 'close', 'volume']
        for col in required_cols:
            if col not in ohlc_data.columns:
                logger.error(f"Missing required column: {col}")
                return False
        self.data = ohlc_data.copy()
        logger.info(f"Loaded {len(ohlc_data)} rows of data")
        return True

    def get_data_years(self) -> float:
        """데이터 기간 (년)"""
        if self.data is None or len(self.data) == 0:
            return 0.0
        return len(self.data) / 252  # 연간 거래일 기준

    def run_strategy(self, strategy: str, params: Optional[Dict] = None) -> Dict[str, Any]:
        """전략 실행"""
        if self.data is None:
            raise ValueError("Data not loaded. Call load_data() first.")
        if params is None:
            params = {}
        if strategy in ["3MA_5MA", "MA_CROSSOVER"]:
            return self._run_ma_crossover_strategy(params)
        else:
            raise ValueError(f"Unknown strategy: {strategy}")

    def _run_ma_crossover_strategy(self, params: Dict) -> Dict[str, Any]:
        """이동평균 교차 전략 실행"""
        fast_period = params.get("fast_period", 5)
        slow_period = params.get("slow_period", 20)
        prices = self.data['close']
        signals = self.signal_service.generate_ma_signals(prices, fast_period, slow_period)
        trades = []
        equity_curve = [self.initial_capital]
        capital = self.initial_capital
        position = None
        total_fees = 0.0
        total_slippage = 0.0
        for i in range(1, len(prices)):
            if position is None and i in signals["buy"]:
                entry_price = prices.iloc[i]
                slippage = entry_price * self.slippage_rate if self.slippage_enabled else 0
                entry_price += slippage
                fee = capital * self.fee_rate if self.fee_enabled else 0
                quantity = int((capital - fee) / entry_price)
                if quantity > 0:
                    position = Trade(
                        trade_id=f"trade_{uuid.uuid4().hex[:8]}",
                        entry_date=self.data['date'].iloc[i],
                        exit_date=None,
                        side="LONG",
                        entry_price=entry_price,
                        exit_price=None,
                        quantity=quantity,
                        slippage_cost=slippage * quantity,
                        fee_cost=fee
                    )
                    capital -= (entry_price * quantity + fee)
                    total_fees += fee
                    total_slippage += slippage * quantity
            elif position is not None and i in signals["sell"]:
                exit_price = prices.iloc[i]
                slippage = exit_price * self.slippage_rate if self.slippage_enabled else 0
                exit_price -= slippage
                fee = (exit_price * position.quantity) * self.fee_rate if self.fee_enabled else 0
                pnl = (exit_price - position.entry_price) * position.quantity - fee
                position.exit_date = self.data['date'].iloc[i]
                position.exit_price = exit_price
                position.pnl = pnl
                position.return_pct = ((exit_price / position.entry_price) - 1) * 100
                position.fee_cost += fee
                position.slippage_cost += slippage * position.quantity
                capital += exit_price * position.quantity - fee
                trades.append(position)
                position = None
                total_fees += fee
                total_slippage += slippage * position.quantity if position else 0
            current_equity = capital
            if position is not None:
                current_equity += prices.iloc[i] * position.quantity
            equity_curve.append(current_equity)
        if position is not None:
            exit_price = prices.iloc[-1]
            pnl = (exit_price - position.entry_price) * position.quantity
            position.exit_date = self.data['date'].iloc[-1]
            position.exit_price = exit_price
            position.pnl = pnl
            position.return_pct = ((exit_price / position.entry_price) - 1) * 100
            capital += exit_price * position.quantity
            trades.append(position)
        metrics = self._calculate_metrics(trades, equity_curve, total_fees, total_slippage)
        result = {
            "trades": trades,
            "metrics": metrics,
            "equity_curve": equity_curve,
            "total_fees": total_fees,
            "total_slippage": total_slippage
        }
        self._last_result = result
        return result

    def _calculate_metrics(
        self, trades: List[Trade], equity_curve: List[float],
        total_fees: float, total_slippage: float
    ) -> Dict[str, Any]:
        """성과 지표 계산"""
        if len(equity_curve) < 2:
            return self._empty_metrics()
        initial = equity_curve[0]
        final = equity_curve[-1]
        total_return = ((final / initial) - 1) * 100
        returns = pd.Series(equity_curve).pct_change().dropna()
        if len(returns) > 0 and returns.std() > 0:
            sharpe_ratio = (returns.mean() / returns.std()) * np.sqrt(252)
        else:
            sharpe_ratio = 0.0
        peak = pd.Series(equity_curve).cummax()
        drawdown = (pd.Series(equity_curve) - peak) / peak * 100
        max_drawdown = drawdown.min()
        if len(trades) > 0:
            winning_trades = [t for t in trades if t.pnl > 0]
            win_rate = (len(winning_trades) / len(trades)) * 100
        else:
            win_rate = 0.0
        return {
            "total_return": total_return,
            "sharpe_ratio": sharpe_ratio,
            "max_drawdown": max_drawdown,
            "win_rate": win_rate,
            "total_trades": len(trades),
            "total_fees": total_fees,
            "total_slippage": total_slippage,
            "final_capital": final
        }

    def _empty_metrics(self) -> Dict[str, Any]:
        """빈 지표"""
        return {
            "total_return": 0.0,
            "sharpe_ratio": 0.0,
            "max_drawdown": 0.0,
            "win_rate": 0.0,
            "total_trades": 0,
            "total_fees": 0.0,
            "total_slippage": 0.0,
            "final_capital": self.initial_capital
        }

    def save_result(self, result: Dict[str, Any]) -> bool:
        """백테스트 결과 저장"""
        try:
            bt_result = BacktestResult(
                backtest_id=f"bt_{uuid.uuid4().hex[:8]}",
                strategy="3MA_5MA",
                start_date=self.data['date'].iloc[0] if self.data is not None else datetime.now(timezone.utc),
                end_date=self.data['date'].iloc[-1] if self.data is not None else datetime.now(timezone.utc),
                initial_capital=self.initial_capital,
                final_capital=result["metrics"]["final_capital"],
                total_return=result["metrics"]["total_return"],
                sharpe_ratio=result["metrics"]["sharpe_ratio"],
                max_drawdown=result["metrics"]["max_drawdown"],
                win_rate=result["metrics"]["win_rate"],
                total_trades=result["metrics"]["total_trades"],
                total_fees=result.get("total_fees", 0.0),
                total_slippage=result.get("total_slippage", 0.0)
            )
            self._results.append(bt_result)
            logger.info(f"Backtest result saved: {bt_result.backtest_id}")
            return True
        except Exception as e:
            logger.error(f"Failed to save result: {e}")
            return False

    def get_backtest_history(self, limit: int = 100) -> List[BacktestResult]:
        """백테스트 이력 조회"""
        return sorted(self._results, key=lambda x: x.created_at, reverse=True)[:limit]
