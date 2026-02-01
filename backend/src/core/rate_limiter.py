"""
Rate Limiter Configuration

slowapi를 사용한 API 요청 제한 설정
"""

from slowapi import Limiter
from slowapi.util import get_remote_address


def get_limiter() -> Limiter:
    """
    Rate Limiter 인스턴스 생성

    기본 설정:
    - 클라이언트 IP 기반 제한
    - 기본값: 100 requests/minute

    Returns:
        Limiter: slowapi Limiter 인스턴스
    """
    return Limiter(
        key_func=get_remote_address,
        default_limits=["100/minute"],
        storage_uri="memory://",  # 프로덕션에서는 Redis 사용 권장
        strategy="fixed-window",
    )


# 글로벌 Limiter 인스턴스
limiter = get_limiter()


# 엔드포인트별 커스텀 제한 설정
RATE_LIMIT_CONFIG = {
    # 인증 엔드포인트 (보안상 엄격한 제한)
    "auth_login": "5/minute",
    "auth_register": "3/minute",
    "auth_2fa_verify": "10/minute",

    # 일반 조회 API (높은 제한)
    "market_data": "100/minute",
    "portfolio_get": "100/minute",

    # 주문 실행 API (중간 제한)
    "order_create": "30/minute",
    "order_cancel": "30/minute",

    # 시그널 조회 (중간 제한)
    "signals_list": "50/minute",
}


def get_rate_limit(endpoint_name: str) -> str:
    """
    엔드포인트별 Rate Limit 값 반환

    Args:
        endpoint_name: 엔드포인트 식별자

    Returns:
        str: Rate limit 문자열 (예: "100/minute")
    """
    return RATE_LIMIT_CONFIG.get(endpoint_name, "100/minute")
