"use client";

/**
 * Chart Page
 *
 * 종목 상세 차트 페이지 - 캔들스틱 차트, 지표, 시간프레임 선택
 */

import { useState, useMemo, useCallback, use } from "react";
import { useQuery } from "@tanstack/react-query";
import { Card, CardContent } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Skeleton } from "@/components/ui/skeleton";
import { TradingViewChart } from "@/components/charts/TradingViewChart";
import { TimeframeSelector } from "@/components/charts/TimeframeSelector";
import { IndicatorSelector } from "@/components/charts/IndicatorSelector";
import { OrderPanel } from "@/components/features/OrderPanel";
import { formatCurrency, formatPercent, formatNumber } from "@/lib/format";
import { toast } from "sonner";
import { cn } from "@/lib/utils";
import {
  ArrowLeft,
  RefreshCw,
  AlertCircle,
  TrendingUp,
  TrendingDown,
  Star,
} from "lucide-react";
import Link from "next/link";
import type { OHLCVData, Timeframe, IndicatorType, ChartData } from "@/types/chart";

/**
 * 차트 페이지 Props
 */
interface ChartPageProps {
  params: Promise<{ symbol: string }>;
}

/**
 * 목 OHLCV 데이터 생성
 */
function generateMockData(symbol: string, timeframe: Timeframe): ChartData {
  const candles: OHLCVData[] = [];
  let basePrice: number;
  let name: string;

  // 심볼에 따른 기본 설정
  if (symbol.match(/^\d+$/)) {
    // 한국 주식
    basePrice = 70000;
    name = symbol === "005930" ? "삼성전자" : "국내주식";
  } else if (symbol.match(/^[A-Z]+$/)) {
    // 미국 주식/암호화폐
    basePrice = symbol === "BTC" ? 42500 : 185;
    name = symbol === "AAPL" ? "Apple Inc." : symbol === "BTC" ? "Bitcoin" : "US Stock";
  } else {
    basePrice = 100;
    name = symbol;
  }

  // 시간프레임에 따른 캔들 수와 간격
  const intervalMap: Record<Timeframe, { count: number; seconds: number }> = {
    "1m": { count: 60, seconds: 60 },
    "5m": { count: 60, seconds: 300 },
    "15m": { count: 60, seconds: 900 },
    "1h": { count: 48, seconds: 3600 },
    "4h": { count: 48, seconds: 14400 },
    "1d": { count: 60, seconds: 86400 },
    "1w": { count: 52, seconds: 604800 },
    "1M": { count: 24, seconds: 2592000 },
  };

  const { count, seconds } = intervalMap[timeframe];
  const baseTime = Math.floor(Date.now() / 1000) - count * seconds;
  let price = basePrice;

  for (let i = 0; i < count; i++) {
    const volatility = basePrice * 0.02;
    const change = (Math.random() - 0.5) * volatility;
    const open = price;
    const close = price + change;
    const high = Math.max(open, close) + Math.random() * volatility * 0.5;
    const low = Math.min(open, close) - Math.random() * volatility * 0.5;
    const volume = Math.floor(Math.random() * 1000000) + 100000;

    candles.push({
      time: baseTime + i * seconds,
      open: Math.round(open * 100) / 100,
      high: Math.round(high * 100) / 100,
      low: Math.round(low * 100) / 100,
      close: Math.round(close * 100) / 100,
      volume,
    });

    price = close;
  }

  return {
    symbol,
    name,
    candles,
    lastUpdated: new Date().toISOString(),
  };
}

/**
 * 차트 데이터 fetcher
 */
async function fetchChartData(symbol: string, timeframe: Timeframe): Promise<ChartData> {
  // TODO: 실제 API 연동
  return generateMockData(symbol, timeframe);
}

/**
 * 로딩 스켈레톤
 */
function ChartSkeleton() {
  return (
    <div className="space-y-4" data-testid="chart-skeleton">
      <div className="flex justify-between">
        <Skeleton className="h-8 w-32" />
        <Skeleton className="h-8 w-48" />
      </div>
      <Skeleton className="h-[400px] w-full" />
    </div>
  );
}

/**
 * 에러 상태 컴포넌트
 */
function ErrorState({ message, onRetry }: { message: string; onRetry: () => void }) {
  return (
    <Card className="p-6" data-testid="chart-error">
      <CardContent className="flex flex-col items-center justify-center py-12">
        <AlertCircle className="h-12 w-12 text-destructive mb-4" />
        <h3 className="text-lg font-semibold mb-2">차트 로딩 실패</h3>
        <p className="text-muted-foreground text-center mb-4">{message}</p>
        <Button onClick={onRetry} variant="outline">
          <RefreshCw className="h-4 w-4 mr-2" />
          다시 시도
        </Button>
      </CardContent>
    </Card>
  );
}

/**
 * 가격 정보 카드
 */
interface PriceInfoProps {
  data: ChartData;
  currency: "KRW" | "USD";
}

/**
 * 가격 정보 컴포넌트
 */
function PriceInfo({ data, currency }: PriceInfoProps) {
  const lastCandle = data.candles[data.candles.length - 1];
  const firstCandle = data.candles[0];

  if (!lastCandle || !firstCandle) return null;

  const change = lastCandle.close - firstCandle.close;
  const changePercent = (change / firstCandle.close) * 100;
  const isPositive = change >= 0;

  return (
    <div className="flex items-center gap-4">
      {/* 현재가 */}
      <div>
        <p className="text-2xl font-bold" data-testid="current-price">
          {formatCurrency(lastCandle.close, currency)}
        </p>
        <div
          className={cn(
            "flex items-center gap-1 text-sm",
            isPositive ? "text-green-500" : "text-red-500"
          )}
        >
          {isPositive ? (
            <TrendingUp className="h-4 w-4" />
          ) : (
            <TrendingDown className="h-4 w-4" />
          )}
          <span>
            {formatCurrency(Math.abs(change), currency, true)} (
            {formatPercent(changePercent, true)})
          </span>
        </div>
      </div>

      {/* OHLV */}
      <div className="hidden md:flex gap-4 text-sm text-muted-foreground">
        <div>
          <span className="block text-xs">시가</span>
          <span>{formatCurrency(lastCandle.open, currency)}</span>
        </div>
        <div>
          <span className="block text-xs">고가</span>
          <span className="text-green-500">{formatCurrency(lastCandle.high, currency)}</span>
        </div>
        <div>
          <span className="block text-xs">저가</span>
          <span className="text-red-500">{formatCurrency(lastCandle.low, currency)}</span>
        </div>
        <div>
          <span className="block text-xs">거래량</span>
          <span>{formatNumber(lastCandle.volume)}</span>
        </div>
      </div>
    </div>
  );
}

/**
 * 차트 페이지 컴포넌트
 *
 * @param props - 컴포넌트 props
 * @returns JSX.Element
 */
export default function ChartPage({ params }: ChartPageProps) {
  const resolvedParams = use(params);
  const { symbol } = resolvedParams;

  // 상태
  const [timeframe, setTimeframe] = useState<Timeframe>("1h");
  const [indicators, setIndicators] = useState<IndicatorType[]>(["MA"]);
  const [isWatchlisted, setIsWatchlisted] = useState(false);
  const [crosshairPrice, setCrosshairPrice] = useState<number | null>(null);

  // 통화 결정
  const currency: "KRW" | "USD" = useMemo(() => {
    return symbol.match(/^\d+$/) ? "KRW" : "USD";
  }, [symbol]);

  // 차트 데이터 쿼리
  const { data, isLoading, isError, error, refetch } = useQuery({
    queryKey: ["chart", symbol, timeframe],
    queryFn: () => fetchChartData(symbol, timeframe),
    staleTime: 30 * 1000,
    refetchInterval: 10 * 1000, // 10초마다 갱신
  });

  /**
   * 크로스헤어 이동 핸들러
   */
  const handleCrosshairMove = useCallback((price: number | null) => {
    setCrosshairPrice(price);
  }, []);

  /**
   * 워치리스트 토글
   */
  const handleToggleWatchlist = useCallback(() => {
    setIsWatchlisted((prev) => !prev);
    // TODO: API 호출
  }, []);

  /**
   * 로딩 상태
   */
  if (isLoading) {
    return (
      <div className="container mx-auto px-4 py-6">
        <div className="flex items-center gap-4 mb-6">
          <Link href="/market">
            <Button variant="ghost" size="icon">
              <ArrowLeft className="h-5 w-5" />
            </Button>
          </Link>
          <Skeleton className="h-8 w-32" />
        </div>
        <ChartSkeleton />
      </div>
    );
  }

  /**
   * 에러 상태
   */
  if (isError) {
    return (
      <div className="container mx-auto px-4 py-6">
        <div className="flex items-center gap-4 mb-6">
          <Link href="/market">
            <Button variant="ghost" size="icon">
              <ArrowLeft className="h-5 w-5" />
            </Button>
          </Link>
          <h1 className="text-2xl font-bold">{symbol}</h1>
        </div>
        <ErrorState
          message={error instanceof Error ? error.message : "알 수 없는 오류"}
          onRetry={() => refetch()}
        />
      </div>
    );
  }

  if (!data) return null;

  return (
    <div className="container mx-auto px-4 py-6">
      {/* 헤더 */}
      <div className="flex items-center justify-between mb-6">
        <div className="flex items-center gap-4">
          <Link href="/market">
            <Button variant="ghost" size="icon">
              <ArrowLeft className="h-5 w-5" />
            </Button>
          </Link>
          <div>
            <div className="flex items-center gap-2">
              <h1 className="text-2xl font-bold">{symbol}</h1>
              <Badge variant="secondary">{data.name}</Badge>
            </div>
          </div>
        </div>

        <div className="flex items-center gap-2">
          <OrderPanel
            symbol={symbol}
            name={data.name}
            currentPrice={data.candles[data.candles.length - 1]?.close ?? 0}
            currency={currency}
            market={symbol.match(/^\d+$/) ? "KRX" : symbol.match(/^[A-Z]+$/) && symbol.length <= 5 ? "NYSE" : "CRYPTO"}
            cashBalance={10000000}
            holdingQuantity={0}
            onOrderComplete={(orderId) => {
              toast.success("주문이 완료되었습니다", {
                description: `주문번호: ${orderId}`,
              });
            }}
          />
          <Button
            variant="ghost"
            size="icon"
            onClick={handleToggleWatchlist}
            data-testid="watchlist-btn"
          >
            <Star
              className={cn(
                "h-5 w-5",
                isWatchlisted
                  ? "fill-yellow-400 text-yellow-400"
                  : "text-muted-foreground"
              )}
            />
          </Button>
          <Button variant="ghost" size="icon" onClick={() => refetch()}>
            <RefreshCw className="h-5 w-5" />
          </Button>
        </div>
      </div>

      {/* 가격 정보 */}
      <Card className="mb-4">
        <CardContent className="py-4">
          <PriceInfo data={data} currency={currency} />
        </CardContent>
      </Card>

      {/* 차트 컨트롤 */}
      <div className="flex flex-wrap items-center justify-between gap-4 mb-4">
        <TimeframeSelector value={timeframe} onChange={setTimeframe} />
        <IndicatorSelector value={indicators} onChange={setIndicators} />
      </div>

      {/* 차트 */}
      <Card>
        <CardContent className="p-0">
          <TradingViewChart
            data={data.candles}
            symbol={symbol}
            height={500}
            onCrosshairMove={handleCrosshairMove}
          />
        </CardContent>
      </Card>

      {/* 크로스헤어 가격 표시 */}
      {crosshairPrice !== null && (
        <div className="fixed bottom-4 right-4 bg-popover border rounded-lg px-4 py-2 shadow-lg">
          <p className="text-sm font-medium">
            {formatCurrency(crosshairPrice, currency)}
          </p>
        </div>
      )}
    </div>
  );
}
