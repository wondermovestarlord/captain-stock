"""
Celery Worker Tests

Celery 태스크 실행 및 성능 테스트
"""

import pytest
from unittest.mock import patch, MagicMock


class TestCeleryConfiguration:
    """Celery 설정 테스트"""

    def test_celery_app_exists(self):
        """Celery 앱 존재 확인"""
        from src.core.celery_app import celery_app

        assert celery_app is not None
        assert celery_app.main == "trading_system"

    def test_celery_broker_configured(self):
        """Redis 브로커 설정 확인"""
        from src.core.celery_app import celery_app

        assert "redis://" in celery_app.conf.broker_url

    def test_celery_backend_configured(self):
        """결과 백엔드 설정 확인"""
        from src.core.celery_app import celery_app

        assert "redis://" in celery_app.conf.result_backend

    def test_task_queues_configured(self):
        """우선순위 큐 설정 확인"""
        from src.core.celery_app import celery_app

        queue_names = [q.name for q in celery_app.conf.task_queues]

        assert "realtime" in queue_names
        assert "indicators" in queue_names
        assert "ai" in queue_names
        assert "default" in queue_names


class TestCeleryTasks:
    """Celery 태스크 테스트"""

    def test_health_check_task(self):
        """헬스체크 태스크 테스트"""
        from src.workers.tasks import health_check

        result = health_check.apply()
        assert result.get(timeout=5) == {"status": "healthy"}

    def test_task_priority_routing(self):
        """태스크 우선순위 라우팅 확인"""
        from src.core.celery_app import celery_app

        routes = celery_app.conf.task_routes

        # 실시간 데이터 수집 → realtime 큐
        assert "src.workers.tasks.collect_realtime_*" in str(routes) or \
               any("realtime" in str(v) for v in routes.values())


class TestCeleryBeat:
    """Celery Beat 스케줄러 테스트"""

    def test_beat_schedule_exists(self):
        """스케줄 설정 존재 확인"""
        from src.core.celery_app import celery_app

        assert celery_app.conf.beat_schedule is not None
        assert len(celery_app.conf.beat_schedule) > 0

    def test_scheduled_tasks_defined(self):
        """주기적 태스크 정의 확인"""
        from src.core.celery_app import celery_app

        schedule = celery_app.conf.beat_schedule

        # 시장 데이터 수집 스케줄 존재
        task_names = [v.get('task', '') for v in schedule.values()]
        assert any('collect' in name or 'sync' in name for name in task_names)


class TestTaskExecution:
    """태스크 실행 성능 테스트"""

    def test_task_execution_time(self):
        """태스크 5초 이내 완료 테스트"""
        import time
        from src.workers.tasks import health_check

        start = time.time()
        result = health_check.apply()
        result.get(timeout=5)
        elapsed = time.time() - start

        assert elapsed < 5.0, f"Task took {elapsed:.2f}s, expected < 5s"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
