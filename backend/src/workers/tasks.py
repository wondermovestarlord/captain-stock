"""
Core Celery Tasks

공통 태스크 및 유틸리티 태스크
"""

from celery import shared_task
from typing import Dict, Any
import logging

logger = logging.getLogger(__name__)


@shared_task(bind=True, name="src.workers.tasks.health_check")
def health_check(self) -> Dict[str, str]:
    """
    워커 헬스체크 태스크

    Returns:
        Dict: 상태 정보
    """
    return {"status": "healthy"}


@shared_task(bind=True, name="src.workers.tasks.echo")
def echo(self, message: str) -> Dict[str, Any]:
    """
    에코 태스크 (테스트용)

    Args:
        message: 에코할 메시지

    Returns:
        Dict: 에코 결과
    """
    return {"message": message, "task_id": self.request.id}


@shared_task(
    bind=True,
    name="src.workers.tasks.collect_realtime_placeholder",
    queue="realtime"
)
def collect_realtime_placeholder(self) -> Dict[str, str]:
    """
    실시간 데이터 수집 플레이스홀더

    실제 구현은 data_collection 모듈에서 담당

    Returns:
        Dict: 수집 결과
    """
    logger.info("Realtime collection placeholder executed")
    return {"status": "placeholder", "queue": "realtime"}
