/**
 * Portfolio Store 테스트
 *
 * Zustand 포트폴리오 상태 관리 테스트
 */

import { describe, it, expect, beforeEach } from "vitest";
import { act, renderHook } from "@testing-library/react";
import { usePortfolioStore, type Portfolio, type Position } from "@/stores/portfolio-store";

describe("usePortfolioStore", () => {
  /**
   * 테스트용 포지션 생성 헬퍼
   */
  const createPosition = (overrides?: Partial<Position>): Position => ({
    id: "pos-1",
    symbol: "005930",
    quantity: 10,
    entryPrice: 70000,
    currentPrice: 72000,
    side: "LONG",
    unrealizedPnl: 20000,
    unrealizedPnlPercent: 2.86,
    ...overrides,
  });

  /**
   * 테스트용 포트폴리오 생성 헬퍼
   */
  const createPortfolio = (overrides?: Partial<Portfolio>): Portfolio => ({
    id: "portfolio-1",
    name: "메인 포트폴리오",
    currency: "KRW",
    cashBalance: 10000000,
    totalValue: 10720000,
    totalPnl: 20000,
    totalPnlPercent: 0.19,
    positions: [createPosition()],
    ...overrides,
  });

  /**
   * 각 테스트 전 스토어 초기화
   */
  beforeEach(() => {
    const { result } = renderHook(() => usePortfolioStore());
    act(() => {
      result.current.reset();
    });
  });

  describe("초기 상태", () => {
    /**
     * 초기 상태 검증
     */
    it("초기 상태는 빈 포트폴리오여야 한다", () => {
      const { result } = renderHook(() => usePortfolioStore());

      expect(result.current.currentPortfolio).toBeNull();
      expect(result.current.portfolios).toEqual([]);
      expect(result.current.isLoading).toBe(false);
      expect(result.current.error).toBeNull();
    });
  });

  describe("포트폴리오 설정", () => {
    /**
     * 포트폴리오 목록 설정 검증
     */
    it("포트폴리오 목록 설정 시 첫 번째가 현재 포트폴리오로 선택되어야 한다", () => {
      const { result } = renderHook(() => usePortfolioStore());

      const portfolios = [
        createPortfolio({ id: "p1", name: "포트폴리오 1" }),
        createPortfolio({ id: "p2", name: "포트폴리오 2" }),
      ];

      act(() => {
        result.current.setPortfolios(portfolios);
      });

      expect(result.current.portfolios).toHaveLength(2);
      expect(result.current.currentPortfolio?.id).toBe("p1");
    });

    /**
     * 빈 목록 설정 검증
     */
    it("빈 목록 설정 시 현재 포트폴리오는 null이어야 한다", () => {
      const { result } = renderHook(() => usePortfolioStore());

      act(() => {
        result.current.setPortfolios([]);
      });

      expect(result.current.currentPortfolio).toBeNull();
    });
  });

  describe("포트폴리오 선택", () => {
    /**
     * 포트폴리오 선택 검증
     */
    it("포트폴리오 ID로 선택할 수 있어야 한다", () => {
      const { result } = renderHook(() => usePortfolioStore());

      const portfolios = [
        createPortfolio({ id: "p1", name: "포트폴리오 1" }),
        createPortfolio({ id: "p2", name: "포트폴리오 2" }),
      ];

      act(() => {
        result.current.setPortfolios(portfolios);
        result.current.selectPortfolio("p2");
      });

      expect(result.current.currentPortfolio?.id).toBe("p2");
      expect(result.current.currentPortfolio?.name).toBe("포트폴리오 2");
    });

    /**
     * 존재하지 않는 포트폴리오 선택
     */
    it("존재하지 않는 ID 선택 시 null이어야 한다", () => {
      const { result } = renderHook(() => usePortfolioStore());

      act(() => {
        result.current.setPortfolios([createPortfolio()]);
        result.current.selectPortfolio("non-existent");
      });

      expect(result.current.currentPortfolio).toBeNull();
    });
  });

  describe("포지션 업데이트", () => {
    /**
     * 포지션 부분 업데이트 검증
     */
    it("포지션을 부분 업데이트할 수 있어야 한다", () => {
      const { result } = renderHook(() => usePortfolioStore());

      act(() => {
        result.current.setPortfolios([createPortfolio()]);
        result.current.updatePosition("pos-1", { quantity: 20 });
      });

      const position = result.current.currentPortfolio?.positions[0];
      expect(position?.quantity).toBe(20);
      expect(position?.symbol).toBe("005930"); // 변경되지 않음
    });

    /**
     * 현재 포트폴리오 없이 업데이트
     */
    it("현재 포트폴리오가 없으면 업데이트하지 않아야 한다", () => {
      const { result } = renderHook(() => usePortfolioStore());

      act(() => {
        result.current.updatePosition("pos-1", { quantity: 20 });
      });

      expect(result.current.currentPortfolio).toBeNull();
    });
  });

  describe("실시간 가격 업데이트", () => {
    /**
     * 현재가 업데이트 및 손익 재계산 검증
     */
    it("현재가 업데이트 시 손익이 재계산되어야 한다", () => {
      const { result } = renderHook(() => usePortfolioStore());

      act(() => {
        result.current.setPortfolios([
          createPortfolio({
            positions: [
              createPosition({
                symbol: "005930",
                quantity: 10,
                entryPrice: 70000,
                currentPrice: 70000,
                unrealizedPnl: 0,
                unrealizedPnlPercent: 0,
              }),
            ],
          }),
        ]);
      });

      act(() => {
        result.current.updateCurrentPrices({ "005930": 77000 }); // 10% 상승
      });

      const position = result.current.currentPortfolio?.positions[0];
      expect(position?.currentPrice).toBe(77000);
      expect(position?.unrealizedPnl).toBe(70000); // (77000 - 70000) * 10
      expect(position?.unrealizedPnlPercent).toBe(10); // 10%
    });

    /**
     * SHORT 포지션 손익 계산 검증
     */
    it("SHORT 포지션 손익이 올바르게 계산되어야 한다", () => {
      const { result } = renderHook(() => usePortfolioStore());

      act(() => {
        result.current.setPortfolios([
          createPortfolio({
            positions: [
              createPosition({
                symbol: "005930",
                quantity: 10,
                entryPrice: 70000,
                currentPrice: 70000,
                side: "SHORT",
                unrealizedPnl: 0,
                unrealizedPnlPercent: 0,
              }),
            ],
          }),
        ]);
      });

      act(() => {
        result.current.updateCurrentPrices({ "005930": 63000 }); // 10% 하락 = SHORT 이익
      });

      const position = result.current.currentPortfolio?.positions[0];
      expect(position?.unrealizedPnl).toBe(70000); // (70000 - 63000) * 10
      expect(position?.unrealizedPnlPercent).toBe(10);
    });

    /**
     * 존재하지 않는 심볼 가격 업데이트
     */
    it("존재하지 않는 심볼 가격은 무시해야 한다", () => {
      const { result } = renderHook(() => usePortfolioStore());

      act(() => {
        result.current.setPortfolios([createPortfolio()]);
      });

      const originalPrice = result.current.currentPortfolio?.positions[0]?.currentPrice;

      act(() => {
        result.current.updateCurrentPrices({ "UNKNOWN": 99999 });
      });

      expect(result.current.currentPortfolio?.positions[0]?.currentPrice).toBe(originalPrice);
    });

    /**
     * 총 가치 및 손익 재계산 검증
     */
    it("가격 업데이트 시 총 가치와 손익이 재계산되어야 한다", () => {
      const { result } = renderHook(() => usePortfolioStore());

      act(() => {
        result.current.setPortfolios([
          createPortfolio({
            cashBalance: 1000000,
            positions: [
              createPosition({
                symbol: "005930",
                quantity: 10,
                entryPrice: 70000,
                currentPrice: 70000,
                unrealizedPnl: 0,
              }),
            ],
          }),
        ]);
      });

      act(() => {
        result.current.updateCurrentPrices({ "005930": 80000 });
      });

      const portfolio = result.current.currentPortfolio;
      expect(portfolio?.totalValue).toBe(1800000); // 1000000 + 80000 * 10
      expect(portfolio?.totalPnl).toBe(100000); // (80000 - 70000) * 10
    });
  });

  describe("로딩 및 에러 상태", () => {
    /**
     * 로딩 상태 설정 검증
     */
    it("로딩 상태를 설정할 수 있어야 한다", () => {
      const { result } = renderHook(() => usePortfolioStore());

      act(() => {
        result.current.setLoading(true);
      });

      expect(result.current.isLoading).toBe(true);
    });

    /**
     * 에러 상태 설정 검증
     */
    it("에러 상태를 설정할 수 있어야 한다", () => {
      const { result } = renderHook(() => usePortfolioStore());

      act(() => {
        result.current.setError("포트폴리오 로딩 실패");
      });

      expect(result.current.error).toBe("포트폴리오 로딩 실패");
    });

    /**
     * 에러 초기화 검증
     */
    it("에러를 null로 초기화할 수 있어야 한다", () => {
      const { result } = renderHook(() => usePortfolioStore());

      act(() => {
        result.current.setError("에러");
        result.current.setError(null);
      });

      expect(result.current.error).toBeNull();
    });
  });

  describe("상태 초기화", () => {
    /**
     * 전체 상태 초기화 검증
     */
    it("reset 시 모든 상태가 초기화되어야 한다", () => {
      const { result } = renderHook(() => usePortfolioStore());

      act(() => {
        result.current.setPortfolios([createPortfolio()]);
        result.current.setLoading(true);
        result.current.setError("에러");
        result.current.reset();
      });

      expect(result.current.currentPortfolio).toBeNull();
      expect(result.current.portfolios).toEqual([]);
      expect(result.current.isLoading).toBe(false);
      expect(result.current.error).toBeNull();
    });
  });

  describe("다중 통화 지원", () => {
    /**
     * USD 포트폴리오 검증
     */
    it("USD 통화 포트폴리오를 지원해야 한다", () => {
      const { result } = renderHook(() => usePortfolioStore());

      act(() => {
        result.current.setPortfolios([
          createPortfolio({
            currency: "USD",
            cashBalance: 10000,
          }),
        ]);
      });

      expect(result.current.currentPortfolio?.currency).toBe("USD");
    });
  });
});
