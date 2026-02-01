"""
JWT Authentication Middleware

BaseHTTPMiddleware를 상속하여 모든 요청에 대해 JWT 검증 수행
"""

from typing import List
from fastapi import Request, status
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.types import ASGIApp

from src.core.security import decode_token


class JWTAuthMiddleware(BaseHTTPMiddleware):
    """
    JWT 인증 미들웨어

    모든 요청에 대해 JWT 토큰 검증 수행
    예외 경로는 토큰 검증을 건너뜀
    """

    def __init__(self, app: ASGIApp, excluded_paths: List[str] = None):
        """
        미들웨어 초기화

        Args:
            app: ASGI 애플리케이션
            excluded_paths: JWT 검증을 건너뛸 경로 리스트
        """
        super().__init__(app)
        self.excluded_paths = excluded_paths or []

    async def dispatch(self, request: Request, call_next):
        """
        요청 처리 전 JWT 검증

        Args:
            request: FastAPI Request 객체
            call_next: 다음 미들웨어/핸들러 호출 함수

        Returns:
            Response: 정상 응답 또는 401 Unauthorized
        """
        # 예외 경로 확인
        if self._is_excluded_path(request.url.path):
            return await call_next(request)

        # Authorization 헤더 확인
        auth_header = request.headers.get("Authorization")

        if not auth_header:
            return JSONResponse(
                status_code=status.HTTP_401_UNAUTHORIZED,
                content={"detail": "Authorization header missing"},
                headers={"WWW-Authenticate": "Bearer"},
            )

        # Bearer 토큰 추출
        try:
            scheme, token = auth_header.split()
            if scheme.lower() != "bearer":
                raise ValueError("Invalid authentication scheme")
        except ValueError:
            return JSONResponse(
                status_code=status.HTTP_401_UNAUTHORIZED,
                content={"detail": "Invalid Authorization header format"},
                headers={"WWW-Authenticate": "Bearer"},
            )

        # JWT 토큰 검증
        try:
            payload = decode_token(token)

            # temp_2fa 토큰은 일반 API 접근 불가
            if payload.get("type") == "temp_2fa":
                return JSONResponse(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    content={"detail": "Temporary token cannot be used for API access"},
                    headers={"WWW-Authenticate": "Bearer"},
                )

            # 토큰 검증 성공 - request.state에 사용자 정보 저장
            request.state.user_id = int(payload.get("sub"))
            request.state.token_payload = payload

        except Exception as e:
            return JSONResponse(
                status_code=status.HTTP_401_UNAUTHORIZED,
                content={"detail": f"Invalid token: {str(e)}"},
                headers={"WWW-Authenticate": "Bearer"},
            )

        # 다음 미들웨어/핸들러로 전달
        response = await call_next(request)
        return response

    def _is_excluded_path(self, path: str) -> bool:
        """
        경로가 예외 목록에 포함되는지 확인

        Args:
            path: 요청 경로

        Returns:
            bool: 예외 경로 여부
        """
        # 정확한 경로 매칭
        if path in self.excluded_paths:
            return True

        # 와일드카드 매칭 (예: /api/v1/auth/*)
        for excluded in self.excluded_paths:
            if excluded.endswith("/*"):
                prefix = excluded[:-2]
                if path.startswith(prefix):
                    return True

        return False
