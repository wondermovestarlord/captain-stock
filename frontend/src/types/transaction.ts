/**
 * Transaction 관련 타입 정의
 *
 * 거래 내역, 필터링, CSV 내보내기 등
 */

/**
 * 거래 유형
 */
export type TransactionType = "BUY" | "SELL" | "DIVIDEND" | "DEPOSIT" | "WITHDRAWAL";

/**
 * 거래 상태
 */
export type TransactionStatus = "COMPLETED" | "PENDING" | "CANCELLED" | "FAILED";

/**
 * 자산 유형
 */
export type AssetType = "STOCK_KRX" | "STOCK_NYSE" | "CRYPTO" | "CASH";

/**
 * 거래 내역
 */
export interface Transaction {
  /** 거래 ID */
  id: string;
  /** 거래 일시 */
  date: string;
  /** 거래 유형 */
  type: TransactionType;
  /** 자산 유형 */
  assetType: AssetType;
  /** 종목 코드 (현금 제외) */
  symbol?: string;
  /** 종목명 */
  name?: string;
  /** 수량 */
  quantity?: number;
  /** 단가 */
  price?: number;
  /** 총 금액 */
  amount: number;
  /** 수수료 */
  fee: number;
  /** 통화 */
  currency: "KRW" | "USD";
  /** 상태 */
  status: TransactionStatus;
  /** 메모 */
  memo?: string;
}

/**
 * 거래 내역 필터
 */
export interface TransactionFilter {
  /** 시작일 */
  startDate?: Date;
  /** 종료일 */
  endDate?: Date;
  /** 거래 유형 */
  type?: TransactionType;
  /** 자산 유형 */
  assetType?: AssetType;
  /** 종목 코드 */
  symbol?: string;
  /** 상태 */
  status?: TransactionStatus;
}

/**
 * 거래 내역 정렬
 */
export interface TransactionSort {
  /** 정렬 필드 */
  field: "date" | "amount" | "type" | "symbol";
  /** 정렬 방향 */
  direction: "asc" | "desc";
}

/**
 * 거래 내역 페이지네이션
 */
export interface TransactionPagination {
  /** 페이지 번호 (1부터 시작) */
  page: number;
  /** 페이지당 항목 수 */
  pageSize: number;
  /** 총 항목 수 */
  totalItems: number;
  /** 총 페이지 수 */
  totalPages: number;
}

/**
 * 거래 내역 응답
 */
export interface TransactionResponse {
  /** 거래 내역 목록 */
  transactions: Transaction[];
  /** 페이지네이션 정보 */
  pagination: TransactionPagination;
}

/**
 * 거래 유형 레이블
 */
export const TRANSACTION_TYPE_LABELS: Record<TransactionType, string> = {
  BUY: "매수",
  SELL: "매도",
  DIVIDEND: "배당",
  DEPOSIT: "입금",
  WITHDRAWAL: "출금",
};

/**
 * 거래 상태 레이블
 */
export const TRANSACTION_STATUS_LABELS: Record<TransactionStatus, string> = {
  COMPLETED: "완료",
  PENDING: "처리중",
  CANCELLED: "취소됨",
  FAILED: "실패",
};

/**
 * 자산 유형 레이블
 */
export const ASSET_TYPE_LABELS: Record<AssetType, string> = {
  STOCK_KRX: "국내주식",
  STOCK_NYSE: "해외주식",
  CRYPTO: "암호화폐",
  CASH: "현금",
};

/**
 * CSV 내보내기 필드
 */
export const CSV_EXPORT_FIELDS = [
  { key: "date", label: "거래일시" },
  { key: "type", label: "거래유형" },
  { key: "assetType", label: "자산유형" },
  { key: "symbol", label: "종목코드" },
  { key: "name", label: "종목명" },
  { key: "quantity", label: "수량" },
  { key: "price", label: "단가" },
  { key: "amount", label: "총금액" },
  { key: "fee", label: "수수료" },
  { key: "currency", label: "통화" },
  { key: "status", label: "상태" },
  { key: "memo", label: "메모" },
] as const;
