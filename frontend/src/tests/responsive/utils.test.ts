/**
 * 반응형 유틸리티 테스트
 */

import { describe, it, expect, beforeEach, afterEach, vi } from "vitest";
import {
  BREAKPOINTS,
  getMediaQuery,
  isBreakpointUp,
  isBreakpointDown,
  getCurrentBreakpoint,
  isMobile,
  isTablet,
  isDesktop,
  isTouchDevice,
  MIN_TOUCH_TARGET_SIZE,
  DEVICE_VIEWPORTS,
  responsive,
} from "@/lib/responsive-utils";

describe("Breakpoints", () => {
  it("브레이크포인트가 올바르게 정의되어야 한다", () => {
    expect(BREAKPOINTS.xs).toBe(0);
    expect(BREAKPOINTS.sm).toBe(640);
    expect(BREAKPOINTS.md).toBe(768);
    expect(BREAKPOINTS.lg).toBe(1024);
    expect(BREAKPOINTS.xl).toBe(1280);
    expect(BREAKPOINTS["2xl"]).toBe(1536);
  });

  it("브레이크포인트가 오름차순이어야 한다", () => {
    expect(BREAKPOINTS.xs).toBeLessThan(BREAKPOINTS.sm);
    expect(BREAKPOINTS.sm).toBeLessThan(BREAKPOINTS.md);
    expect(BREAKPOINTS.md).toBeLessThan(BREAKPOINTS.lg);
    expect(BREAKPOINTS.lg).toBeLessThan(BREAKPOINTS.xl);
    expect(BREAKPOINTS.xl).toBeLessThan(BREAKPOINTS["2xl"]);
  });
});

describe("getMediaQuery", () => {
  it("올바른 미디어 쿼리 문자열을 반환해야 한다", () => {
    expect(getMediaQuery("xs")).toBe("(min-width: 0px)");
    expect(getMediaQuery("sm")).toBe("(min-width: 640px)");
    expect(getMediaQuery("md")).toBe("(min-width: 768px)");
    expect(getMediaQuery("lg")).toBe("(min-width: 1024px)");
    expect(getMediaQuery("xl")).toBe("(min-width: 1280px)");
    expect(getMediaQuery("2xl")).toBe("(min-width: 1536px)");
  });
});

describe("isBreakpointUp/Down", () => {
  const originalInnerWidth = window.innerWidth;

  afterEach(() => {
    Object.defineProperty(window, "innerWidth", {
      writable: true,
      configurable: true,
      value: originalInnerWidth,
    });
  });

  it("모바일 화면에서 md 미만이어야 한다", () => {
    Object.defineProperty(window, "innerWidth", {
      writable: true,
      configurable: true,
      value: 375,
    });

    expect(isBreakpointDown("md")).toBe(true);
    expect(isBreakpointUp("md")).toBe(false);
  });

  it("태블릿 화면에서 md 이상 lg 미만이어야 한다", () => {
    Object.defineProperty(window, "innerWidth", {
      writable: true,
      configurable: true,
      value: 800,
    });

    expect(isBreakpointUp("md")).toBe(true);
    expect(isBreakpointDown("lg")).toBe(true);
  });

  it("데스크톱 화면에서 lg 이상이어야 한다", () => {
    Object.defineProperty(window, "innerWidth", {
      writable: true,
      configurable: true,
      value: 1200,
    });

    expect(isBreakpointUp("lg")).toBe(true);
    expect(isBreakpointDown("lg")).toBe(false);
  });
});

describe("getCurrentBreakpoint", () => {
  const originalInnerWidth = window.innerWidth;

  afterEach(() => {
    Object.defineProperty(window, "innerWidth", {
      writable: true,
      configurable: true,
      value: originalInnerWidth,
    });
  });

  it("모바일 화면에서 xs를 반환해야 한다", () => {
    Object.defineProperty(window, "innerWidth", {
      writable: true,
      configurable: true,
      value: 320,
    });

    expect(getCurrentBreakpoint()).toBe("xs");
  });

  it("sm 화면에서 sm을 반환해야 한다", () => {
    Object.defineProperty(window, "innerWidth", {
      writable: true,
      configurable: true,
      value: 640,
    });

    expect(getCurrentBreakpoint()).toBe("sm");
  });

  it("md 화면에서 md를 반환해야 한다", () => {
    Object.defineProperty(window, "innerWidth", {
      writable: true,
      configurable: true,
      value: 768,
    });

    expect(getCurrentBreakpoint()).toBe("md");
  });

  it("lg 화면에서 lg를 반환해야 한다", () => {
    Object.defineProperty(window, "innerWidth", {
      writable: true,
      configurable: true,
      value: 1024,
    });

    expect(getCurrentBreakpoint()).toBe("lg");
  });

  it("xl 화면에서 xl을 반환해야 한다", () => {
    Object.defineProperty(window, "innerWidth", {
      writable: true,
      configurable: true,
      value: 1280,
    });

    expect(getCurrentBreakpoint()).toBe("xl");
  });

  it("2xl 화면에서 2xl을 반환해야 한다", () => {
    Object.defineProperty(window, "innerWidth", {
      writable: true,
      configurable: true,
      value: 1536,
    });

    expect(getCurrentBreakpoint()).toBe("2xl");
  });
});

describe("Device Detection", () => {
  const originalInnerWidth = window.innerWidth;

  afterEach(() => {
    Object.defineProperty(window, "innerWidth", {
      writable: true,
      configurable: true,
      value: originalInnerWidth,
    });
  });

  it("isMobile이 모바일 화면에서 true를 반환해야 한다", () => {
    Object.defineProperty(window, "innerWidth", {
      writable: true,
      configurable: true,
      value: 375,
    });

    expect(isMobile()).toBe(true);
  });

  it("isTablet이 태블릿 화면에서 true를 반환해야 한다", () => {
    Object.defineProperty(window, "innerWidth", {
      writable: true,
      configurable: true,
      value: 800,
    });

    expect(isTablet()).toBe(true);
  });

  it("isDesktop이 데스크톱 화면에서 true를 반환해야 한다", () => {
    Object.defineProperty(window, "innerWidth", {
      writable: true,
      configurable: true,
      value: 1200,
    });

    expect(isDesktop()).toBe(true);
  });
});

describe("Touch Target Size", () => {
  it("최소 터치 타겟 크기가 44px여야 한다", () => {
    expect(MIN_TOUCH_TARGET_SIZE).toBe(44);
  });
});

describe("Device Viewports", () => {
  it("iPhone 12 Mini 뷰포트가 정의되어야 한다", () => {
    const viewport = DEVICE_VIEWPORTS["iPhone 12 Mini"];
    expect(viewport.width).toBe(375);
    expect(viewport.height).toBe(812);
  });

  it("iPad Pro 뷰포트가 정의되어야 한다", () => {
    const viewport = DEVICE_VIEWPORTS["iPad Pro 12.9"];
    expect(viewport.width).toBe(1024);
    expect(viewport.height).toBe(1366);
  });
});

describe("responsive", () => {
  const originalInnerWidth = window.innerWidth;

  afterEach(() => {
    Object.defineProperty(window, "innerWidth", {
      writable: true,
      configurable: true,
      value: originalInnerWidth,
    });
  });

  it("현재 브레이크포인트에 맞는 값을 반환해야 한다", () => {
    Object.defineProperty(window, "innerWidth", {
      writable: true,
      configurable: true,
      value: 768,
    });

    const result = responsive({
      xs: 1,
      md: 2,
      lg: 3,
    });

    expect(result).toBe(2);
  });

  it("현재 브레이크포인트에 값이 없으면 하위 브레이크포인트 값을 반환해야 한다", () => {
    Object.defineProperty(window, "innerWidth", {
      writable: true,
      configurable: true,
      value: 1200,
    });

    const result = responsive({
      xs: 1,
      md: 2,
    });

    expect(result).toBe(2);
  });
});
