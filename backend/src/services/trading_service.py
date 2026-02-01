"""
Paper Trading Order Execution Service

모의 주문 실행 엔진 - 슬리피지 시뮬레이션, 수수료 계산, 거래 이력 기록
"""

from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
import uuid
import logging

logger = logging.getLogger(__name__)


class OrderStatus(Enum):
    """주문 상태"""
    PENDING = "PENDING"
    EXECUTED = "EXECUTED"
    CANCELLED = "CANCELLED"
    FAILED = "FAILED"


class OrderSide(Enum):
    """거래 방향"""
    BUY = "BUY"
    SELL = "SELL"


class Market(Enum):
    """시장 유형"""
    KRX = "KRX"       # 한국거래소
    NYSE = "NYSE"     # 뉴욕증권거래소
    NASDAQ = "NASDAQ" # 나스닥
    CRYPTO = "CRYPTO" # 암호화폐


# 시장별 슬리피지 (%)
SLIPPAGE_RATES = {
    "KRX": 0.10,      # 0.10%
    "NYSE": 0.15,     # 0.15%
    "NASDAQ": 0.15,   # 0.15%
    "CRYPTO": 0.30,   # 0.30%
}

# 시장별 수수료 (%)
FEE_RATES = {
    "KRX": 0.015,     # 0.015%
    "NYSE": 0.0,      # $0 (무료)
    "NASDAQ": 0.0,    # $0 (무료)
    "CRYPTO": 0.05,   # 0.05%
}


@dataclass
class OrderResult:
    """주문 결과 데이터 클래스"""
    order_id: str
    portfolio_id: str
    symbol: str
    side: str
    quantity: int
    market_price: float
    execution_price: float
    fee: float
    total_cost: float
    status: str
    market: str
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    executed_at: Optional[datetime] = None

    def to_dict(self) -> Dict[str, Any]:
        """딕셔너리 변환"""
        return {
            "order_id": self.order_id,
            "portfolio_id": self.portfolio_id,
            "symbol": self.symbol,
            "side": self.side,
            "quantity": self.quantity,
            "market_price": self.market_price,
            "execution_price": self.execution_price,
            "fee": self.fee,
            "total_cost": self.total_cost,
            "status": self.status,
            "market": self.market,
            "created_at": self.created_at.isoformat(),
            "executed_at": self.executed_at.isoformat() if self.executed_at else None
        }


@dataclass
class TradingService:
    """Paper Trading 주문 실행 서비스 - 슬리피지 시뮬레이션, 수수료 계산, 거래 이력"""
    paper_trading_mode: bool = True
    _orders: Dict[str, OrderResult] = field(default_factory=dict, init=False)
    _transactions: List[OrderResult] = field(default_factory=list, init=False)

    def get_slippage_rate(self, market: str) -> float:
        """시장별 슬리피지 비율 반환"""
        return SLIPPAGE_RATES.get(market, 0.10)

    def get_fee_rate(self, market: str) -> float:
        """시장별 수수료 비율 반환"""
        return FEE_RATES.get(market, 0.0)

    def calculate_fee(self, amount: float, market: str) -> float:
        """수수료 계산"""
        fee_rate = self.get_fee_rate(market) / 100  # 퍼센트 → 소수
        return amount * fee_rate

    def _apply_slippage(self, price: float, side: str, market: str) -> float:
        """슬리피지 적용"""
        slippage_rate = self.get_slippage_rate(market) / 100  # 퍼센트 → 소수
        if side == "BUY":
            # 매수 시 더 비싸게 체결
            return price * (1 + slippage_rate)
        else:
            # 매도 시 더 싸게 체결
            return price * (1 - slippage_rate)

    def _validate_order(self, symbol: str, side: str, quantity: int, market_price: float) -> None:
        """주문 유효성 검증"""
        if quantity <= 0:
            raise ValueError(f"Quantity must be positive, got {quantity}")
        if market_price <= 0:
            raise ValueError(f"Price must be positive, got {market_price}")
        if side not in ["BUY", "SELL"]:
            raise ValueError(f"Invalid side, must be BUY or SELL, got {side}")

    def execute_market_order(
        self,
        portfolio_id: str,
        symbol: str,
        side: str,
        quantity: int,
        market_price: float,
        market: str
    ) -> OrderResult:
        """시장가 주문 실행"""
        self._validate_order(symbol, side, quantity, market_price)
        order_id = f"ord_{uuid.uuid4().hex[:8]}"
        # 슬리피지 적용
        execution_price = self._apply_slippage(market_price, side, market)
        # 거래 금액 및 수수료 계산
        trade_amount = execution_price * quantity
        fee = self.calculate_fee(trade_amount, market)
        # 총 비용 계산
        if side == "BUY":
            total_cost = trade_amount + fee
        else:
            total_cost = trade_amount - fee  # 매도 시 수수료 차감
        now = datetime.now(timezone.utc)
        result = OrderResult(
            order_id=order_id,
            portfolio_id=portfolio_id,
            symbol=symbol,
            side=side,
            quantity=quantity,
            market_price=market_price,
            execution_price=execution_price,
            fee=fee,
            total_cost=total_cost,
            status=OrderStatus.EXECUTED.value,
            market=market,
            created_at=now,
            executed_at=now
        )
        self._orders[order_id] = result
        self._transactions.append(result)
        logger.info(f"Order executed: {order_id} - {side} {quantity} {symbol} @ {execution_price}")
        return result

    def get_order(self, order_id: str) -> Optional[OrderResult]:
        """주문 조회"""
        return self._orders.get(order_id)

    def get_transaction_history(
        self,
        portfolio_id: str,
        symbol: Optional[str] = None,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
        limit: int = 100
    ) -> List[OrderResult]:
        """거래 이력 조회"""
        filtered = [t for t in self._transactions if t.portfolio_id == portfolio_id]
        if symbol:
            filtered = [t for t in filtered if t.symbol == symbol]
        if start_date:
            filtered = [t for t in filtered if t.created_at >= start_date]
        if end_date:
            filtered = [t for t in filtered if t.created_at <= end_date]
        return sorted(filtered, key=lambda x: x.created_at, reverse=True)[:limit]

    def cancel_order(self, order_id: str) -> bool:
        """주문 취소 (Paper Trading에서는 즉시 체결되므로 거의 사용되지 않음)"""
        order = self._orders.get(order_id)
        if not order:
            return False
        if order.status == OrderStatus.EXECUTED.value:
            return False  # 이미 체결된 주문은 취소 불가
        order.status = OrderStatus.CANCELLED.value
        logger.info(f"Order cancelled: {order_id}")
        return True
