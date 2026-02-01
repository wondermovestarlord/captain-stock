/**
 * Sentry Server Configuration
 *
 * 서버 사이드 렌더링(SSR) 에러 트래킹 설정
 */

import * as Sentry from "@sentry/nextjs";

Sentry.init({
  // Sentry DSN
  dsn: process.env.SENTRY_DSN,

  // 환경 설정
  environment: process.env.ENVIRONMENT || "development",

  // 릴리스 버전
  release: `trading-frontend@${process.env.APP_VERSION || "1.0.0"}`,

  // 트레이스 샘플링
  tracesSampleRate: process.env.NODE_ENV === "production" ? 0.1 : 1.0,

  // 디버그 모드
  debug: process.env.NODE_ENV === "development",
});
