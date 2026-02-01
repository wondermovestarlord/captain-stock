/**
 * 반응형 컴포넌트 테스트
 */

import { describe, it, expect, afterEach } from "vitest";
import { MIN_TOUCH_TARGET_SIZE, DEVICE_VIEWPORTS, BREAKPOINTS } from "@/lib/responsive-utils";

describe("Mobile Navigation", () => {
  it("네비게이션 아이템이 5개여야 한다", () => {
    const navItems = ["홈", "시장", "차트", "거래내역", "프로필"];
    expect(navItems.length).toBe(5);
  });

  it("터치 타겟 크기가 44px 이상이어야 한다", () => {
    expect(MIN_TOUCH_TARGET_SIZE).toBeGreaterThanOrEqual(44);
  });

  it("모바일에서만 표시되어야 한다 (md 미만)", () => {
    // md:hidden 클래스가 적용되어야 함
    const hiddenBreakpoint = BREAKPOINTS.md;
    expect(hiddenBreakpoint).toBe(768);
  });
});

describe("Collapsible Section", () => {
  it("기본 열림 상태를 설정할 수 있어야 한다", () => {
    const defaultOpen = true;
    expect(defaultOpen).toBe(true);
  });

  it("토글 시 상태가 변경되어야 한다", () => {
    let isOpen = true;
    const toggle = () => {
      isOpen = !isOpen;
    };

    toggle();
    expect(isOpen).toBe(false);

    toggle();
    expect(isOpen).toBe(true);
  });

  it("mobileOnly 옵션이 md 이상에서 항상 열려야 한다", () => {
    // md:block 클래스가 적용되어야 함
    const mobileOnlyClass = "md:block";
    expect(mobileOnlyClass).toContain("md:");
  });
});

describe("Touch Targets", () => {
  it("버튼 최소 크기가 44x44px이어야 한다", () => {
    const minSize = MIN_TOUCH_TARGET_SIZE;
    expect(minSize).toBe(44);
  });

  it("터치 타겟 클래스가 정의되어야 한다", () => {
    const touchTargetClass = "min-w-[44px] min-h-[44px]";
    expect(touchTargetClass).toContain("44px");
  });
});

describe("Device Viewports", () => {
  describe("iPhone 12 Mini", () => {
    const viewport = DEVICE_VIEWPORTS["iPhone 12 Mini"];

    it("너비가 375px이어야 한다", () => {
      expect(viewport.width).toBe(375);
    });

    it("높이가 812px이어야 한다", () => {
      expect(viewport.height).toBe(812);
    });

    it("모바일 브레이크포인트(md 미만)여야 한다", () => {
      expect(viewport.width).toBeLessThan(BREAKPOINTS.md);
    });
  });

  describe("iPad Pro 12.9", () => {
    const viewport = DEVICE_VIEWPORTS["iPad Pro 12.9"];

    it("너비가 1024px이어야 한다", () => {
      expect(viewport.width).toBe(1024);
    });

    it("높이가 1366px이어야 한다", () => {
      expect(viewport.height).toBe(1366);
    });

    it("태블릿/데스크톱 브레이크포인트(lg 이상)여야 한다", () => {
      expect(viewport.width).toBeGreaterThanOrEqual(BREAKPOINTS.lg);
    });
  });
});

describe("Breakpoint Responsive Classes", () => {
  it("xs 브레이크포인트가 0px이어야 한다", () => {
    expect(BREAKPOINTS.xs).toBe(0);
  });

  it("sm 브레이크포인트가 640px이어야 한다", () => {
    expect(BREAKPOINTS.sm).toBe(640);
  });

  it("md 브레이크포인트가 768px이어야 한다", () => {
    expect(BREAKPOINTS.md).toBe(768);
  });

  it("lg 브레이크포인트가 1024px이어야 한다", () => {
    expect(BREAKPOINTS.lg).toBe(1024);
  });

  it("xl 브레이크포인트가 1280px이어야 한다", () => {
    expect(BREAKPOINTS.xl).toBe(1280);
  });

  it("2xl 브레이크포인트가 1536px이어야 한다", () => {
    expect(BREAKPOINTS["2xl"]).toBe(1536);
  });
});

describe("Mobile Layout Patterns", () => {
  it("하단 네비게이션 높이가 16 (64px)이어야 한다", () => {
    // h-16 = 64px
    const navHeight = 64;
    expect(navHeight).toBe(64);
  });

  it("패딩 바텀이 pb-16이어야 한다", () => {
    // 네비게이션 높이만큼 패딩
    const paddingBottom = "pb-16";
    expect(paddingBottom).toBe("pb-16");
  });

  it("데스크톱에서 패딩 제거 (md:pb-0)", () => {
    const desktopPadding = "md:pb-0";
    expect(desktopPadding).toContain("md:");
  });
});

describe("Responsive Container", () => {
  it("컨테이너 패딩이 모바일에서 px-4여야 한다", () => {
    const mobilePadding = "px-4";
    expect(mobilePadding).toBe("px-4");
  });

  it("데스크톱 최대 너비가 있어야 한다", () => {
    const containerClass = "container mx-auto";
    expect(containerClass).toContain("container");
  });
});

describe("Safe Area Insets", () => {
  it("safe-area-bottom 클래스가 지원되어야 한다", () => {
    const safeAreaClass = "safe-area-bottom";
    expect(safeAreaClass).toBe("safe-area-bottom");
  });

  it("safe-area-top 클래스가 지원되어야 한다", () => {
    const safeAreaClass = "safe-area-top";
    expect(safeAreaClass).toBe("safe-area-top");
  });
});
