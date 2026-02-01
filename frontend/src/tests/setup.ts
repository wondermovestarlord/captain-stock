/**
 * Vitest 테스트 설정 파일
 *
 * 테스트 실행 전 필요한 전역 설정 및 모킹 수행
 */

/// <reference types="vitest/globals" />

import "@testing-library/jest-dom/vitest";
import { vi, afterEach } from "vitest";

/**
 * localStorage 모킹
 */
const localStorageMock = {
  getItem: vi.fn(),
  setItem: vi.fn(),
  removeItem: vi.fn(),
  clear: vi.fn(),
  length: 0,
  key: vi.fn(),
};

Object.defineProperty(window, "localStorage", {
  value: localStorageMock,
});

/**
 * matchMedia 모킹 (다크모드 테스트용)
 */
Object.defineProperty(window, "matchMedia", {
  writable: true,
  value: vi.fn().mockImplementation((query) => ({
    matches: false,
    media: query,
    onchange: null,
    addListener: vi.fn(),
    removeListener: vi.fn(),
    addEventListener: vi.fn(),
    removeEventListener: vi.fn(),
    dispatchEvent: vi.fn(),
  })),
});

/**
 * ResizeObserver 모킹
 */
global.ResizeObserver = vi.fn().mockImplementation(() => ({
  observe: vi.fn(),
  unobserve: vi.fn(),
  disconnect: vi.fn(),
}));

/**
 * IntersectionObserver 모킹
 */
global.IntersectionObserver = vi.fn().mockImplementation(() => ({
  observe: vi.fn(),
  unobserve: vi.fn(),
  disconnect: vi.fn(),
}));

/**
 * 테스트 종료 후 정리
 */
afterEach(() => {
  vi.clearAllMocks();
});
