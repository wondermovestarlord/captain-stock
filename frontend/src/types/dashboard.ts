/**
 * Dashboard 관련 타입 정의
 *
 * 포트폴리오, 보유 종목, 시그널 등 대시보드 데이터 타입
 */

/**
 * 보유 종목 정보
 */
export interface Holding {
  /** 고유 ID */
  id: string;
  /** 종목 코드 */
  symbol: string;
  /** 종목명 */
  name: string;
  /** 보유 수량 */
  quantity: number;
  /** 현재가 */
  currentPrice: number;
  /** 평균 매입가 */
  avgPrice: number;
  /** 평가금액 */
  value: number;
  /** 손익 금액 */
  pnl: number;
  /** 손익률 (%) */
  pnlPercent: number;
  /** 포트폴리오 비중 (%) */
  weight: number;
}

/**
 * 시그널 타입
 */
export type SignalType = "BUY" | "SELL" | "HOLD";

/**
 * 트레이딩 시그널 정보
 */
export interface Signal {
  /** 고유 ID */
  id: string;
  /** 종목 코드 */
  symbol: string;
  /** 종목명 */
  name: string;
  /** 시그널 타입 */
  type: SignalType;
  /** 시그널 강도 (0-100) */
  strength: number;
  /** 시그널 생성 이유 */
  reason: string;
  /** 생성 시각 */
  createdAt: string;
}

/**
 * 자산 배분 항목
 */
export interface AllocationItem {
  /** 자산 유형 이름 */
  name: string;
  /** 자산 금액 */
  value: number;
  /** 비율 (%) */
  percent: number;
}

/**
 * 포트폴리오 요약 정보
 */
export interface PortfolioSummary {
  /** 총 자산 가치 */
  totalValue: number;
  /** 현금 잔고 */
  cashBalance: number;
  /** 일일 손익 금액 */
  dailyPnl: number;
  /** 일일 손익률 (%) */
  dailyPnlPercent: number;
  /** 월간 손익 금액 */
  monthlyPnl: number;
  /** 월간 손익률 (%) */
  monthlyPnlPercent: number;
  /** 통화 */
  currency: "KRW" | "USD";
}

/**
 * 대시보드 전체 데이터
 */
export interface DashboardData {
  /** 포트폴리오 요약 */
  summary: PortfolioSummary;
  /** 보유 종목 목록 */
  holdings: Holding[];
  /** TOP 시그널 목록 */
  signals: Signal[];
  /** 자산 배분 */
  allocation: AllocationItem[];
}
