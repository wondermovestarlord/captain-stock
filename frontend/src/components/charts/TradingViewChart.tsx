"use client";

/**
 * TradingViewChart 컴포넌트
 *
 * TradingView Lightweight Charts 기반 캔들스틱 차트
 */

import { useEffect, useRef, useCallback } from "react";
import {
  createChart,
  type IChartApi,
  type CandlestickData,
  type Time,
  ColorType,
  CrosshairMode,
  CandlestickSeries,
  HistogramSeries,
} from "lightweight-charts";
import { useTheme } from "next-themes";
import { cn } from "@/lib/utils";
import type { OHLCVData } from "@/types/chart";

/**
 * TradingViewChart Props
 */
interface TradingViewChartProps {
  /** OHLCV 데이터 */
  data: OHLCVData[];
  /** 종목 심볼 */
  symbol: string;
  /** 컨테이너 높이 */
  height?: number;
  /** 추가 CSS 클래스 */
  className?: string;
  /** 실시간 업데이트 콜백 */
  onCrosshairMove?: (price: number | null, time: Time | null) => void;
}

/**
 * 다크 테마 설정
 */
const DARK_THEME = {
  background: "#0a0a0a",
  textColor: "#d1d5db",
  gridColor: "#1f1f1f",
  borderColor: "#2d2d2d",
};

/**
 * 라이트 테마 설정
 */
const LIGHT_THEME = {
  background: "#ffffff",
  textColor: "#374151",
  gridColor: "#f3f4f6",
  borderColor: "#e5e7eb",
};

/**
 * 캔들스틱 색상 설정
 */
const CANDLE_COLORS = {
  upColor: "#22c55e",
  downColor: "#ef4444",
  borderUpColor: "#22c55e",
  borderDownColor: "#ef4444",
  wickUpColor: "#22c55e",
  wickDownColor: "#ef4444",
};

/**
 * OHLCV 데이터를 TradingView 포맷으로 변환
 */
function convertToTVFormat(data: OHLCVData[]): CandlestickData<Time>[] {
  return data.map((candle) => ({
    time: candle.time as Time,
    open: candle.open,
    high: candle.high,
    low: candle.low,
    close: candle.close,
  }));
}

/**
 * TradingView 차트 컴포넌트
 *
 * @param props - 컴포넌트 props
 * @returns JSX.Element
 *
 * @example
 * ```tsx
 * <TradingViewChart
 *   data={ohlcvData}
 *   symbol="005930"
 *   height={400}
 * />
 * ```
 */
export function TradingViewChart({
  data,
  symbol,
  height = 400,
  className,
  onCrosshairMove,
}: TradingViewChartProps) {
  const chartContainerRef = useRef<HTMLDivElement>(null);
  const chartRef = useRef<IChartApi | null>(null);
  // eslint-disable-next-line @typescript-eslint/no-explicit-any
  const candleSeriesRef = useRef<any>(null);
  // eslint-disable-next-line @typescript-eslint/no-explicit-any
  const volumeSeriesRef = useRef<any>(null);
  const { resolvedTheme } = useTheme();
  const isReadyRef = useRef(false);

  /**
   * 차트 초기화
   */
  const initChart = useCallback(() => {
    if (!chartContainerRef.current) return null;

    const isDark = resolvedTheme === "dark";
    const theme = isDark ? DARK_THEME : LIGHT_THEME;

    // 기존 차트 제거
    if (chartRef.current) {
      chartRef.current.remove();
      chartRef.current = null;
    }

    // 차트 생성
    const chart = createChart(chartContainerRef.current, {
      width: chartContainerRef.current.clientWidth,
      height,
      layout: {
        background: { type: ColorType.Solid, color: theme.background },
        textColor: theme.textColor,
      },
      grid: {
        vertLines: { color: theme.gridColor },
        horzLines: { color: theme.gridColor },
      },
      crosshair: {
        mode: CrosshairMode.Normal,
      },
      rightPriceScale: {
        borderColor: theme.borderColor,
      },
      timeScale: {
        borderColor: theme.borderColor,
        timeVisible: true,
        secondsVisible: false,
      },
      handleScroll: {
        vertTouchDrag: false,
      },
    });

    // 캔들스틱 시리즈 추가
    const candleSeries = chart.addSeries(CandlestickSeries, {
      ...CANDLE_COLORS,
    });

    // 거래량 시리즈 추가
    const volumeSeries = chart.addSeries(HistogramSeries, {
      color: "#4b5563",
      priceFormat: {
        type: "volume",
      },
      priceScaleId: "",
    });

    volumeSeries.priceScale().applyOptions({
      scaleMargins: {
        top: 0.8,
        bottom: 0,
      },
    });

    // 크로스헤어 이벤트
    chart.subscribeCrosshairMove((param) => {
      if (!param.time || !param.point) {
        onCrosshairMove?.(null, null);
        return;
      }

      const price = param.seriesData.get(candleSeries);
      if (price && "close" in price) {
        onCrosshairMove?.(price.close, param.time);
      }
    });

    chartRef.current = chart;
    candleSeriesRef.current = candleSeries;
    volumeSeriesRef.current = volumeSeries;
    isReadyRef.current = true;

    return chart;
  }, [height, resolvedTheme, onCrosshairMove]);

  /**
   * 차트 데이터 업데이트
   */
  const updateData = useCallback(() => {
    if (!candleSeriesRef.current || !volumeSeriesRef.current || data.length === 0) {
      return;
    }

    const candleData = convertToTVFormat(data);
    candleSeriesRef.current.setData(candleData);

    const volumeData = data.map((candle) => ({
      time: candle.time as Time,
      value: candle.volume,
      color: candle.close >= candle.open ? "#22c55e50" : "#ef444450",
    }));
    volumeSeriesRef.current.setData(volumeData);

    // 차트 시간 범위 조정
    chartRef.current?.timeScale().fitContent();
  }, [data]);

  /**
   * 차트 초기화 효과
   */
  useEffect(() => {
    const chart = initChart();

    // 차트 생성 후 데이터 업데이트
    if (chart && isReadyRef.current) {
      updateData();
    }

    return () => {
      if (chartRef.current) {
        chartRef.current.remove();
        chartRef.current = null;
        isReadyRef.current = false;
      }
    };
  }, [initChart, updateData]);

  /**
   * 리사이즈 핸들러
   */
  useEffect(() => {
    const handleResize = () => {
      if (chartRef.current && chartContainerRef.current) {
        chartRef.current.applyOptions({
          width: chartContainerRef.current.clientWidth,
        });
      }
    };

    window.addEventListener("resize", handleResize);
    return () => window.removeEventListener("resize", handleResize);
  }, []);

  return (
    <div
      ref={chartContainerRef}
      className={cn("w-full rounded-lg overflow-hidden", className)}
      data-testid={`chart-${symbol}`}
      style={{ height }}
    />
  );
}

export default TradingViewChart;
