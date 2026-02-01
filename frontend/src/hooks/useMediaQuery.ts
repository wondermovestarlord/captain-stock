"use client";

/**
 * useMediaQuery 훅
 *
 * 미디어 쿼리 상태를 추적하는 React 훅
 */

import { useState, useEffect, useCallback } from "react";
import {
  type Breakpoint,
  getMediaQuery,
  getCurrentBreakpoint,
  isMobile as checkIsMobile,
  isTablet as checkIsTablet,
  isDesktop as checkIsDesktop,
} from "@/lib/responsive-utils";

/**
 * Throttle 유틸리티 함수
 *
 * @param fn - 실행할 함수
 * @param delay - 지연 시간 (ms)
 * @returns Throttled 함수
 */
function throttle<T extends (...args: any[]) => void>(
  fn: T,
  delay: number
): (...args: Parameters<T>) => void {
  let lastCall = 0;
  let timeout: NodeJS.Timeout | null = null;

  return (...args: Parameters<T>) => {
    const now = Date.now();

    if (now - lastCall >= delay) {
      lastCall = now;
      fn(...args);
    } else {
      if (timeout) clearTimeout(timeout);
      timeout = setTimeout(() => {
        lastCall = Date.now();
        fn(...args);
      }, delay);
    }
  };
}

/**
 * 미디어 쿼리 상태를 추적하는 훅
 *
 * @param query - 미디어 쿼리 문자열
 * @returns 미디어 쿼리 매칭 여부
 *
 * @example
 * ```tsx
 * const isWide = useMediaQuery('(min-width: 768px)');
 * ```
 */
export function useMediaQuery(query: string): boolean {
  // SSR 안전성: 초기값을 undefined로 설정하여 hydration 에러 방지
  const [matches, setMatches] = useState<boolean | undefined>(undefined);

  useEffect(() => {
    const mediaQuery = window.matchMedia(query);
    setMatches(mediaQuery.matches);

    const handler = (event: MediaQueryListEvent) => {
      setMatches(event.matches);
    };

    mediaQuery.addEventListener("change", handler);
    return () => mediaQuery.removeEventListener("change", handler);
  }, [query]);

  // undefined를 false로 반환하여 타입 안전성 보장
  return matches ?? false;
}

/**
 * 브레이크포인트 이상 여부를 추적하는 훅
 *
 * @param breakpoint - 브레이크포인트
 * @returns 브레이크포인트 이상 여부
 *
 * @example
 * ```tsx
 * const isDesktop = useBreakpointUp('lg');
 * ```
 */
export function useBreakpointUp(breakpoint: Breakpoint): boolean {
  const query = getMediaQuery(breakpoint);
  return useMediaQuery(query);
}

/**
 * 현재 브레이크포인트를 추적하는 훅
 *
 * @returns 현재 브레이크포인트
 *
 * @example
 * ```tsx
 * const breakpoint = useBreakpoint();
 * // 'xs' | 'sm' | 'md' | 'lg' | 'xl' | '2xl'
 * ```
 */
export function useBreakpoint(): Breakpoint {
  // SSR 안전성: 초기값을 undefined로 설정
  const [breakpoint, setBreakpoint] = useState<Breakpoint | undefined>(undefined);

  useEffect(() => {
    const handleResize = () => {
      setBreakpoint(getCurrentBreakpoint());
    };

    // 초기 실행
    handleResize();

    // Throttle 적용 (100ms)
    const throttledResize = throttle(handleResize, 100);

    window.addEventListener("resize", throttledResize);
    return () => window.removeEventListener("resize", throttledResize);
  }, []);

  // undefined를 "lg"로 반환하여 타입 안전성 보장
  return breakpoint ?? "lg";
}

/**
 * 모바일 여부를 추적하는 훅
 *
 * @returns 모바일 여부
 *
 * @example
 * ```tsx
 * const isMobile = useIsMobile();
 * ```
 */
export function useIsMobile(): boolean {
  // SSR 안전성: 초기값을 undefined로 설정
  const [isMobile, setIsMobile] = useState<boolean | undefined>(undefined);

  useEffect(() => {
    const handleResize = () => {
      setIsMobile(checkIsMobile());
    };

    // 초기 실행
    handleResize();

    // Throttle 적용 (100ms)
    const throttledResize = throttle(handleResize, 100);

    window.addEventListener("resize", throttledResize);
    return () => window.removeEventListener("resize", throttledResize);
  }, []);

  // undefined를 false로 반환하여 타입 안전성 보장
  return isMobile ?? false;
}

/**
 * 태블릿 여부를 추적하는 훅
 *
 * @returns 태블릿 여부
 */
export function useIsTablet(): boolean {
  // SSR 안전성: 초기값을 undefined로 설정
  const [isTablet, setIsTablet] = useState<boolean | undefined>(undefined);

  useEffect(() => {
    const handleResize = () => {
      setIsTablet(checkIsTablet());
    };

    // 초기 실행
    handleResize();

    // Throttle 적용 (100ms)
    const throttledResize = throttle(handleResize, 100);

    window.addEventListener("resize", throttledResize);
    return () => window.removeEventListener("resize", throttledResize);
  }, []);

  // undefined를 false로 반환하여 타입 안전성 보장
  return isTablet ?? false;
}

/**
 * 데스크톱 여부를 추적하는 훅
 *
 * @returns 데스크톱 여부
 */
export function useIsDesktop(): boolean {
  // SSR 안전성: 초기값을 undefined로 설정
  const [isDesktop, setIsDesktop] = useState<boolean | undefined>(undefined);

  useEffect(() => {
    const handleResize = () => {
      setIsDesktop(checkIsDesktop());
    };

    // 초기 실행
    handleResize();

    // Throttle 적용 (100ms)
    const throttledResize = throttle(handleResize, 100);

    window.addEventListener("resize", throttledResize);
    return () => window.removeEventListener("resize", throttledResize);
  }, []);

  // undefined를 true로 반환하여 타입 안전성 보장 (데스크톱 우선)
  return isDesktop ?? true;
}

export default useMediaQuery;
