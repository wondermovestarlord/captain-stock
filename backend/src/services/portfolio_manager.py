"""
Portfolio Management Service

포트폴리오 관리 서비스 - 20 포지션 제한, 실시간 가치 계산, 다중 통화 지원
"""

from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
import uuid
import logging

logger = logging.getLogger(__name__)


class PositionStatus(Enum):
    """포지션 상태"""
    OPEN = "OPEN"
    CLOSED = "CLOSED"


class TransactionType(Enum):
    """거래 유형"""
    OPEN = "OPEN"
    CLOSE = "CLOSE"
    DEPOSIT = "DEPOSIT"
    WITHDRAW = "WITHDRAW"


@dataclass
class Position:
    """포지션 데이터 클래스"""
    id: str
    portfolio_id: str
    symbol: str
    quantity: int
    entry_price: float
    side: str  # LONG or SHORT
    status: PositionStatus
    exit_price: Optional[float] = None
    realized_pnl: Optional[float] = None
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    closed_at: Optional[datetime] = None

    def to_dict(self) -> Dict[str, Any]:
        """딕셔너리 변환"""
        return {
            "id": self.id,
            "portfolio_id": self.portfolio_id,
            "symbol": self.symbol,
            "quantity": self.quantity,
            "entry_price": self.entry_price,
            "side": self.side,
            "status": self.status.value,
            "exit_price": self.exit_price,
            "realized_pnl": self.realized_pnl,
            "created_at": self.created_at.isoformat(),
            "closed_at": self.closed_at.isoformat() if self.closed_at else None
        }


@dataclass
class Portfolio:
    """포트폴리오 데이터 클래스"""
    id: str
    user_id: str
    name: str
    currency: str
    cash_balance: float
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))

    def to_dict(self) -> Dict[str, Any]:
        """딕셔너리 변환"""
        return {
            "id": self.id,
            "user_id": self.user_id,
            "name": self.name,
            "currency": self.currency,
            "cash_balance": self.cash_balance,
            "created_at": self.created_at.isoformat()
        }


@dataclass
class Transaction:
    """거래 내역 데이터 클래스"""
    id: str
    portfolio_id: str
    position_id: Optional[str]
    transaction_type: TransactionType
    symbol: Optional[str]
    quantity: Optional[int]
    price: Optional[float]
    amount: float
    timestamp: datetime = field(default_factory=lambda: datetime.now(timezone.utc))


class PositionLimitExceeded(Exception):
    """20 포지션 제한 초과 예외"""
    pass


class InsufficientBalanceError(Exception):
    """잔고 부족 예외"""
    pass


@dataclass
class PortfolioManager:
    """포트폴리오 관리 서비스 - 20 포지션 제한, 실시간 가치 계산, 다중 통화 지원"""
    max_positions: int = 20
    _portfolios: Dict[str, Portfolio] = field(default_factory=dict, init=False)
    _positions: Dict[str, Position] = field(default_factory=dict, init=False)
    _transactions: List[Transaction] = field(default_factory=list, init=False)
    _exchange_rates: Dict[str, float] = field(default_factory=dict, init=False)

    def create_portfolio(
        self,
        user_id: str,
        name: str,
        currency: str,
        initial_balance: float = 0.0
    ) -> Portfolio:
        """포트폴리오 생성"""
        portfolio_id = f"port_{uuid.uuid4().hex[:8]}"
        portfolio = Portfolio(
            id=portfolio_id,
            user_id=user_id,
            name=name,
            currency=currency,
            cash_balance=initial_balance
        )
        self._portfolios[portfolio_id] = portfolio
        logger.info(f"Portfolio created: {portfolio_id} for user {user_id}")
        return portfolio

    def get_portfolio(self, portfolio_id: str) -> Optional[Portfolio]:
        """포트폴리오 조회"""
        return self._portfolios.get(portfolio_id)

    def get_open_positions(self, portfolio_id: str) -> List[Position]:
        """오픈 포지션 조회"""
        return [
            p for p in self._positions.values()
            if p.portfolio_id == portfolio_id and p.status == PositionStatus.OPEN
        ]

    def get_closed_positions(self, portfolio_id: str) -> List[Position]:
        """종료된 포지션 조회"""
        return [
            p for p in self._positions.values()
            if p.portfolio_id == portfolio_id and p.status == PositionStatus.CLOSED
        ]

    def _validate_position(self, portfolio_id: str, quantity: int, price: float, cost: float) -> None:
        """포지션 유효성 검증"""
        if quantity <= 0:
            raise ValueError("Quantity must be positive")
        if price <= 0:
            raise ValueError("Price must be positive")
        portfolio = self._portfolios.get(portfolio_id)
        if not portfolio:
            raise ValueError(f"Portfolio not found: {portfolio_id}")
        if portfolio.cash_balance < cost:
            raise InsufficientBalanceError(
                f"Insufficient balance: {portfolio.cash_balance} < {cost}"
            )

    def open_position(
        self,
        portfolio_id: str,
        symbol: str,
        quantity: int,
        entry_price: float,
        side: str
    ) -> Position:
        """포지션 오픈 - 20 포지션 제한 체크"""
        open_positions = self.get_open_positions(portfolio_id)
        if len(open_positions) >= self.max_positions:
            raise PositionLimitExceeded(
                f"Position limit exceeded: {len(open_positions)}/{self.max_positions}"
            )
        cost = quantity * entry_price
        self._validate_position(portfolio_id, quantity, entry_price, cost)
        position_id = f"pos_{uuid.uuid4().hex[:8]}"
        position = Position(
            id=position_id,
            portfolio_id=portfolio_id,
            symbol=symbol,
            quantity=quantity,
            entry_price=entry_price,
            side=side,
            status=PositionStatus.OPEN
        )
        self._positions[position_id] = position
        # 잔고 차감
        portfolio = self._portfolios[portfolio_id]
        portfolio.cash_balance -= cost
        # 거래 내역 추가
        self._transactions.append(Transaction(
            id=f"txn_{uuid.uuid4().hex[:8]}",
            portfolio_id=portfolio_id,
            position_id=position_id,
            transaction_type=TransactionType.OPEN,
            symbol=symbol,
            quantity=quantity,
            price=entry_price,
            amount=-cost
        ))
        logger.info(f"Position opened: {position_id} - {symbol} x {quantity} @ {entry_price}")
        return position

    def close_position(self, position_id: str, exit_price: float) -> Position:
        """포지션 클로즈"""
        position = self._positions.get(position_id)
        if not position:
            raise ValueError(f"Position not found: {position_id}")
        if position.status == PositionStatus.CLOSED:
            raise ValueError(f"Position already closed: {position_id}")
        # 손익 계산
        if position.side == "LONG":
            pnl = position.quantity * (exit_price - position.entry_price)
        else:  # SHORT
            pnl = position.quantity * (position.entry_price - exit_price)
        position.exit_price = exit_price
        position.realized_pnl = pnl
        position.status = PositionStatus.CLOSED
        position.closed_at = datetime.now(timezone.utc)
        # 잔고 복구 + 손익 반영
        portfolio = self._portfolios[position.portfolio_id]
        proceeds = position.quantity * exit_price
        portfolio.cash_balance += proceeds
        # 거래 내역 추가
        self._transactions.append(Transaction(
            id=f"txn_{uuid.uuid4().hex[:8]}",
            portfolio_id=position.portfolio_id,
            position_id=position_id,
            transaction_type=TransactionType.CLOSE,
            symbol=position.symbol,
            quantity=position.quantity,
            price=exit_price,
            amount=proceeds
        ))
        logger.info(f"Position closed: {position_id} - PnL: {pnl}")
        return position

    def calculate_portfolio_value(
        self,
        portfolio_id: str,
        current_prices: Dict[str, float]
    ) -> Dict[str, float]:
        """포트폴리오 총 가치 계산"""
        portfolio = self._portfolios.get(portfolio_id)
        if not portfolio:
            raise ValueError(f"Portfolio not found: {portfolio_id}")
        open_positions = self.get_open_positions(portfolio_id)
        positions_value = 0.0
        for pos in open_positions:
            price = current_prices.get(pos.symbol, pos.entry_price)
            positions_value += pos.quantity * price
        return {
            "cash": portfolio.cash_balance,
            "positions_value": positions_value,
            "total_value": portfolio.cash_balance + positions_value
        }

    def calculate_unrealized_pnl(
        self,
        portfolio_id: str,
        current_prices: Dict[str, float]
    ) -> float:
        """미실현 손익 계산"""
        open_positions = self.get_open_positions(portfolio_id)
        total_pnl = 0.0
        for pos in open_positions:
            current_price = current_prices.get(pos.symbol, pos.entry_price)
            if pos.side == "LONG":
                pnl = pos.quantity * (current_price - pos.entry_price)
            else:  # SHORT
                pnl = pos.quantity * (pos.entry_price - current_price)
            total_pnl += pnl
        return total_pnl

    def set_exchange_rate(self, from_currency: str, to_currency: str, rate: float) -> None:
        """환율 설정"""
        key = f"{from_currency}_{to_currency}"
        self._exchange_rates[key] = rate
        # 역환율도 저장
        reverse_key = f"{to_currency}_{from_currency}"
        self._exchange_rates[reverse_key] = 1.0 / rate if rate != 0 else 0

    def convert_currency(self, amount: float, from_currency: str, to_currency: str) -> float:
        """통화 변환"""
        if from_currency == to_currency:
            return amount
        key = f"{from_currency}_{to_currency}"
        rate = self._exchange_rates.get(key, 1.0)
        return amount * rate

    def get_portfolio_value_in_currency(
        self,
        portfolio_id: str,
        target_currency: str
    ) -> float:
        """다른 통화로 포트폴리오 가치 조회"""
        portfolio = self._portfolios.get(portfolio_id)
        if not portfolio:
            raise ValueError(f"Portfolio not found: {portfolio_id}")
        base_value = portfolio.cash_balance
        return self.convert_currency(base_value, portfolio.currency, target_currency)

    def get_transaction_history(
        self,
        portfolio_id: str,
        limit: int = 100
    ) -> List[Transaction]:
        """거래 이력 조회"""
        filtered = [t for t in self._transactions if t.portfolio_id == portfolio_id]
        return sorted(filtered, key=lambda x: x.timestamp, reverse=True)[:limit]
