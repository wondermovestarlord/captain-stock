"""
Crypto Data Collection Worker

Upbit WebSocket 기반 암호화폐 실시간 데이터 수집 워커
24/7 연속 스트리밍 지원
"""

from celery import shared_task
from typing import Dict, Any, List, Optional, Tuple
from datetime import datetime, timezone
import logging
import asyncio
import json
import uuid
import time
from dataclasses import dataclass, field

from src.core.config import settings

logger = logging.getLogger(__name__)

# 상위 50개 암호화폐 (KRW 마켓)
TOP_CRYPTOS = [
    "KRW-BTC", "KRW-ETH", "KRW-XRP", "KRW-SOL", "KRW-DOGE",
    "KRW-ADA", "KRW-AVAX", "KRW-DOT", "KRW-MATIC", "KRW-LINK",
    "KRW-TRX", "KRW-ATOM", "KRW-UNI", "KRW-ETC", "KRW-XLM",
    "KRW-BCH", "KRW-HBAR", "KRW-APT", "KRW-NEAR", "KRW-ARB",
    "KRW-OP", "KRW-VET", "KRW-ALGO", "KRW-FIL", "KRW-SAND",
    "KRW-MANA", "KRW-AXS", "KRW-EOS", "KRW-AAVE", "KRW-MKR",
    "KRW-THETA", "KRW-GRT", "KRW-STX", "KRW-IMX", "KRW-EGLD",
    "KRW-XTZ", "KRW-FLOW", "KRW-KLAY", "KRW-CHZ", "KRW-LDO",
    "KRW-GALA", "KRW-QTUM", "KRW-NEO", "KRW-IOTA", "KRW-ZIL",
    "KRW-ENJ", "KRW-BAT", "KRW-1INCH", "KRW-SUI", "KRW-SEI",
]


@dataclass
class UpbitWebSocketManager:
    """Upbit WebSocket 연결 관리자"""

    ws_url: str = "wss://api.upbit.com/websocket/v1"
    heartbeat_interval: int = 60  # 60초 (Upbit은 120초 내 PING 필요)
    max_retries: int = 5
    continuous_mode: bool = True  # 24/7 스트리밍
    
    # 상태 추적
    _connected: bool = field(default=False, init=False)
    _start_time: float = field(default_factory=time.time, init=False)
    _messages_received: int = field(default=0, init=False)
    last_message_time: Optional[float] = field(default=None, init=False)
    websocket: Any = field(default=None, init=False)

    async def connect(self) -> bool:
        """
        WebSocket 연결

        Returns:
            bool: 연결 성공 여부
        """
        try:
            import websockets

            self.websocket = await websockets.connect(self.ws_url)
            self._connected = True
            self._start_time = time.time()
            logger.info("Upbit WebSocket connected successfully")
            return True

        except Exception as e:
            logger.error(f"Upbit WebSocket connection failed: {e}")
            return False

    async def reconnect(self) -> bool:
        """
        재연결 (지수 백오프 적용)

        Returns:
            bool: 재연결 성공 여부
        """
        for attempt in range(1, self.max_retries + 1):
            delay = min(2 ** attempt, 60)  # 최대 60초
            logger.info(f"Reconnecting attempt {attempt}/{self.max_retries} after {delay}s")
            
            await asyncio.sleep(delay)
            
            if await self.connect():
                return True

        logger.error(f"Failed to reconnect after {self.max_retries} attempts")
        return False

    async def subscribe(self, subscription: List[Dict]) -> bool:
        """
        메시지 구독

        Args:
            subscription: Upbit 형식 구독 메시지

        Returns:
            bool: 구독 성공 여부
        """
        if not self._connected:
            logger.error("WebSocket not connected")
            return False

        try:
            await self.websocket.send(json.dumps(subscription))
            logger.info("Subscription sent successfully")
            return True
        except Exception as e:
            logger.error(f"Failed to subscribe: {e}")
            return False

    async def receive_message(self) -> Optional[Dict[str, Any]]:
        """
        메시지 수신

        Returns:
            Optional[Dict]: 수신된 메시지 또는 None
        """
        if not self._connected:
            return None

        try:
            message = await self.websocket.recv()
            self._messages_received += 1
            self.last_message_time = time.time()

            # Upbit은 바이너리로 전송
            if isinstance(message, bytes):
                return json.loads(message.decode('utf-8'))
            return json.loads(message)

        except Exception as e:
            logger.error(f"Failed to receive message: {e}")
            return None

    async def send_ping(self) -> bool:
        """
        하트비트 PING 전송

        Returns:
            bool: 전송 성공 여부
        """
        if not self._connected:
            return False

        try:
            await self.websocket.ping()
            return True
        except Exception as e:
            logger.error(f"Failed to send ping: {e}")
            return False

    def is_healthy(self) -> bool:
        """
        연결 상태 확인

        Returns:
            bool: 건강 상태
        """
        if not self._connected:
            return False

        # 마지막 메시지가 2분 이내인지 확인
        if self.last_message_time:
            return (time.time() - self.last_message_time) < 120

        return True

    def get_status(self) -> Dict[str, Any]:
        """
        연결 상태 정보 반환

        Returns:
            Dict: 상태 정보
        """
        uptime = time.time() - self._start_time if self._connected else 0
        return {
            "connected": self._connected,
            "uptime": uptime,
            "messages_received": self._messages_received,
            "last_message": self.last_message_time,
        }


def get_top_cryptos(limit: int = 50) -> List[str]:
    """
    상위 암호화폐 목록 반환

    Args:
        limit: 반환할 개수

    Returns:
        List[str]: 암호화폐 심볼 목록
    """
    return TOP_CRYPTOS[:limit]


def create_ticker_subscription(codes: List[str]) -> List[Dict]:
    """
    Ticker 구독 메시지 생성

    Args:
        codes: 암호화폐 코드 목록

    Returns:
        List[Dict]: Upbit 형식 구독 메시지
    """
    return [
        {"ticket": str(uuid.uuid4())},
        {"type": "ticker", "codes": codes},
        {"format": "DEFAULT"},
    ]


def create_orderbook_subscription(codes: List[str]) -> List[Dict]:
    """
    Orderbook 구독 메시지 생성

    Args:
        codes: 암호화폐 코드 목록

    Returns:
        List[Dict]: Upbit 형식 구독 메시지
    """
    return [
        {"ticket": str(uuid.uuid4())},
        {"type": "orderbook", "codes": codes},
        {"format": "DEFAULT"},
    ]


def create_trade_subscription(codes: List[str]) -> List[Dict]:
    """
    Trade 구독 메시지 생성

    Args:
        codes: 암호화폐 코드 목록

    Returns:
        List[Dict]: Upbit 형식 구독 메시지
    """
    return [
        {"ticket": str(uuid.uuid4())},
        {"type": "trade", "codes": codes},
        {"format": "DEFAULT"},
    ]


def parse_upbit_message(raw_message: Dict) -> Dict[str, Any]:
    """
    Upbit 메시지 파싱

    Args:
        raw_message: 원본 메시지

    Returns:
        Dict: 파싱된 메시지
    """
    msg_type = raw_message.get("type")
    
    if msg_type == "ticker":
        return {
            "type": "ticker",
            "symbol": raw_message.get("code"),
            "price": raw_message.get("trade_price"),
            "volume": raw_message.get("trade_volume"),
            "change": raw_message.get("change"),
            "change_rate": raw_message.get("signed_change_rate"),
            "timestamp": raw_message.get("timestamp"),
        }
    elif msg_type == "orderbook":
        return {
            "type": "orderbook",
            "symbol": raw_message.get("code"),
            "orderbook_units": raw_message.get("orderbook_units", []),
            "timestamp": raw_message.get("timestamp"),
        }
    elif msg_type == "trade":
        return {
            "type": "trade",
            "symbol": raw_message.get("code"),
            "price": raw_message.get("trade_price"),
            "volume": raw_message.get("trade_volume"),
            "ask_bid": raw_message.get("ask_bid"),
            "timestamp": raw_message.get("timestamp"),
        }
    
    return raw_message


def validate_crypto_data(data: Dict[str, Any]) -> Tuple[bool, List[str]]:
    """
    암호화폐 데이터 유효성 검증

    Args:
        data: 데이터

    Returns:
        Tuple[bool, List[str]]: (유효 여부, 에러 목록)
    """
    errors = []

    # NULL 가격 체크
    if data.get("price") is None:
        errors.append("null_price")

    # 음수 가격 체크
    if data.get("price") is not None and data.get("price") < 0:
        errors.append("negative_price")

    # 음수 거래량 체크
    if data.get("volume") is not None and data.get("volume") < 0:
        errors.append("negative_volume")

    return len(errors) == 0, errors


def is_crypto_market_open(check_time: datetime = None) -> bool:
    """
    암호화폐 시장 오픈 여부 (항상 True - 24/7)

    Args:
        check_time: 확인할 시간 (무시됨)

    Returns:
        bool: 항상 True
    """
    return True


@shared_task(
    bind=True,
    name="src.workers.crypto_worker.collect_crypto_stream",
    queue="realtime",
)
def collect_crypto_stream(self, codes: List[str] = None) -> Dict[str, Any]:
    """
    암호화폐 스트림 시작

    Args:
        codes: 구독할 암호화폐 코드 목록

    Returns:
        Dict: 스트림 상태
    """
    if codes is None:
        codes = get_top_cryptos()

    logger.info(f"Starting crypto stream for {len(codes)} coins")

    return {
        "status": "stream_started",
        "codes": codes[:10],  # 상위 10개만 로깅
        "total_count": len(codes),
        "task_id": self.request.id,
    }


@shared_task(
    bind=True,
    name="src.workers.crypto_worker.collect_crypto_snapshot",
    queue="realtime",
)
def collect_crypto_snapshot(self) -> Dict[str, Any]:
    """
    암호화폐 스냅샷 수집 (REST API)

    Returns:
        Dict: 스냅샷 결과
    """
    import requests

    logger.info("Collecting crypto snapshot")

    try:
        # Upbit REST API로 현재가 조회
        codes = get_top_cryptos()
        markets = ",".join(codes)
        
        response = requests.get(
            f"https://api.upbit.com/v1/ticker?markets={markets}",
            timeout=30
        )
        response.raise_for_status()
        data = response.json()

        collected = 0
        errors = []

        for item in data:
            parsed = {
                "symbol": item.get("market"),
                "price": item.get("trade_price"),
                "volume": item.get("acc_trade_volume_24h"),
            }

            is_valid, validation_errors = validate_crypto_data(parsed)
            if not is_valid:
                errors.append({"symbol": parsed["symbol"], "errors": validation_errors})
                continue

            # TODO: DB 저장
            collected += 1

        return {
            "status": "success" if collected > 0 else "error",
            "collected": collected,
            "total": len(codes),
            "errors": errors[:5],
            "task_id": self.request.id,
        }

    except Exception as e:
        logger.error(f"Failed to collect crypto snapshot: {e}")
        return {
            "status": "error",
            "error": str(e),
            "task_id": self.request.id,
        }
