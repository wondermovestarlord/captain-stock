/**
 * Auth Store 테스트
 *
 * Zustand 인증 상태 관리 테스트
 */

import { describe, it, expect, beforeEach } from "vitest";
import { act, renderHook } from "@testing-library/react";
import { useAuthStore } from "@/stores/auth-store";

/**
 * localStorage 모킹
 */
const localStorageMock = (() => {
  let store: Record<string, string> = {};
  return {
    getItem: (key: string) => store[key] || null,
    setItem: (key: string, value: string) => {
      store[key] = value;
    },
    removeItem: (key: string) => {
      delete store[key];
    },
    clear: () => {
      store = {};
    },
  };
})();

Object.defineProperty(window, "localStorage", { value: localStorageMock });

describe("useAuthStore", () => {
  /**
   * 각 테스트 전 스토어 초기화
   */
  beforeEach(() => {
    const { result } = renderHook(() => useAuthStore());
    act(() => {
      result.current.logout();
    });
    localStorageMock.clear();
  });

  describe("초기 상태", () => {
    /**
     * 초기 상태 검증
     */
    it("초기 상태는 비인증 상태여야 한다", () => {
      const { result } = renderHook(() => useAuthStore());

      expect(result.current.user).toBeNull();
      expect(result.current.accessToken).toBeNull();
      expect(result.current.refreshToken).toBeNull();
      expect(result.current.isAuthenticated).toBe(false);
    });
  });

  describe("로그인", () => {
    /**
     * 로그인 성공 시 상태 업데이트 검증
     */
    it("로그인 시 사용자 정보와 토큰이 저장되어야 한다", () => {
      const { result } = renderHook(() => useAuthStore());

      const mockUser = {
        id: "user-123",
        email: "test@example.com",
        name: "Test User",
        role: "USER" as const,
        twoFactorEnabled: false,
      };

      act(() => {
        result.current.login(mockUser, "access-token", "refresh-token");
      });

      expect(result.current.user).toEqual(mockUser);
      expect(result.current.accessToken).toBe("access-token");
      expect(result.current.refreshToken).toBe("refresh-token");
      expect(result.current.isAuthenticated).toBe(true);
      expect(result.current.isLoading).toBe(false);
    });

    /**
     * ADMIN 역할 사용자 로그인 검증
     */
    it("ADMIN 역할 사용자도 로그인할 수 있어야 한다", () => {
      const { result } = renderHook(() => useAuthStore());

      const adminUser = {
        id: "admin-123",
        email: "admin@example.com",
        name: "Admin User",
        role: "ADMIN" as const,
        twoFactorEnabled: true,
      };

      act(() => {
        result.current.login(adminUser, "admin-access", "admin-refresh");
      });

      expect(result.current.user?.role).toBe("ADMIN");
      expect(result.current.user?.twoFactorEnabled).toBe(true);
    });
  });

  describe("로그아웃", () => {
    /**
     * 로그아웃 시 상태 초기화 검증
     */
    it("로그아웃 시 모든 인증 정보가 초기화되어야 한다", () => {
      const { result } = renderHook(() => useAuthStore());

      // 먼저 로그인
      act(() => {
        result.current.login(
          {
            id: "user-123",
            email: "test@example.com",
            name: "Test User",
            role: "USER",
            twoFactorEnabled: false,
          },
          "access-token",
          "refresh-token"
        );
      });

      // 로그아웃
      act(() => {
        result.current.logout();
      });

      expect(result.current.user).toBeNull();
      expect(result.current.accessToken).toBeNull();
      expect(result.current.refreshToken).toBeNull();
      expect(result.current.isAuthenticated).toBe(false);
      expect(result.current.isLoading).toBe(false);
    });
  });

  describe("토큰 갱신", () => {
    /**
     * 토큰 갱신 검증
     */
    it("토큰 갱신 시 새 토큰으로 교체되어야 한다", () => {
      const { result } = renderHook(() => useAuthStore());

      // 먼저 로그인
      act(() => {
        result.current.login(
          {
            id: "user-123",
            email: "test@example.com",
            name: "Test User",
            role: "USER",
            twoFactorEnabled: false,
          },
          "old-access",
          "old-refresh"
        );
      });

      // 토큰 갱신
      act(() => {
        result.current.updateTokens("new-access", "new-refresh");
      });

      expect(result.current.accessToken).toBe("new-access");
      expect(result.current.refreshToken).toBe("new-refresh");
      expect(result.current.isAuthenticated).toBe(true);
    });
  });

  describe("사용자 정보 업데이트", () => {
    /**
     * 부분 업데이트 검증
     */
    it("사용자 정보 부분 업데이트가 가능해야 한다", () => {
      const { result } = renderHook(() => useAuthStore());

      act(() => {
        result.current.login(
          {
            id: "user-123",
            email: "test@example.com",
            name: "Test User",
            role: "USER",
            twoFactorEnabled: false,
          },
          "access-token",
          "refresh-token"
        );
      });

      act(() => {
        result.current.updateUser({ name: "Updated Name", twoFactorEnabled: true });
      });

      expect(result.current.user?.name).toBe("Updated Name");
      expect(result.current.user?.twoFactorEnabled).toBe(true);
      expect(result.current.user?.email).toBe("test@example.com"); // 변경되지 않음
    });

    /**
     * 비로그인 상태에서 업데이트 시도
     */
    it("비로그인 상태에서 업데이트 시 null 유지해야 한다", () => {
      const { result } = renderHook(() => useAuthStore());

      act(() => {
        result.current.updateUser({ name: "New Name" });
      });

      expect(result.current.user).toBeNull();
    });
  });

  describe("로딩 상태", () => {
    /**
     * 로딩 상태 설정 검증
     */
    it("로딩 상태를 설정할 수 있어야 한다", () => {
      const { result } = renderHook(() => useAuthStore());

      act(() => {
        result.current.setLoading(true);
      });

      expect(result.current.isLoading).toBe(true);

      act(() => {
        result.current.setLoading(false);
      });

      expect(result.current.isLoading).toBe(false);
    });
  });
});
