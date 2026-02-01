/**
 * Order 컴포넌트 테스트
 */

import { describe, it, expect } from "vitest";
import { validateOrder, calculateEstimate } from "@/lib/order-utils";

import type {
  OrderFormData,
  OrderSide,
  OrderType,
} from "@/types/order";
import { FEE_RATES, DEFAULT_SLIPPAGE, ORDER_ERROR_MESSAGES } from "@/types/order";

describe("Order Validation", () => {
  const mockCashBalance = 10000000;
  const mockCurrentPrice = 72000;
  const maxPositions = 20;

  describe("수량 검증", () => {
    it("유효한 수량은 통과해야 한다", () => {
      const formData: OrderFormData = {
        symbol: "005930",
        side: "BUY",
        orderType: "MARKET",
        quantity: 10,
      };

      const error = validateOrder(formData, mockCashBalance, mockCurrentPrice, maxPositions, 5);
      expect(error).toBeNull();
    });

    it("0 수량은 거부해야 한다", () => {
      const formData: OrderFormData = {
        symbol: "005930",
        side: "BUY",
        orderType: "MARKET",
        quantity: 0,
      };

      const error = validateOrder(formData, mockCashBalance, mockCurrentPrice, maxPositions, 5);
      expect(error).toBe("INVALID_QUANTITY");
    });

    it("음수 수량은 거부해야 한다", () => {
      const formData: OrderFormData = {
        symbol: "005930",
        side: "BUY",
        orderType: "MARKET",
        quantity: -10,
      };

      const error = validateOrder(formData, mockCashBalance, mockCurrentPrice, maxPositions, 5);
      expect(error).toBe("INVALID_QUANTITY");
    });

    it("소수점 수량은 거부해야 한다", () => {
      const formData: OrderFormData = {
        symbol: "005930",
        side: "BUY",
        orderType: "MARKET",
        quantity: 10.5,
      };

      const error = validateOrder(formData, mockCashBalance, mockCurrentPrice, maxPositions, 5);
      expect(error).toBe("INVALID_QUANTITY");
    });
  });

  describe("잔고 검증", () => {
    it("충분한 잔고가 있으면 통과해야 한다", () => {
      const formData: OrderFormData = {
        symbol: "005930",
        side: "BUY",
        orderType: "MARKET",
        quantity: 100,
      };

      const error = validateOrder(formData, mockCashBalance, mockCurrentPrice, maxPositions, 5);
      expect(error).toBeNull();
    });

    it("잔고가 부족하면 거부해야 한다", () => {
      const formData: OrderFormData = {
        symbol: "005930",
        side: "BUY",
        orderType: "MARKET",
        quantity: 200,
      };

      const error = validateOrder(formData, mockCashBalance, mockCurrentPrice, maxPositions, 5);
      expect(error).toBe("INSUFFICIENT_BALANCE");
    });

    it("매도 주문은 잔고 검증을 하지 않아야 한다", () => {
      const formData: OrderFormData = {
        symbol: "005930",
        side: "SELL",
        orderType: "MARKET",
        quantity: 1000,
      };

      // 보유 수량 1000 전달 (매도 수량과 동일)
      const error = validateOrder(formData, 0, mockCurrentPrice, maxPositions, 5, 1000);
      expect(error).toBeNull();
    });
  });

  describe("매도 보유 수량 검증", () => {
    it("보유 수량 내 매도는 통과해야 한다", () => {
      const formData: OrderFormData = {
        symbol: "005930",
        side: "SELL",
        orderType: "MARKET",
        quantity: 50,
      };

      const error = validateOrder(formData, mockCashBalance, mockCurrentPrice, maxPositions, 5, 100);
      expect(error).toBeNull();
    });

    it("보유 수량 초과 매도는 거부해야 한다", () => {
      const formData: OrderFormData = {
        symbol: "005930",
        side: "SELL",
        orderType: "MARKET",
        quantity: 150,
      };

      const error = validateOrder(formData, mockCashBalance, mockCurrentPrice, maxPositions, 5, 100);
      expect(error).toBe("INVALID_QUANTITY");
    });

    it("보유 수량 0일 때 매도는 거부해야 한다", () => {
      const formData: OrderFormData = {
        symbol: "005930",
        side: "SELL",
        orderType: "MARKET",
        quantity: 10,
      };

      const error = validateOrder(formData, mockCashBalance, mockCurrentPrice, maxPositions, 5, 0);
      expect(error).toBe("INVALID_QUANTITY");
    });
  });

  describe("지정가 검증", () => {
    it("유효한 지정가는 통과해야 한다", () => {
      const formData: OrderFormData = {
        symbol: "005930",
        side: "BUY",
        orderType: "LIMIT",
        quantity: 10,
        limitPrice: 70000,
      };

      const error = validateOrder(formData, mockCashBalance, mockCurrentPrice, maxPositions, 5);
      expect(error).toBeNull();
    });

    it("LIMIT 주문에 지정가가 없으면 거부해야 한다", () => {
      const formData: OrderFormData = {
        symbol: "005930",
        side: "BUY",
        orderType: "LIMIT",
        quantity: 10,
      };

      const error = validateOrder(formData, mockCashBalance, mockCurrentPrice, maxPositions, 5);
      expect(error).toBe("INVALID_PRICE");
    });

    it("0 지정가는 거부해야 한다", () => {
      const formData: OrderFormData = {
        symbol: "005930",
        side: "BUY",
        orderType: "LIMIT",
        quantity: 10,
        limitPrice: 0,
      };

      const error = validateOrder(formData, mockCashBalance, mockCurrentPrice, maxPositions, 5);
      expect(error).toBe("INVALID_PRICE");
    });
  });

  describe("포지션 제한 검증", () => {
    it("포지션 제한 내라면 통과해야 한다", () => {
      const formData: OrderFormData = {
        symbol: "005930",
        side: "BUY",
        orderType: "MARKET",
        quantity: 10,
      };

      const error = validateOrder(formData, mockCashBalance, mockCurrentPrice, maxPositions, 19);
      expect(error).toBeNull();
    });

    it("포지션 제한 초과 시 거부해야 한다", () => {
      const formData: OrderFormData = {
        symbol: "005930",
        side: "BUY",
        orderType: "MARKET",
        quantity: 10,
      };

      const error = validateOrder(formData, mockCashBalance, mockCurrentPrice, maxPositions, 20);
      expect(error).toBe("POSITION_LIMIT_EXCEEDED");
    });

    it("매도 주문은 포지션 제한을 검사하지 않아야 한다", () => {
      const formData: OrderFormData = {
        symbol: "005930",
        side: "SELL",
        orderType: "MARKET",
        quantity: 10,
      };

      // 보유 수량 10 전달 (매도 수량과 동일)
      const error = validateOrder(formData, mockCashBalance, mockCurrentPrice, maxPositions, 20, 10);
      expect(error).toBeNull();
    });
  });
});

describe("Order Estimate Calculation", () => {
  const mockCurrentPrice = 72000;

  describe("시장가 주문", () => {
    it("KRX 시장가 매수 예상을 계산해야 한다", () => {
      const formData: OrderFormData = {
        symbol: "005930",
        side: "BUY",
        orderType: "MARKET",
        quantity: 10,
      };

      const estimate = calculateEstimate(formData, mockCurrentPrice, "KRX");

      expect(estimate.estimatedPrice).toBe(72072);
      expect(estimate.estimatedAmount).toBe(720720);
      expect(estimate.estimatedFee).toBeCloseTo(108.108, 2);
    });

    it("NYSE 시장가 매수 예상을 계산해야 한다", () => {
      const formData: OrderFormData = {
        symbol: "AAPL",
        side: "BUY",
        orderType: "MARKET",
        quantity: 10,
      };

      const estimate = calculateEstimate(formData, 185.5, "NYSE");

      expect(estimate.estimatedPrice).toBeCloseTo(185.78, 2);
      expect(estimate.estimatedFee).toBe(0);
    });

    it("CRYPTO 시장가 매수 예상을 계산해야 한다", () => {
      const formData: OrderFormData = {
        symbol: "BTC",
        side: "BUY",
        orderType: "MARKET",
        quantity: 1,
      };

      const estimate = calculateEstimate(formData, 42500, "CRYPTO");

      expect(estimate.estimatedPrice).toBe(42627.5);
      expect(estimate.estimatedFee).toBeCloseTo(21.31, 2);
    });

    it("시장가 매도 시 슬리피지가 반대로 적용되어야 한다", () => {
      const formData: OrderFormData = {
        symbol: "005930",
        side: "SELL",
        orderType: "MARKET",
        quantity: 10,
      };

      const estimate = calculateEstimate(formData, mockCurrentPrice, "KRX");

      expect(estimate.estimatedPrice).toBe(71928);
    });
  });

  describe("지정가 주문", () => {
    it("지정가 주문은 슬리피지가 없어야 한다", () => {
      const formData: OrderFormData = {
        symbol: "005930",
        side: "BUY",
        orderType: "LIMIT",
        quantity: 10,
        limitPrice: 70000,
      };

      const estimate = calculateEstimate(formData, mockCurrentPrice, "KRX");

      expect(estimate.estimatedPrice).toBe(70000);
      expect(estimate.estimatedSlippage).toBe(0);
    });

    it("지정가 주문 수수료를 계산해야 한다", () => {
      const formData: OrderFormData = {
        symbol: "005930",
        side: "BUY",
        orderType: "LIMIT",
        quantity: 10,
        limitPrice: 70000,
      };

      const estimate = calculateEstimate(formData, mockCurrentPrice, "KRX");

      expect(estimate.estimatedAmount).toBe(700000);
      expect(estimate.estimatedFee).toBeCloseTo(105, 2);
    });
  });

  describe("총 비용 계산", () => {
    it("매수 시 총 비용은 금액 + 수수료여야 한다", () => {
      const formData: OrderFormData = {
        symbol: "005930",
        side: "BUY",
        orderType: "LIMIT",
        quantity: 10,
        limitPrice: 70000,
      };

      const estimate = calculateEstimate(formData, mockCurrentPrice, "KRX");

      expect(estimate.totalCost).toBe(700105);
    });

    it("매도 시 총 수익은 금액 - 수수료여야 한다", () => {
      const formData: OrderFormData = {
        symbol: "005930",
        side: "SELL",
        orderType: "LIMIT",
        quantity: 10,
        limitPrice: 70000,
      };

      const estimate = calculateEstimate(formData, mockCurrentPrice, "KRX");

      expect(estimate.totalCost).toBe(699895);
    });
  });
});

describe("Order Error Messages", () => {
  it("모든 에러 유형에 메시지가 있어야 한다", () => {
    const errorTypes = [
      "INSUFFICIENT_BALANCE",
      "MARKET_CLOSED",
      "INVALID_QUANTITY",
      "INVALID_PRICE",
      "POSITION_LIMIT_EXCEEDED",
      "NETWORK_ERROR",
      "UNKNOWN_ERROR",
    ] as const;

    errorTypes.forEach((error) => {
      expect(ORDER_ERROR_MESSAGES[error]).toBeDefined();
      expect(ORDER_ERROR_MESSAGES[error].length).toBeGreaterThan(0);
    });
  });
});

describe("Fee Rates", () => {
  it("모든 시장에 수수료율이 정의되어야 한다", () => {
    expect(FEE_RATES.KRX).toBe(0.00015);
    expect(FEE_RATES.NYSE).toBe(0);
    expect(FEE_RATES.CRYPTO).toBe(0.0005);
  });
});

describe("Slippage Rates", () => {
  it("모든 시장에 슬리피지율이 정의되어야 한다", () => {
    expect(DEFAULT_SLIPPAGE.KRX).toBe(0.001);
    expect(DEFAULT_SLIPPAGE.NYSE).toBe(0.0015);
    expect(DEFAULT_SLIPPAGE.CRYPTO).toBe(0.003);
  });
});

describe("Order Form Validation", () => {
  it("주문 유형 목록을 지원해야 한다", () => {
    const orderTypes: OrderType[] = ["MARKET", "LIMIT"];
    expect(orderTypes).toHaveLength(2);
  });

  it("주문 방향 목록을 지원해야 한다", () => {
    const orderSides: OrderSide[] = ["BUY", "SELL"];
    expect(orderSides).toHaveLength(2);
  });
});
