/**
 * Market 관련 타입 정의
 *
 * 시장, 종목, 검색, 워치리스트 데이터 타입
 */

/**
 * 시장 유형
 */
export type MarketType = "KRX" | "NYSE" | "CRYPTO";

/**
 * 정렬 기준
 */
export type SortField = "symbol" | "name" | "price" | "change" | "volume" | "signal";

/**
 * 정렬 방향
 */
export type SortDirection = "asc" | "desc";

/**
 * 정렬 옵션
 */
export interface SortOption {
  /** 정렬 필드 */
  field: SortField;
  /** 정렬 방향 */
  direction: SortDirection;
}

/**
 * 종목 정보
 */
export interface Stock {
  /** 종목 코드 */
  symbol: string;
  /** 종목명 */
  name: string;
  /** 시장 */
  market: MarketType;
  /** 현재가 */
  price: number;
  /** 전일 대비 변동액 */
  change: number;
  /** 전일 대비 변동률 (%) */
  changePercent: number;
  /** 거래량 */
  volume: number;
  /** AI 시그널 강도 (0-100, null이면 시그널 없음) */
  signalStrength: number | null;
  /** AI 시그널 타입 */
  signalType: "BUY" | "SELL" | "HOLD" | null;
  /** 통화 */
  currency: "KRW" | "USD";
  /** 워치리스트 포함 여부 */
  isWatchlisted: boolean;
}

/**
 * 검색 결과 항목
 */
export interface SearchResult {
  /** 종목 코드 */
  symbol: string;
  /** 종목명 */
  name: string;
  /** 시장 */
  market: MarketType;
  /** 매칭 타입 (symbol 또는 name) */
  matchType: "symbol" | "name";
}

/**
 * 워치리스트 항목
 */
export interface WatchlistItem {
  /** 종목 코드 */
  symbol: string;
  /** 시장 */
  market: MarketType;
  /** 추가 일시 */
  addedAt: string;
}

/**
 * 마켓 필터 옵션
 */
export interface MarketFilter {
  /** 현재 선택된 시장 */
  market: MarketType;
  /** 검색어 */
  searchQuery: string;
  /** 정렬 옵션 */
  sort: SortOption;
  /** 워치리스트만 표시 */
  showWatchlistOnly: boolean;
}

/**
 * 마켓 페이지 데이터
 */
export interface MarketPageData {
  /** 종목 목록 */
  stocks: Stock[];
  /** 워치리스트 */
  watchlist: WatchlistItem[];
  /** 마지막 업데이트 시각 */
  lastUpdated: string;
}
