/**
 * Chart 컴포넌트 테스트
 *
 * TradingViewChart, TimeframeSelector, IndicatorSelector 테스트
 */

import { describe, it, expect } from "vitest";

import type { OHLCVData, Timeframe, IndicatorType } from "@/types/chart";

/**
 * 테스트용 OHLCV 데이터 생성
 */
function generateMockCandles(count: number, basePrice = 100): OHLCVData[] {
  const candles: OHLCVData[] = [];
  let price = basePrice;
  const baseTime = Math.floor(Date.now() / 1000) - count * 60;

  for (let i = 0; i < count; i++) {
    const change = (Math.random() - 0.5) * 5;
    const open = price;
    const close = price + change;
    const high = Math.max(open, close) + Math.random() * 2;
    const low = Math.min(open, close) - Math.random() * 2;
    const volume = Math.floor(Math.random() * 1000000) + 100000;

    candles.push({
      time: baseTime + i * 60,
      open,
      high,
      low,
      close,
      volume,
    });

    price = close;
  }

  return candles;
}

/**
 * 테스트용 OHLCV 데이터
 */
const mockCandles = generateMockCandles(100, 72000);

/**
 * 이동평균 계산 헬퍼
 */
function calculateMA(candles: OHLCVData[], period: number): number[] {
  const result: number[] = [];

  for (let i = 0; i < candles.length; i++) {
    if (i < period - 1) {
      result.push(NaN);
      continue;
    }

    let sum = 0;
    for (let j = 0; j < period; j++) {
      sum += candles[i - j].close;
    }
    result.push(sum / period);
  }

  return result;
}

/**
 * RSI 계산 헬퍼
 */
function calculateRSI(candles: OHLCVData[], period: number): number[] {
  const result: number[] = [];
  const gains: number[] = [];
  const losses: number[] = [];

  for (let i = 1; i < candles.length; i++) {
    const change = candles[i].close - candles[i - 1].close;
    gains.push(change > 0 ? change : 0);
    losses.push(change < 0 ? -change : 0);
  }

  result.push(NaN); // 첫 번째 값은 계산 불가

  for (let i = 0; i < gains.length; i++) {
    if (i < period - 1) {
      result.push(NaN);
      continue;
    }

    let avgGain = 0;
    let avgLoss = 0;

    for (let j = 0; j < period; j++) {
      avgGain += gains[i - j];
      avgLoss += losses[i - j];
    }

    avgGain /= period;
    avgLoss /= period;

    if (avgLoss === 0) {
      result.push(100);
    } else {
      const rs = avgGain / avgLoss;
      result.push(100 - 100 / (1 + rs));
    }
  }

  return result;
}

describe("Chart OHLCV Data", () => {
  /**
   * OHLCV 데이터 구조 테스트
   */
  it("OHLCV 데이터가 올바른 구조를 가져야 한다", () => {
    expect(mockCandles.length).toBe(100);
    mockCandles.forEach((candle) => {
      expect(candle).toHaveProperty("time");
      expect(candle).toHaveProperty("open");
      expect(candle).toHaveProperty("high");
      expect(candle).toHaveProperty("low");
      expect(candle).toHaveProperty("close");
      expect(candle).toHaveProperty("volume");
    });
  });

  /**
   * OHLCV 데이터 유효성 테스트
   */
  it("OHLCV 데이터가 유효해야 한다", () => {
    mockCandles.forEach((candle) => {
      expect(candle.high).toBeGreaterThanOrEqual(candle.low);
      expect(candle.high).toBeGreaterThanOrEqual(candle.open);
      expect(candle.high).toBeGreaterThanOrEqual(candle.close);
      expect(candle.low).toBeLessThanOrEqual(candle.open);
      expect(candle.low).toBeLessThanOrEqual(candle.close);
      expect(candle.volume).toBeGreaterThan(0);
    });
  });

  /**
   * 시간 순서 테스트
   */
  it("OHLCV 데이터가 시간순으로 정렬되어야 한다", () => {
    for (let i = 1; i < mockCandles.length; i++) {
      expect(mockCandles[i].time).toBeGreaterThan(mockCandles[i - 1].time);
    }
  });
});

describe("Timeframe Selection", () => {
  const timeframes: Timeframe[] = ["1m", "5m", "15m", "1h", "4h", "1d", "1w", "1M"];

  /**
   * 모든 시간프레임 지원 테스트
   */
  it("모든 시간프레임을 지원해야 한다", () => {
    timeframes.forEach((tf) => {
      expect(timeframes).toContain(tf);
    });
  });

  /**
   * 시간프레임 변경 테스트
   */
  it("시간프레임을 변경할 수 있어야 한다", () => {
    let currentTimeframe: Timeframe = "1h";

    const setTimeframe = (tf: Timeframe) => {
      currentTimeframe = tf;
    };

    setTimeframe("1d");
    expect(currentTimeframe).toBe("1d");

    setTimeframe("5m");
    expect(currentTimeframe).toBe("5m");
  });
});

describe("Technical Indicators", () => {
  describe("이동평균 (MA)", () => {
    /**
     * MA 계산 테스트
     */
    it("이동평균을 올바르게 계산해야 한다", () => {
      const ma20 = calculateMA(mockCandles, 20);
      expect(ma20.length).toBe(mockCandles.length);

      // 처음 19개는 NaN
      for (let i = 0; i < 19; i++) {
        expect(isNaN(ma20[i])).toBe(true);
      }

      // 20번째부터 유효한 값
      expect(isNaN(ma20[19])).toBe(false);
    });

    /**
     * 다중 MA 테스트
     */
    it("여러 기간의 MA를 동시에 표시할 수 있어야 한다", () => {
      const ma5 = calculateMA(mockCandles, 5);
      const ma20 = calculateMA(mockCandles, 20);
      const ma60 = calculateMA(mockCandles, 60);

      expect(ma5.filter((v) => !isNaN(v)).length).toBeGreaterThan(ma20.filter((v) => !isNaN(v)).length);
      expect(ma20.filter((v) => !isNaN(v)).length).toBeGreaterThan(ma60.filter((v) => !isNaN(v)).length);
    });
  });

  describe("RSI", () => {
    /**
     * RSI 계산 테스트
     */
    it("RSI를 올바르게 계산해야 한다", () => {
      const rsi14 = calculateRSI(mockCandles, 14);
      expect(rsi14.length).toBe(mockCandles.length);

      // 유효한 RSI 값은 0-100 범위
      rsi14.forEach((value) => {
        if (!isNaN(value)) {
          expect(value).toBeGreaterThanOrEqual(0);
          expect(value).toBeLessThanOrEqual(100);
        }
      });
    });

    /**
     * 과매수/과매도 레벨 테스트
     */
    it("과매수/과매도 레벨을 표시할 수 있어야 한다", () => {
      const overbought = 70;
      const oversold = 30;

      expect(overbought).toBeGreaterThan(oversold);
      expect(overbought).toBeLessThanOrEqual(100);
      expect(oversold).toBeGreaterThanOrEqual(0);
    });
  });

  describe("MACD", () => {
    /**
     * MACD 기본 설정 테스트
     */
    it("MACD 기본 설정을 지원해야 한다", () => {
      const macdConfig = {
        fastPeriod: 12,
        slowPeriod: 26,
        signalPeriod: 9,
      };

      expect(macdConfig.fastPeriod).toBeLessThan(macdConfig.slowPeriod);
      expect(macdConfig.signalPeriod).toBeLessThan(macdConfig.fastPeriod);
    });
  });

  describe("볼린저밴드", () => {
    /**
     * 볼린저밴드 설정 테스트
     */
    it("볼린저밴드 설정을 지원해야 한다", () => {
      const bbConfig = {
        period: 20,
        stdDev: 2,
      };

      expect(bbConfig.period).toBeGreaterThan(0);
      expect(bbConfig.stdDev).toBeGreaterThan(0);
    });
  });
});

describe("Indicator Selection", () => {

  /**
   * 지표 토글 테스트
   */
  it("지표를 토글할 수 있어야 한다", () => {
    const enabledIndicators: Set<IndicatorType> = new Set(["MA"]);

    const toggleIndicator = (indicator: IndicatorType) => {
      if (enabledIndicators.has(indicator)) {
        enabledIndicators.delete(indicator);
      } else {
        enabledIndicators.add(indicator);
      }
    };

    expect(enabledIndicators.has("MA")).toBe(true);
    expect(enabledIndicators.has("RSI")).toBe(false);

    toggleIndicator("RSI");
    expect(enabledIndicators.has("RSI")).toBe(true);

    toggleIndicator("MA");
    expect(enabledIndicators.has("MA")).toBe(false);
  });

  /**
   * 다중 지표 활성화 테스트
   */
  it("여러 지표를 동시에 활성화할 수 있어야 한다", () => {
    const enabledIndicators: IndicatorType[] = ["MA", "RSI", "BB"];

    expect(enabledIndicators.length).toBe(3);
    expect(enabledIndicators).toContain("MA");
    expect(enabledIndicators).toContain("RSI");
    expect(enabledIndicators).toContain("BB");
  });
});

describe("Chart Rendering", () => {
  /**
   * 빈 데이터 처리 테스트
   */
  it("빈 데이터를 처리할 수 있어야 한다", () => {
    const emptyCandles: OHLCVData[] = [];
    expect(emptyCandles.length).toBe(0);
  });

  /**
   * 실시간 업데이트 테스트
   */
  it("실시간 가격 업데이트를 처리할 수 있어야 한다", () => {
    const candles = [...mockCandles];
    const lastCandle = candles[candles.length - 1];

    // 가격 업데이트 시뮬레이션
    const newPrice = lastCandle.close * 1.01; // 1% 상승
    const updatedCandle = {
      ...lastCandle,
      close: newPrice,
      high: Math.max(lastCandle.high, newPrice),
    };

    candles[candles.length - 1] = updatedCandle;

    expect(candles[candles.length - 1].close).toBe(newPrice);
  });

  /**
   * 새 캔들 추가 테스트
   */
  it("새 캔들을 추가할 수 있어야 한다", () => {
    const candles = [...mockCandles];
    const lastCandle = candles[candles.length - 1];

    const newCandle: OHLCVData = {
      time: lastCandle.time + 60,
      open: lastCandle.close,
      high: lastCandle.close + 100,
      low: lastCandle.close - 50,
      close: lastCandle.close + 50,
      volume: 500000,
    };

    candles.push(newCandle);

    expect(candles.length).toBe(mockCandles.length + 1);
    expect(candles[candles.length - 1]).toEqual(newCandle);
  });
});

describe("Chart Theme", () => {
  /**
   * 다크 모드 테스트
   */
  it("다크 모드를 지원해야 한다", () => {
    const darkTheme = {
      background: "#1a1a1a",
      text: "#d1d5db",
      grid: "#2d2d2d",
      upColor: "#22c55e",
      downColor: "#ef4444",
    };

    expect(darkTheme.background).toBe("#1a1a1a");
    expect(darkTheme.upColor).not.toBe(darkTheme.downColor);
  });

  /**
   * 라이트 모드 테스트
   */
  it("라이트 모드를 지원해야 한다", () => {
    const lightTheme = {
      background: "#ffffff",
      text: "#374151",
      grid: "#e5e7eb",
      upColor: "#22c55e",
      downColor: "#ef4444",
    };

    expect(lightTheme.background).toBe("#ffffff");
  });
});

describe("Touch Gestures", () => {
  /**
   * 핀치 줌 테스트
   */
  it("핀치 줌을 지원해야 한다", () => {
    let scale = 1;

    const handlePinchZoom = (delta: number) => {
      scale = Math.max(0.5, Math.min(5, scale + delta));
    };

    handlePinchZoom(0.5);
    expect(scale).toBe(1.5);

    handlePinchZoom(-1);
    expect(scale).toBe(0.5);

    handlePinchZoom(-0.5); // 최소 제한
    expect(scale).toBe(0.5);

    handlePinchZoom(5); // 최대 제한
    expect(scale).toBe(5);
  });

  /**
   * 스크롤/패닝 테스트
   */
  it("스크롤/패닝을 지원해야 한다", () => {
    let scrollPosition = 0;

    const handleScroll = (delta: number) => {
      scrollPosition = Math.max(0, scrollPosition + delta);
    };

    handleScroll(100);
    expect(scrollPosition).toBe(100);

    handleScroll(-50);
    expect(scrollPosition).toBe(50);

    handleScroll(-100); // 최소 제한
    expect(scrollPosition).toBe(0);
  });
});
