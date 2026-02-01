/**
 * Order 관련 타입 정의
 *
 * 주문, 주문 유형, 주문 상태 등 타입
 */

/**
 * 주문 유형
 */
export type OrderType = "MARKET" | "LIMIT";

/**
 * 주문 방향
 */
export type OrderSide = "BUY" | "SELL";

/**
 * 주문 상태
 */
export type OrderStatus = "PENDING" | "FILLED" | "PARTIAL" | "CANCELLED" | "REJECTED";

/**
 * 주문 입력 폼 데이터
 */
export interface OrderFormData {
  /** 종목 코드 */
  symbol: string;
  /** 주문 방향 */
  side: OrderSide;
  /** 주문 유형 */
  orderType: OrderType;
  /** 수량 */
  quantity: number;
  /** 지정가 (LIMIT 주문 시) */
  limitPrice?: number;
}

/**
 * 주문 예상 결과
 */
export interface OrderEstimate {
  /** 예상 체결 가격 */
  estimatedPrice: number;
  /** 예상 총액 */
  estimatedAmount: number;
  /** 예상 수수료 */
  estimatedFee: number;
  /** 예상 슬리피지 */
  estimatedSlippage: number;
  /** 총 비용/수익 */
  totalCost: number;
}

/**
 * 주문 결과
 */
export interface OrderResult {
  /** 주문 ID */
  orderId: string;
  /** 주문 상태 */
  status: OrderStatus;
  /** 체결 가격 */
  filledPrice: number;
  /** 체결 수량 */
  filledQuantity: number;
  /** 수수료 */
  fee: number;
  /** 총액 */
  totalAmount: number;
  /** 체결 시각 */
  executedAt: string;
  /** 에러 메시지 (실패 시) */
  errorMessage?: string;
}

/**
 * 주문 에러 유형
 */
export type OrderError =
  | "INSUFFICIENT_BALANCE"
  | "MARKET_CLOSED"
  | "INVALID_QUANTITY"
  | "INVALID_PRICE"
  | "POSITION_LIMIT_EXCEEDED"
  | "NETWORK_ERROR"
  | "UNKNOWN_ERROR";

/**
 * 주문 에러 메시지 맵
 */
export const ORDER_ERROR_MESSAGES: Record<OrderError, string> = {
  INSUFFICIENT_BALANCE: "잔고가 부족합니다",
  MARKET_CLOSED: "시장이 마감되었습니다",
  INVALID_QUANTITY: "유효하지 않은 수량입니다",
  INVALID_PRICE: "유효하지 않은 가격입니다",
  POSITION_LIMIT_EXCEEDED: "최대 포지션 수를 초과했습니다",
  NETWORK_ERROR: "네트워크 오류가 발생했습니다",
  UNKNOWN_ERROR: "알 수 없는 오류가 발생했습니다",
};

/**
 * 수수료율 설정
 */
export const FEE_RATES = {
  KRX: 0.00015, // 0.015%
  NYSE: 0, // $0 (무료)
  CRYPTO: 0.0005, // 0.05%
};

/**
 * 슬리피지 기본값
 */
export const DEFAULT_SLIPPAGE = {
  KRX: 0.001, // 0.10%
  NYSE: 0.0015, // 0.15%
  CRYPTO: 0.003, // 0.30%
};
