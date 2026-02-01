"""
Risk Management Service

자동 손절/익절(TP/SL) 관리 시스템
실시간 가격 모니터링, 일일/월간 손실 한도 관리
"""

from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
import logging

logger = logging.getLogger(__name__)


class TriggerType(Enum):
    """트리거 유형"""
    TAKE_PROFIT = "TAKE_PROFIT"
    STOP_LOSS = "STOP_LOSS"


class ExecutionStatus(Enum):
    """실행 상태"""
    PENDING = "PENDING"
    EXECUTED = "EXECUTED"
    FAILED = "FAILED"
    CANCELLED = "CANCELLED"


@dataclass
class MonitoredPosition:
    """모니터링 대상 포지션"""
    position_id: str
    symbol: str
    entry_price: float
    side: str  # LONG or SHORT
    take_profit: float
    stop_loss: float
    is_active: bool = True
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))

    def to_dict(self) -> Dict[str, Any]:
        """딕셔너리 변환"""
        return {
            "position_id": self.position_id,
            "symbol": self.symbol,
            "entry_price": self.entry_price,
            "side": self.side,
            "take_profit": self.take_profit,
            "stop_loss": self.stop_loss,
            "is_active": self.is_active,
            "created_at": self.created_at.isoformat()
        }


class DailyLossLimitExceeded(Exception):
    """일일 손실 한도 초과 예외"""
    pass


class MonthlyLossLimitExceeded(Exception):
    """월간 손실 한도 초과 예외"""
    pass


@dataclass
class RiskManager:
    """리스크 관리 서비스 - 자동 TP/SL 및 손실 한도 관리"""
    # TP/SL 기본 설정
    default_tp_percent: float = 13.0  # 13% 익절
    default_sl_percent: float = 5.0   # 5% 손절
    # 모니터링 설정
    monitoring_interval: float = 1.0  # 1초
    max_execution_latency: float = 3.0  # 3초 이내 실행
    # 손실 한도
    daily_loss_limit_percent: float = 3.0   # 일일 3%
    monthly_loss_limit_percent: float = 8.0  # 월간 8%
    min_tpsl_ratio: float = 2.0  # 최소 리스크/리워드 비율
    # 내부 상태
    _monitored_positions: Dict[str, MonitoredPosition] = field(default_factory=dict, init=False)
    _daily_realized_pnl: float = field(default=0.0, init=False)
    _monthly_realized_pnl: float = field(default=0.0, init=False)
    _portfolio_value_snapshot: float = field(default=0.0, init=False)

    def calculate_take_profit(self, entry_price: float, side: str, tp_percent: float = None) -> float:
        """
        TP 가격 계산

        Args:
            entry_price: 진입 가격 (양수여야 함)
            side: 포지션 방향 (LONG 또는 SHORT)
            tp_percent: TP 퍼센트 (양수여야 함, None이면 기본값 사용)

        Returns:
            계산된 TP 가격

        Raises:
            ValueError: entry_price 또는 tp_percent가 0 이하일 경우
        """
        if entry_price <= 0:
            raise ValueError(f"entry_price must be positive, got {entry_price}")

        if tp_percent is None:
            tp_percent = self.default_tp_percent

        if tp_percent <= 0:
            raise ValueError(f"tp_percent must be positive, got {tp_percent}")

        if side == "LONG":
            return entry_price * (1 + tp_percent / 100)
        else:  # SHORT
            return entry_price * (1 - tp_percent / 100)

    def calculate_stop_loss(self, entry_price: float, side: str, sl_percent: float = None) -> float:
        """
        SL 가격 계산

        Args:
            entry_price: 진입 가격 (양수여야 함)
            side: 포지션 방향 (LONG 또는 SHORT)
            sl_percent: SL 퍼센트 (양수여야 함, None이면 기본값 사용)

        Returns:
            계산된 SL 가격

        Raises:
            ValueError: entry_price 또는 sl_percent가 0 이하일 경우
        """
        if entry_price <= 0:
            raise ValueError(f"entry_price must be positive, got {entry_price}")

        if sl_percent is None:
            sl_percent = self.default_sl_percent

        if sl_percent <= 0:
            raise ValueError(f"sl_percent must be positive, got {sl_percent}")

        if side == "LONG":
            return entry_price * (1 - sl_percent / 100)
        else:  # SHORT
            return entry_price * (1 + sl_percent / 100)

    def calculate_auto_tpsl(
        self, entry_price: float, side: str, tp_percent: float = None, sl_percent: float = None
    ) -> Dict[str, float]:
        """포지션 진입 시 자동 TP/SL 계산"""
        return {
            "take_profit": self.calculate_take_profit(entry_price, side, tp_percent),
            "stop_loss": self.calculate_stop_loss(entry_price, side, sl_percent)
        }

    def register_position(
        self,
        position_id: str,
        symbol: str,
        entry_price: float,
        side: str,
        take_profit: float,
        stop_loss: float
    ) -> MonitoredPosition:
        """포지션 모니터링 등록"""
        position = MonitoredPosition(
            position_id=position_id,
            symbol=symbol,
            entry_price=entry_price,
            side=side,
            take_profit=take_profit,
            stop_loss=stop_loss
        )
        self._monitored_positions[position_id] = position
        logger.info(f"Position registered for monitoring: {position_id} - TP:{take_profit} SL:{stop_loss}")
        return position

    def unregister_position(self, position_id: str) -> bool:
        """포지션 모니터링 해제"""
        if position_id in self._monitored_positions:
            self._monitored_positions[position_id].is_active = False
            del self._monitored_positions[position_id]
            logger.info(f"Position unregistered: {position_id}")
            return True
        return False

    def check_triggers(self, position_id: str, current_price: float) -> Optional[Dict[str, Any]]:
        """TP/SL 트리거 확인"""
        position = self._monitored_positions.get(position_id)
        if not position or not position.is_active:
            return None
        if position.side == "LONG":
            if current_price >= position.take_profit:
                return {"type": TriggerType.TAKE_PROFIT.value, "price": position.take_profit}
            elif current_price <= position.stop_loss:
                return {"type": TriggerType.STOP_LOSS.value, "price": position.stop_loss}
        else:  # SHORT
            if current_price <= position.take_profit:
                return {"type": TriggerType.TAKE_PROFIT.value, "price": position.take_profit}
            elif current_price >= position.stop_loss:
                return {"type": TriggerType.STOP_LOSS.value, "price": position.stop_loss}
        return None

    def execute_exit_order(
        self, position_id: str, trigger_type: str, execution_price: float
    ) -> Dict[str, Any]:
        """TP/SL 주문 실행"""
        position = self._monitored_positions.get(position_id)
        if not position:
            return {"status": "FAILED", "reason": "Position not found"}
        # 실행 결과
        result = {
            "status": ExecutionStatus.EXECUTED.value,
            "position_id": position_id,
            "trigger_type": trigger_type,
            "execution_price": execution_price,
            "entry_price": position.entry_price,
            "executed_at": datetime.now(timezone.utc).isoformat()
        }
        # PnL 계산
        if position.side == "LONG":
            pnl_per_share = execution_price - position.entry_price
        else:
            pnl_per_share = position.entry_price - execution_price
        result["pnl_per_share"] = pnl_per_share
        result["trigger_success"] = trigger_type == TriggerType.TAKE_PROFIT.value
        # 포지션 비활성화
        position.is_active = False
        logger.info(f"Exit order executed: {position_id} - {trigger_type} @ {execution_price}")
        return result

    def calculate_daily_loss_percent(self, realized_pnl: float, portfolio_value: float) -> float:
        """일일 손실 퍼센트 계산"""
        if portfolio_value <= 0:
            return 0.0
        return abs(min(0, realized_pnl)) / portfolio_value * 100

    def calculate_monthly_loss_percent(self, realized_pnl: float, portfolio_value: float) -> float:
        """월간 손실 퍼센트 계산"""
        if portfolio_value <= 0:
            return 0.0
        return abs(min(0, realized_pnl)) / portfolio_value * 100

    def update_daily_pnl(self, realized_pnl: float, portfolio_value: float) -> None:
        """일일 실현 손익 업데이트"""
        self._daily_realized_pnl = realized_pnl
        self._portfolio_value_snapshot = portfolio_value

    def update_monthly_pnl(self, realized_pnl: float, portfolio_value: float) -> None:
        """월간 실현 손익 업데이트"""
        self._monthly_realized_pnl = realized_pnl
        self._portfolio_value_snapshot = portfolio_value

    def validate_new_position(self, portfolio_value: float, position_cost: float) -> bool:
        """신규 포지션 리스크 검증"""
        # 일일 손실 한도 체크
        daily_loss_pct = self.calculate_daily_loss_percent(
            self._daily_realized_pnl, portfolio_value
        )
        if daily_loss_pct >= self.daily_loss_limit_percent:
            raise DailyLossLimitExceeded(
                f"Daily loss limit exceeded: {daily_loss_pct:.2f}% >= {self.daily_loss_limit_percent}%"
            )
        # 월간 손실 한도 체크
        monthly_loss_pct = self.calculate_monthly_loss_percent(
            self._monthly_realized_pnl, portfolio_value
        )
        if monthly_loss_pct >= self.monthly_loss_limit_percent:
            raise MonthlyLossLimitExceeded(
                f"Monthly loss limit exceeded: {monthly_loss_pct:.2f}% >= {self.monthly_loss_limit_percent}%"
            )
        return True

    def validate_tpsl_ratio(self, tp_percent: float, sl_percent: float) -> bool:
        """TP/SL 비율 검증 (최소 2:1 권장)"""
        if sl_percent <= 0:
            return False
        ratio = tp_percent / sl_percent
        return ratio >= self.min_tpsl_ratio

    def get_risk_summary(self, portfolio_value: float) -> Dict[str, Any]:
        """리스크 요약 조회"""
        daily_loss_pct = self.calculate_daily_loss_percent(
            self._daily_realized_pnl, portfolio_value
        )
        monthly_loss_pct = self.calculate_monthly_loss_percent(
            self._monthly_realized_pnl, portfolio_value
        )
        return {
            "daily_loss_percent": daily_loss_pct,
            "monthly_loss_percent": monthly_loss_pct,
            "daily_limit_remaining": max(0, self.daily_loss_limit_percent - daily_loss_pct),
            "monthly_limit_remaining": max(0, self.monthly_loss_limit_percent - monthly_loss_pct),
            "active_monitored_positions": len(self._monitored_positions),
            "daily_pnl": self._daily_realized_pnl,
            "monthly_pnl": self._monthly_realized_pnl
        }

    def get_monitored_positions(self) -> List[MonitoredPosition]:
        """활성 모니터링 포지션 조회"""
        return [p for p in self._monitored_positions.values() if p.is_active]

    def reset_daily_pnl(self) -> None:
        """일일 PnL 리셋 (매일 자정)"""
        self._daily_realized_pnl = 0.0
        logger.info("Daily PnL reset")

    def reset_monthly_pnl(self) -> None:
        """월간 PnL 리셋 (매월 1일)"""
        self._monthly_realized_pnl = 0.0
        logger.info("Monthly PnL reset")

    # ============================================
    # 비동기 모니터링 스텁 (AC2: 1초 간격 모니터링)
    # ============================================
    # 주의: 아래 메서드는 스텁입니다.
    # 실제 프로덕션에서는 Celery Beat 또는 외부 스케줄러와 연동하여
    # 백그라운드 태스크로 실행되어야 합니다.
    #
    # 예상 아키텍처:
    # - Celery Beat: 1초마다 check_all_positions 태스크 실행
    # - WebSocket: 실시간 가격 스트림 수신
    # - Event-driven: 가격 변동 시 즉시 트리거 체크
    #
    # Thread Safety:
    # - 멀티스레드 환경에서 사용 시 threading.Lock 필요
    # - _monitored_positions 딕셔너리 접근 시 동시성 제어 필수
    # - 현재 구현은 단일 스레드 환경 가정

    async def start_monitoring(self) -> None:
        """
        비동기 모니터링 시작 (스텁)

        실제 구현 시:
        - Celery Beat 태스크 등록
        - WebSocket 연결 시작
        - 모니터링 루프 시작

        Thread Safety:
        - 프로덕션에서는 threading.Lock 추가 권장
        """
        logger.info("Monitoring started (stub implementation)")
        # TODO: Celery Beat 연동 또는 asyncio.create_task()로 백그라운드 실행

    async def stop_monitoring(self) -> None:
        """
        비동기 모니터링 중지 (스텁)

        실제 구현 시:
        - Celery Beat 태스크 취소
        - WebSocket 연결 종료
        - 모니터링 루프 중지

        Thread Safety:
        - 프로덕션에서는 threading.Lock 추가 권장
        """
        logger.info("Monitoring stopped (stub implementation)")
        # TODO: 백그라운드 태스크 취소 로직 추가
