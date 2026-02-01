/**
 * Auth Store - Zustand 기반 인증 상태 관리
 *
 * JWT 토큰 관리, 사용자 정보, 로그인 상태
 */

import { create } from "zustand";
import { persist, createJSONStorage } from "zustand/middleware";

/**
 * 사용자 정보 인터페이스
 */
export interface User {
  id: string;
  email: string;
  name: string;
  role: "USER" | "ADMIN";
  twoFactorEnabled: boolean;
}

/**
 * 인증 상태 인터페이스
 */
interface AuthState {
  /** 현재 로그인한 사용자 */
  user: User | null;
  /** 액세스 토큰 */
  accessToken: string | null;
  /** 리프레시 토큰 */
  refreshToken: string | null;
  /** 인증 여부 */
  isAuthenticated: boolean;
  /** 로딩 상태 */
  isLoading: boolean;
}

/**
 * 인증 액션 인터페이스
 */
interface AuthActions {
  /** 로그인 */
  login: (user: User, accessToken: string, refreshToken: string) => void;
  /** 로그아웃 */
  logout: () => void;
  /** 토큰 갱신 */
  updateTokens: (accessToken: string, refreshToken: string) => void;
  /** 사용자 정보 업데이트 */
  updateUser: (user: Partial<User>) => void;
  /** 로딩 상태 설정 */
  setLoading: (loading: boolean) => void;
}

/**
 * 초기 상태
 */
const initialState: AuthState = {
  user: null,
  accessToken: null,
  refreshToken: null,
  isAuthenticated: false,
  isLoading: true,
};

/**
 * Auth Store
 *
 * Zustand persist를 사용하여 localStorage에 상태 저장
 *
 * @example
 * ```tsx
 * const { user, login, logout } = useAuthStore();
 *
 * // 로그인
 * login(userData, accessToken, refreshToken);
 *
 * // 로그아웃
 * logout();
 * ```
 */
export const useAuthStore = create<AuthState & AuthActions>()(
  persist(
    (set) => ({
      ...initialState,

      login: (user, accessToken, refreshToken) =>
        set({
          user,
          accessToken,
          refreshToken,
          isAuthenticated: true,
          isLoading: false,
        }),

      logout: () =>
        set({
          ...initialState,
          isLoading: false,
        }),

      updateTokens: (accessToken, refreshToken) =>
        set({
          accessToken,
          refreshToken,
        }),

      updateUser: (userData) =>
        set((state) => ({
          user: state.user ? { ...state.user, ...userData } : null,
        })),

      setLoading: (loading) =>
        set({
          isLoading: loading,
        }),
    }),
    {
      name: "auth-storage",
      storage: createJSONStorage(() => localStorage),
      partialize: (state) => ({
        user: state.user,
        accessToken: state.accessToken,
        refreshToken: state.refreshToken,
        isAuthenticated: state.isAuthenticated,
      }),
    }
  )
);

export default useAuthStore;
