"use client";

/**
 * Dashboard Page
 *
 * 포트폴리오 요약, 자산 배분, 보유 종목, TOP 시그널을 표시하는 메인 대시보드
 */

import { PortfolioSummaryCard } from "@/components/features/PortfolioSummaryCard";
import { HoldingsTable } from "@/components/features/HoldingsTable";
import { AllocationChart } from "@/components/features/AllocationChart";
import { SignalsList } from "@/components/features/SignalsList";
import { Skeleton } from "@/components/ui/skeleton";
import { Card, CardContent } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { useQuery } from "@tanstack/react-query";
import { RefreshCw, AlertCircle } from "lucide-react";
import type { DashboardData } from "@/types/dashboard";

/**
 * 대시보드 데이터 fetcher
 *
 * TODO: 실제 API 연동 시 교체
 *
 * @returns 대시보드 데이터
 */
async function fetchDashboardData(): Promise<DashboardData> {
  // TODO: 실제 API 엔드포인트로 교체
  // const response = await fetch("/api/dashboard");
  // return response.json();

  // 목업 데이터 반환 (개발용)
  return {
    summary: {
      totalValue: 125000000,
      cashBalance: 25000000,
      dailyPnl: 1250000,
      dailyPnlPercent: 1.02,
      monthlyPnl: 5000000,
      monthlyPnlPercent: 4.16,
      currency: "KRW",
    },
    holdings: [
      {
        id: "h1",
        symbol: "005930",
        name: "삼성전자",
        quantity: 100,
        currentPrice: 72000,
        avgPrice: 68000,
        value: 7200000,
        pnl: 400000,
        pnlPercent: 5.88,
        weight: 5.76,
      },
      {
        id: "h2",
        symbol: "000660",
        name: "SK하이닉스",
        quantity: 50,
        currentPrice: 180000,
        avgPrice: 165000,
        value: 9000000,
        pnl: 750000,
        pnlPercent: 9.09,
        weight: 7.2,
      },
      {
        id: "h3",
        symbol: "035720",
        name: "카카오",
        quantity: 200,
        currentPrice: 42000,
        avgPrice: 45000,
        value: 8400000,
        pnl: -600000,
        pnlPercent: -6.67,
        weight: 6.72,
      },
      {
        id: "h4",
        symbol: "035420",
        name: "NAVER",
        quantity: 30,
        currentPrice: 195000,
        avgPrice: 185000,
        value: 5850000,
        pnl: 300000,
        pnlPercent: 5.41,
        weight: 4.68,
      },
      {
        id: "h5",
        symbol: "051910",
        name: "LG화학",
        quantity: 15,
        currentPrice: 380000,
        avgPrice: 400000,
        value: 5700000,
        pnl: -300000,
        pnlPercent: -5.0,
        weight: 4.56,
      },
    ],
    signals: [
      {
        id: "s1",
        symbol: "005930",
        name: "삼성전자",
        type: "BUY",
        strength: 85,
        reason: "3MA/5MA 골든크로스",
        createdAt: "2026-02-01T09:00:00Z",
      },
      {
        id: "s2",
        symbol: "000660",
        name: "SK하이닉스",
        type: "BUY",
        strength: 78,
        reason: "RSI 과매도 탈출",
        createdAt: "2026-02-01T09:30:00Z",
      },
      {
        id: "s3",
        symbol: "035720",
        name: "카카오",
        type: "SELL",
        strength: 72,
        reason: "MACD 데드크로스",
        createdAt: "2026-02-01T10:00:00Z",
      },
    ],
    allocation: [
      { name: "주식", value: 80000000, percent: 64 },
      { name: "현금", value: 25000000, percent: 20 },
      { name: "암호화폐", value: 20000000, percent: 16 },
    ],
  };
}

/**
 * 로딩 스켈레톤 컴포넌트
 */
function DashboardSkeleton() {
  return (
    <div className="space-y-6" data-testid="dashboard-skeleton">
      {/* 포트폴리오 요약 스켈레톤 */}
      <Card>
        <CardContent className="p-6">
          <Skeleton className="h-4 w-20 mb-4" />
          <Skeleton className="h-10 w-48 mx-auto mb-4" />
          <Skeleton className="h-6 w-32 mx-auto" />
        </CardContent>
      </Card>

      {/* 그리드 스켈레톤 */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <Card>
          <CardContent className="p-6">
            <Skeleton className="h-4 w-24 mb-4" />
            <Skeleton className="h-48 w-full" />
          </CardContent>
        </Card>
        <Card>
          <CardContent className="p-6">
            <Skeleton className="h-4 w-24 mb-4" />
            <div className="space-y-3">
              <Skeleton className="h-16 w-full" />
              <Skeleton className="h-16 w-full" />
              <Skeleton className="h-16 w-full" />
            </div>
          </CardContent>
        </Card>
      </div>

      {/* 테이블 스켈레톤 */}
      <Card>
        <CardContent className="p-6">
          <Skeleton className="h-4 w-24 mb-4" />
          <div className="space-y-2">
            <Skeleton className="h-10 w-full" />
            <Skeleton className="h-10 w-full" />
            <Skeleton className="h-10 w-full" />
          </div>
        </CardContent>
      </Card>
    </div>
  );
}

/**
 * 에러 상태 컴포넌트
 */
interface ErrorStateProps {
  /** 에러 메시지 */
  message: string;
  /** 재시도 핸들러 */
  onRetry: () => void;
}

/**
 * 에러 표시 컴포넌트
 */
function ErrorState({ message, onRetry }: ErrorStateProps) {
  return (
    <Card className="p-6" data-testid="dashboard-error">
      <CardContent className="flex flex-col items-center justify-center py-12">
        <AlertCircle className="h-12 w-12 text-destructive mb-4" />
        <h3 className="text-lg font-semibold mb-2">데이터 로딩 실패</h3>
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
 * 대시보드 페이지 컴포넌트
 *
 * @returns JSX.Element
 *
 * @example
 * ```tsx
 * // app/(dashboard)/page.tsx에서 기본 export
 * export default DashboardPage;
 * ```
 */
export default function DashboardPage() {
  /**
   * 대시보드 데이터 쿼리
   */
  const {
    data,
    isLoading,
    isError,
    error,
    refetch,
  } = useQuery({
    queryKey: ["dashboard"],
    queryFn: fetchDashboardData,
    staleTime: 60 * 1000, // 1분
    refetchInterval: 30 * 1000, // 30초마다 갱신
  });

  /**
   * 로딩 상태
   */
  if (isLoading) {
    return (
      <div className="container mx-auto px-4 py-6">
        <h1 className="text-2xl font-bold mb-6">대시보드</h1>
        <DashboardSkeleton />
      </div>
    );
  }

  /**
   * 에러 상태
   */
  if (isError) {
    return (
      <div className="container mx-auto px-4 py-6">
        <h1 className="text-2xl font-bold mb-6">대시보드</h1>
        <ErrorState
          message={error instanceof Error ? error.message : "알 수 없는 오류가 발생했습니다"}
          onRetry={() => refetch()}
        />
      </div>
    );
  }

  /**
   * 데이터가 없는 경우
   */
  if (!data) {
    return null;
  }

  return (
    <div className="container mx-auto px-4 py-6">
      {/* 페이지 헤더 */}
      <div className="flex items-center justify-between mb-6">
        <h1 className="text-2xl font-bold">대시보드</h1>
        <Button
          variant="ghost"
          size="sm"
          onClick={() => refetch()}
          className="text-muted-foreground"
        >
          <RefreshCw className="h-4 w-4 mr-2" />
          새로고침
        </Button>
      </div>

      <div className="space-y-6">
        {/* 포트폴리오 요약 */}
        <PortfolioSummaryCard summary={data.summary} />

        {/* 자산 배분 차트 + TOP 시그널 (2열 그리드) */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <AllocationChart allocation={data.allocation} />
          <SignalsList signals={data.signals} maxItems={3} />
        </div>

        {/* 보유 종목 테이블 */}
        <HoldingsTable holdings={data.holdings} />
      </div>
    </div>
  );
}
