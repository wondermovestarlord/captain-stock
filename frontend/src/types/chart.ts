/**
 * Chart 관련 타입 정의
 *
 * OHLCV 데이터, 지표, 시간프레임 등 차트 데이터 타입
 */

/**
 * 시간프레임 유형
 */
export type Timeframe = "1m" | "5m" | "15m" | "1h" | "4h" | "1d" | "1w" | "1M";

/**
 * 지표 유형
 */
export type IndicatorType = "MA" | "EMA" | "MACD" | "RSI" | "BB";

/**
 * OHLCV 캔들 데이터
 */
export interface OHLCVData {
  /** 타임스탬프 (Unix seconds) */
  time: number;
  /** 시가 */
  open: number;
  /** 고가 */
  high: number;
  /** 저가 */
  low: number;
  /** 종가 */
  close: number;
  /** 거래량 */
  volume: number;
}

/**
 * 지표 설정
 */
export interface IndicatorConfig {
  /** 지표 유형 */
  type: IndicatorType;
  /** 활성화 여부 */
  enabled: boolean;
  /** 기간 설정 */
  period?: number;
  /** 추가 파라미터 */
  params?: Record<string, number>;
}

/**
 * MA (이동평균) 설정
 */
export interface MAConfig extends IndicatorConfig {
  type: "MA" | "EMA";
  /** 기간 (기본: 20) */
  period: number;
  /** 색상 */
  color: string;
}

/**
 * MACD 설정
 */
export interface MACDConfig extends IndicatorConfig {
  type: "MACD";
  /** 단기 이동평균 기간 (기본: 12) */
  fastPeriod: number;
  /** 장기 이동평균 기간 (기본: 26) */
  slowPeriod: number;
  /** 시그널 기간 (기본: 9) */
  signalPeriod: number;
}

/**
 * RSI 설정
 */
export interface RSIConfig extends IndicatorConfig {
  type: "RSI";
  /** 기간 (기본: 14) */
  period: number;
  /** 과매수 레벨 (기본: 70) */
  overbought: number;
  /** 과매도 레벨 (기본: 30) */
  oversold: number;
}

/**
 * 볼린저 밴드 설정
 */
export interface BollingerBandsConfig extends IndicatorConfig {
  type: "BB";
  /** 기간 (기본: 20) */
  period: number;
  /** 표준편차 배수 (기본: 2) */
  stdDev: number;
}

/**
 * 차트 설정
 */
export interface ChartConfig {
  /** 심볼 */
  symbol: string;
  /** 시간프레임 */
  timeframe: Timeframe;
  /** 활성화된 지표 */
  indicators: IndicatorConfig[];
  /** 다크 모드 */
  darkMode: boolean;
}

/**
 * 차트 데이터
 */
export interface ChartData {
  /** 심볼 */
  symbol: string;
  /** 종목명 */
  name: string;
  /** OHLCV 데이터 */
  candles: OHLCVData[];
  /** 마지막 업데이트 시각 */
  lastUpdated: string;
}

/**
 * 시간프레임 옵션
 */
export const TIMEFRAME_OPTIONS: Array<{ value: Timeframe; label: string }> = [
  { value: "1m", label: "1분" },
  { value: "5m", label: "5분" },
  { value: "15m", label: "15분" },
  { value: "1h", label: "1시간" },
  { value: "4h", label: "4시간" },
  { value: "1d", label: "1일" },
  { value: "1w", label: "1주" },
  { value: "1M", label: "1개월" },
];

/**
 * 지표 옵션
 */
export const INDICATOR_OPTIONS: Array<{
  value: IndicatorType;
  label: string;
  description: string;
}> = [
  { value: "MA", label: "이동평균", description: "Simple Moving Average" },
  { value: "EMA", label: "지수이동평균", description: "Exponential Moving Average" },
  { value: "MACD", label: "MACD", description: "Moving Average Convergence Divergence" },
  { value: "RSI", label: "RSI", description: "Relative Strength Index" },
  { value: "BB", label: "볼린저밴드", description: "Bollinger Bands" },
];
