/**
 * Sentry Client Configuration
 *
 * 브라우저에서 실행되는 클라이언트 사이드 에러 트래킹 설정
 */

import * as Sentry from "@sentry/nextjs";

Sentry.init({
  // Sentry DSN (환경 변수에서 로드)
  dsn: process.env.NEXT_PUBLIC_SENTRY_DSN,

  // 환경 설정
  environment: process.env.NEXT_PUBLIC_ENVIRONMENT || "development",

  // 릴리스 버전
  release: `trading-frontend@${process.env.NEXT_PUBLIC_APP_VERSION || "1.0.0"}`,

  // 트레이스 샘플링 비율
  // 프로덕션: 0.1 (10%), 개발: 1.0 (100%)
  tracesSampleRate: process.env.NODE_ENV === "production" ? 0.1 : 1.0,

  // 리플레이 샘플링 (세션 녹화)
  // 에러 발생 시: 100%, 일반 세션: 10%
  replaysSessionSampleRate: 0.1,
  replaysOnErrorSampleRate: 1.0,

  // 통합 설정
  integrations: [
    // 브라우저 트레이싱
    Sentry.browserTracingIntegration({
      // 페이지 로드 추적
      enableInp: true,
    }),

    // 세션 리플레이 (에러 디버깅용)
    Sentry.replayIntegration({
      // 개인정보 마스킹
      maskAllText: false,
      blockAllMedia: false,
    }),
  ],

  // 에러 필터링
  beforeSend(event, hint) {
    // 개발 환경에서는 콘솔에 출력하고 전송하지 않음
    if (process.env.NODE_ENV === "development") {
      console.error("Sentry would send:", event);
      return null;
    }

    // 네트워크 에러 무시 (일시적인 연결 문제)
    if (event.exception?.values?.[0]?.type === "NetworkError") {
      return null;
    }

    // ResizeObserver 에러 무시 (무해한 에러)
    const message = event.exception?.values?.[0]?.value || "";
    if (message.includes("ResizeObserver")) {
      return null;
    }

    return event;
  },

  // 민감한 데이터 마스킹
  beforeBreadcrumb(breadcrumb, hint) {
    // 비밀번호 필드 마스킹
    if (breadcrumb.category === "ui.input") {
      const target = hint?.event?.target as HTMLInputElement | undefined;
      if (target?.type === "password") {
        breadcrumb.message = "[password input]";
      }
    }

    return breadcrumb;
  },

  // 디버그 모드 (개발 환경에서만)
  debug: process.env.NODE_ENV === "development",
});
