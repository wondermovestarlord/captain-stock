"""
Monitoring and Observability Module

Prometheus 메트릭 및 Sentry 에러 트래킹 설정
"""

import time
from typing import Callable
from functools import wraps

from fastapi import FastAPI, Request, Response
from prometheus_client import (
    Counter,
    Histogram,
    Gauge,
    Info,
    generate_latest,
    CONTENT_TYPE_LATEST,
    CollectorRegistry,
    multiprocess,
    REGISTRY,
)
import sentry_sdk
from sentry_sdk.integrations.fastapi import FastApiIntegration
from sentry_sdk.integrations.sqlalchemy import SqlalchemyIntegration
from sentry_sdk.integrations.redis import RedisIntegration
from sentry_sdk.integrations.celery import CeleryIntegration

from src.core.config import settings


# Prometheus 메트릭 정의
# HTTP 요청 카운터
HTTP_REQUESTS_TOTAL = Counter(
    "http_requests_total",
    "Total HTTP requests",
    ["method", "endpoint", "status"],
)

# HTTP 요청 지속 시간 히스토그램
HTTP_REQUEST_DURATION_SECONDS = Histogram(
    "http_request_duration_seconds",
    "HTTP request latency in seconds",
    ["method", "endpoint"],
    buckets=(0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1.0, 2.5, 5.0, 10.0),
)

# 활성 요청 게이지
HTTP_REQUESTS_IN_PROGRESS = Gauge(
    "http_requests_in_progress",
    "Number of HTTP requests currently in progress",
    ["method", "endpoint"],
)

# 데이터베이스 연결 풀 게이지
DB_CONNECTIONS_ACTIVE = Gauge(
    "db_connections_active",
    "Number of active database connections",
)

DB_CONNECTIONS_IDLE = Gauge(
    "db_connections_idle",
    "Number of idle database connections",
)

# Redis 연결 상태
REDIS_CONNECTED = Gauge(
    "redis_connected",
    "Redis connection status (1=connected, 0=disconnected)",
)

# 주문 처리 메트릭
ORDERS_TOTAL = Counter(
    "orders_total",
    "Total number of orders processed",
    ["market", "side", "status"],
)

ORDER_PROCESSING_TIME = Histogram(
    "order_processing_seconds",
    "Order processing time in seconds",
    ["market", "side"],
    buckets=(0.01, 0.05, 0.1, 0.25, 0.5, 1.0, 2.5),
)

# 시그널 생성 메트릭
SIGNALS_GENERATED = Counter(
    "signals_generated_total",
    "Total number of trading signals generated",
    ["signal_type", "strategy"],
)

# 앱 정보
APP_INFO = Info(
    "trading_app",
    "Trading application information",
)


def init_sentry() -> None:
    """
    Sentry 에러 트래킹 초기화

    프로덕션 환경에서만 활성화됩니다.
    """
    if not settings.SENTRY_DSN:
        return

    sentry_sdk.init(
        dsn=settings.SENTRY_DSN,
        environment=settings.ENVIRONMENT,
        release=f"trading-api@{settings.APP_VERSION}",

        # 트레이스 샘플링 비율 (프로덕션: 0.1, 개발: 1.0)
        traces_sample_rate=0.1 if settings.ENVIRONMENT == "production" else 1.0,

        # 프로필링 샘플링 (프로덕션에서만)
        profiles_sample_rate=0.1 if settings.ENVIRONMENT == "production" else 0.0,

        # 통합 설정
        integrations=[
            FastApiIntegration(transaction_style="endpoint"),
            SqlalchemyIntegration(),
            RedisIntegration(),
            CeleryIntegration(),
        ],

        # 민감한 데이터 필터링
        send_default_pii=False,

        # 에러 필터링 (특정 예외 무시)
        before_send=filter_sentry_events,

        # 디버그 모드 (개발 환경에서만)
        debug=settings.DEBUG,
    )


def filter_sentry_events(event, hint) -> dict | None:
    """
    Sentry 이벤트 필터링

    불필요한 에러 이벤트를 필터링합니다.

    Args:
        event: Sentry 이벤트
        hint: 이벤트 힌트

    Returns:
        dict | None: 필터링된 이벤트 또는 None (무시)
    """
    # 특정 예외 무시
    if "exc_info" in hint:
        exc_type, exc_value, tb = hint["exc_info"]

        # 404 에러 무시
        if hasattr(exc_value, "status_code") and exc_value.status_code == 404:
            return None

        # 인증 실패 무시 (401)
        if hasattr(exc_value, "status_code") and exc_value.status_code == 401:
            return None

        # Rate limit 초과 무시 (429)
        if hasattr(exc_value, "status_code") and exc_value.status_code == 429:
            return None

    return event


async def prometheus_metrics_endpoint(request: Request) -> Response:
    """
    Prometheus 메트릭 엔드포인트

    /metrics 경로에서 Prometheus 형식의 메트릭을 반환합니다.

    Args:
        request: FastAPI Request 객체

    Returns:
        Response: Prometheus 형식 메트릭
    """
    # 멀티프로세스 환경 지원
    if "prometheus_multiproc_dir" in settings.model_dump():
        registry = CollectorRegistry()
        multiprocess.MultiProcessCollector(registry)
        metrics = generate_latest(registry)
    else:
        metrics = generate_latest(REGISTRY)

    return Response(
        content=metrics,
        media_type=CONTENT_TYPE_LATEST,
    )


class PrometheusMiddleware:
    """
    Prometheus 메트릭 수집 미들웨어

    모든 HTTP 요청에 대한 메트릭을 수집합니다.
    """

    def __init__(self, app: FastAPI):
        """
        미들웨어 초기화

        Args:
            app: FastAPI 애플리케이션
        """
        self.app = app

    async def __call__(self, scope, receive, send) -> None:
        """
        ASGI 미들웨어 호출

        Args:
            scope: ASGI scope
            receive: ASGI receive
            send: ASGI send
        """
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        request = Request(scope, receive, send)
        method = request.method
        endpoint = self._get_endpoint_label(request)

        # 활성 요청 증가
        HTTP_REQUESTS_IN_PROGRESS.labels(method=method, endpoint=endpoint).inc()

        start_time = time.perf_counter()
        status_code = 500  # 기본값

        async def send_wrapper(message):
            nonlocal status_code
            if message["type"] == "http.response.start":
                status_code = message["status"]
            await send(message)

        try:
            await self.app(scope, receive, send_wrapper)
        finally:
            # 요청 지속 시간 기록
            duration = time.perf_counter() - start_time
            HTTP_REQUEST_DURATION_SECONDS.labels(
                method=method,
                endpoint=endpoint,
            ).observe(duration)

            # 요청 카운터 증가
            HTTP_REQUESTS_TOTAL.labels(
                method=method,
                endpoint=endpoint,
                status=str(status_code),
            ).inc()

            # 활성 요청 감소
            HTTP_REQUESTS_IN_PROGRESS.labels(method=method, endpoint=endpoint).dec()

    def _get_endpoint_label(self, request: Request) -> str:
        """
        엔드포인트 레이블 생성

        경로 파라미터를 템플릿으로 대체하여 카디널리티를 낮춥니다.

        Args:
            request: FastAPI Request 객체

        Returns:
            str: 정규화된 엔드포인트 레이블
        """
        path = request.url.path

        # 경로 파라미터 정규화
        # /api/v1/orders/123 -> /api/v1/orders/{id}
        parts = path.split("/")
        normalized = []

        for part in parts:
            if part.isdigit():
                normalized.append("{id}")
            elif self._is_uuid(part):
                normalized.append("{uuid}")
            else:
                normalized.append(part)

        return "/".join(normalized)

    @staticmethod
    def _is_uuid(value: str) -> bool:
        """UUID 형식 확인"""
        import re
        uuid_pattern = re.compile(
            r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$",
            re.IGNORECASE,
        )
        return bool(uuid_pattern.match(value))


def setup_monitoring(app: FastAPI) -> None:
    """
    모니터링 설정 초기화

    Prometheus 메트릭 및 Sentry 에러 트래킹을 설정합니다.

    Args:
        app: FastAPI 애플리케이션
    """
    # 앱 정보 설정
    APP_INFO.info({
        "version": settings.APP_VERSION,
        "environment": settings.ENVIRONMENT,
        "name": settings.APP_NAME,
    })

    # Sentry 초기화
    init_sentry()

    # Prometheus 미들웨어 추가
    app.add_middleware(PrometheusMiddleware)

    # 메트릭 엔드포인트 등록
    app.add_route("/metrics", prometheus_metrics_endpoint, methods=["GET"])


def track_order(market: str, side: str, status: str) -> None:
    """
    주문 메트릭 기록

    Args:
        market: 시장 (KRX, NYSE, CRYPTO)
        side: 주문 방향 (BUY, SELL)
        status: 주문 상태 (FILLED, CANCELLED, REJECTED)
    """
    ORDERS_TOTAL.labels(market=market, side=side, status=status).inc()


def track_signal(signal_type: str, strategy: str) -> None:
    """
    시그널 생성 메트릭 기록

    Args:
        signal_type: 시그널 유형 (BUY, SELL, HOLD)
        strategy: 전략 이름
    """
    SIGNALS_GENERATED.labels(signal_type=signal_type, strategy=strategy).inc()


def timed_operation(operation_name: str) -> Callable:
    """
    작업 시간 측정 데코레이터

    Args:
        operation_name: 작업 이름

    Returns:
        Callable: 데코레이터 함수
    """
    histogram = Histogram(
        f"{operation_name}_duration_seconds",
        f"Duration of {operation_name} operation",
    )

    def decorator(func: Callable) -> Callable:
        @wraps(func)
        async def wrapper(*args, **kwargs):
            start = time.perf_counter()
            try:
                return await func(*args, **kwargs)
            finally:
                duration = time.perf_counter() - start
                histogram.observe(duration)

        return wrapper

    return decorator
