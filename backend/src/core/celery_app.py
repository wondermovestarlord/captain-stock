"""
Celery Application Configuration

분산 태스크 큐 설정 및 우선순위 큐 구성
"""

from celery import Celery
from kombu import Queue, Exchange
from datetime import timedelta

from src.core.config import settings


# Exchange 정의
default_exchange = Exchange("default", type="direct")
realtime_exchange = Exchange("realtime", type="direct")
indicators_exchange = Exchange("indicators", type="direct")
ai_exchange = Exchange("ai", type="direct")


def create_celery_app() -> Celery:
    """
    Celery 애플리케이션 생성

    Returns:
        Celery: 설정된 Celery 인스턴스
    """
    app = Celery(
        "trading_system",
        broker=settings.REDIS_URL,
        backend=settings.REDIS_URL,
        include=[
            "src.workers.tasks",
            "src.workers.data_collection",
            "src.workers.indicators",
            "src.workers.signals",
        ],
    )

    # Celery 기본 설정
    app.conf.update(
        # 브로커 설정
        broker_url=settings.REDIS_URL,
        result_backend=settings.REDIS_URL,
        broker_connection_retry_on_startup=True,

        # 직렬화 설정
        task_serializer="json",
        accept_content=["json"],
        result_serializer="json",

        # 시간대 설정
        timezone="Asia/Seoul",
        enable_utc=True,

        # 태스크 설정
        task_track_started=True,
        task_time_limit=300,  # 5분 최대 실행 시간
        task_soft_time_limit=240,  # 4분 경고
        task_acks_late=True,  # 태스크 완료 후 ACK

        # 워커 설정
        worker_prefetch_multiplier=4,
        worker_concurrency=4,
        worker_max_tasks_per_child=1000,

        # 결과 설정
        result_expires=3600,  # 1시간 후 결과 만료

        # 우선순위 큐 설정
        task_queues=(
            Queue(
                "realtime",
                realtime_exchange,
                routing_key="realtime",
                queue_arguments={"x-max-priority": 10}
            ),
            Queue(
                "indicators",
                indicators_exchange,
                routing_key="indicators",
                queue_arguments={"x-max-priority": 5}
            ),
            Queue(
                "ai",
                ai_exchange,
                routing_key="ai",
                queue_arguments={"x-max-priority": 3}
            ),
            Queue(
                "default",
                default_exchange,
                routing_key="default",
                queue_arguments={"x-max-priority": 1}
            ),
        ),

        # 태스크 라우팅
        task_routes={
            "src.workers.data_collection.*": {"queue": "realtime"},
            "src.workers.tasks.collect_realtime_*": {"queue": "realtime"},
            "src.workers.indicators.*": {"queue": "indicators"},
            "src.workers.signals.*": {"queue": "ai"},
            "*": {"queue": "default"},
        },

        # 기본 큐
        task_default_queue="default",
        task_default_exchange="default",
        task_default_routing_key="default",

        # Beat 스케줄러 설정
        beat_schedule={
            "sync-krx-daily": {
                "task": "src.workers.data_collection.sync_krx_daily",
                "schedule": timedelta(minutes=30),
                "options": {"queue": "realtime"},
            },
            "sync-us-market": {
                "task": "src.workers.data_collection.sync_us_market",
                "schedule": timedelta(minutes=30),
                "options": {"queue": "realtime"},
            },
            "calculate-indicators": {
                "task": "src.workers.indicators.calculate_all_indicators",
                "schedule": timedelta(minutes=5),
                "options": {"queue": "indicators"},
            },
            "generate-signals": {
                "task": "src.workers.signals.generate_trading_signals",
                "schedule": timedelta(minutes=1),
                "options": {"queue": "ai"},
            },
            "health-check": {
                "task": "src.workers.tasks.health_check",
                "schedule": timedelta(seconds=30),
                "options": {"queue": "default"},
            },
        },
    )

    return app


# Celery 앱 인스턴스 (싱글톤)
celery_app = create_celery_app()
