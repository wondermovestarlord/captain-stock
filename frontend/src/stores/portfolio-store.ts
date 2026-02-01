/**
 * Portfolio Store - Zustand 기반 포트폴리오 상태 관리
 *
 * 포트폴리오, 포지션, 손익 상태 관리
 */

import { create } from "zustand";

/**
 * 포지션 인터페이스
 */
export interface Position {
  id: string;
  symbol: string;
  quantity: number;
  entryPrice: number;
  currentPrice: number;
  side: "LONG" | "SHORT";
  unrealizedPnl: number;
  unrealizedPnlPercent: number;
}

/**
 * 포트폴리오 인터페이스
 */
export interface Portfolio {
  id: string;
  name: string;
  currency: "KRW" | "USD";
  cashBalance: number;
  totalValue: number;
  totalPnl: number;
  totalPnlPercent: number;
  positions: Position[];
}

/**
 * 포트폴리오 상태 인터페이스
 */
interface PortfolioState {
  /** 현재 선택된 포트폴리오 */
  currentPortfolio: Portfolio | null;
  /** 포트폴리오 목록 */
  portfolios: Portfolio[];
  /** 로딩 상태 */
  isLoading: boolean;
  /** 에러 메시지 */
  error: string | null;
}

/**
 * 포트폴리오 액션 인터페이스
 */
interface PortfolioActions {
  /** 포트폴리오 선택 */
  selectPortfolio: (portfolioId: string) => void;
  /** 포트폴리오 목록 설정 */
  setPortfolios: (portfolios: Portfolio[]) => void;
  /** 포지션 업데이트 */
  updatePosition: (positionId: string, updates: Partial<Position>) => void;
  /** 현재가 업데이트 (실시간) */
  updateCurrentPrices: (prices: Record<string, number>) => void;
  /** 로딩 상태 설정 */
  setLoading: (loading: boolean) => void;
  /** 에러 설정 */
  setError: (error: string | null) => void;
  /** 상태 초기화 */
  reset: () => void;
}

/**
 * 초기 상태
 */
const initialState: PortfolioState = {
  currentPortfolio: null,
  portfolios: [],
  isLoading: false,
  error: null,
};

/**
 * 손익 계산 헬퍼
 */
function calculatePnl(position: Position): Partial<Position> {
  const multiplier = position.side === "LONG" ? 1 : -1;
  const unrealizedPnl =
    (position.currentPrice - position.entryPrice) * position.quantity * multiplier;
  const unrealizedPnlPercent =
    ((position.currentPrice - position.entryPrice) / position.entryPrice) * 100 * multiplier;

  return { unrealizedPnl, unrealizedPnlPercent };
}

/**
 * Portfolio Store
 *
 * @example
 * ```tsx
 * const { currentPortfolio, updateCurrentPrices } = usePortfolioStore();
 *
 * // 실시간 가격 업데이트
 * updateCurrentPrices({ "005930": 72000, "000660": 125000 });
 * ```
 */
export const usePortfolioStore = create<PortfolioState & PortfolioActions>()(
  (set) => ({
    ...initialState,

    selectPortfolio: (portfolioId) =>
      set((state) => ({
        currentPortfolio:
          state.portfolios.find((p) => p.id === portfolioId) || null,
      })),

    setPortfolios: (portfolios) =>
      set({
        portfolios,
        currentPortfolio: portfolios[0] || null,
      }),

    updatePosition: (positionId, updates) =>
      set((state) => {
        if (!state.currentPortfolio) return state;

        const updatedPositions = state.currentPortfolio.positions.map((pos) =>
          pos.id === positionId ? { ...pos, ...updates } : pos
        );

        return {
          currentPortfolio: {
            ...state.currentPortfolio,
            positions: updatedPositions,
          },
        };
      }),

    updateCurrentPrices: (prices) =>
      set((state) => {
        if (!state.currentPortfolio) return state;

        const updatedPositions = state.currentPortfolio.positions.map((pos) => {
          const newPrice = prices[pos.symbol];
          if (newPrice === undefined) return pos;

          const updated = { ...pos, currentPrice: newPrice };
          return { ...updated, ...calculatePnl(updated) };
        });

        // 총 손익 재계산
        const totalPnl = updatedPositions.reduce(
          (sum, pos) => sum + pos.unrealizedPnl,
          0
        );
        const positionsValue = updatedPositions.reduce(
          (sum, pos) => sum + pos.currentPrice * pos.quantity,
          0
        );
        const totalValue = state.currentPortfolio.cashBalance + positionsValue;
        const totalPnlPercent =
          totalValue > 0
            ? (totalPnl / (totalValue - totalPnl)) * 100
            : 0;

        return {
          currentPortfolio: {
            ...state.currentPortfolio,
            positions: updatedPositions,
            totalValue,
            totalPnl,
            totalPnlPercent,
          },
        };
      }),

    setLoading: (loading) => set({ isLoading: loading }),

    setError: (error) => set({ error }),

    reset: () => set(initialState),
  })
);

export default usePortfolioStore;
