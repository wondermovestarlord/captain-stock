"use client";

/**
 * PortfolioSummaryCard 컴포넌트
 *
 * 포트폴리오 총 자산, 일일/월간 손익을 표시하는 요약 카드
 */

import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { formatCurrency, formatPercent } from "@/lib/format";
import { cn } from "@/lib/utils";
import type { PortfolioSummary } from "@/types/dashboard";
import { TrendingDown, TrendingUp, Wallet } from "lucide-react";

/**
 * PortfolioSummaryCard Props
 */
interface PortfolioSummaryCardProps {
  /** 포트폴리오 요약 데이터 */
  summary: PortfolioSummary;
  /** 추가 CSS 클래스 */
  className?: string;
}

/**
 * 손익 색상 클래스 반환
 *
 * @param value - 손익 값
 * @returns Tailwind CSS 클래스
 */
function getPnlColorClass(value: number): string {
  if (value > 0) return "text-green-500";
  if (value < 0) return "text-red-500";
  return "text-muted-foreground";
}

/**
 * 손익 아이콘 반환
 *
 * @param value - 손익 값
 * @returns 아이콘 컴포넌트
 */
function PnlIcon({ value }: { value: number }) {
  if (value > 0) {
    return <TrendingUp className="h-4 w-4 text-green-500" />;
  }
  if (value < 0) {
    return <TrendingDown className="h-4 w-4 text-red-500" />;
  }
  return null;
}

/**
 * 포트폴리오 요약 카드 컴포넌트
 *
 * @param props - 컴포넌트 props
 * @returns JSX.Element
 *
 * @example
 * ```tsx
 * <PortfolioSummaryCard
 *   summary={{
 *     totalValue: 125000000,
 *     cashBalance: 25000000,
 *     dailyPnl: 1250000,
 *     dailyPnlPercent: 1.02,
 *     monthlyPnl: 5000000,
 *     monthlyPnlPercent: 4.16,
 *     currency: "KRW",
 *   }}
 * />
 * ```
 */
export function PortfolioSummaryCard({
  summary,
  className,
}: PortfolioSummaryCardProps) {
  const { currency } = summary;

  return (
    <Card className={cn("w-full", className)}>
      <CardHeader className="pb-2">
        <CardTitle className="text-sm font-medium text-muted-foreground">
          총 자산
        </CardTitle>
      </CardHeader>
      <CardContent className="space-y-4">
        {/* 총 자산 가치 - 대형 폰트 */}
        <div className="text-center">
          <p
            className="text-4xl font-bold tracking-tight"
            data-testid="total-value"
          >
            {formatCurrency(summary.totalValue, currency)}
          </p>
        </div>

        {/* 일일 손익 */}
        <div className="flex items-center justify-center gap-2">
          <PnlIcon value={summary.dailyPnl} />
          <span
            className={cn("text-lg font-semibold", getPnlColorClass(summary.dailyPnl))}
            data-testid="daily-pnl"
          >
            {formatCurrency(summary.dailyPnl, currency, true)}
          </span>
          <span
            className={cn("text-sm", getPnlColorClass(summary.dailyPnlPercent))}
            data-testid="daily-pnl-percent"
          >
            ({formatPercent(summary.dailyPnlPercent, true)})
          </span>
        </div>

        {/* 현금 잔고 및 월간 손익 */}
        <div className="grid grid-cols-2 gap-4 pt-2 border-t">
          {/* 현금 잔고 */}
          <div className="flex items-center gap-2">
            <Wallet className="h-4 w-4 text-muted-foreground" />
            <div>
              <p className="text-xs text-muted-foreground">현금 잔고</p>
              <p className="text-sm font-medium" data-testid="cash-balance">
                {formatCurrency(summary.cashBalance, currency)}
              </p>
            </div>
          </div>

          {/* 월간 손익 */}
          <div className="flex items-center gap-2">
            <PnlIcon value={summary.monthlyPnl} />
            <div>
              <p className="text-xs text-muted-foreground">월간 손익</p>
              <p
                className={cn("text-sm font-medium", getPnlColorClass(summary.monthlyPnl))}
                data-testid="monthly-pnl"
              >
                {formatPercent(summary.monthlyPnlPercent, true)}
              </p>
            </div>
          </div>
        </div>
      </CardContent>
    </Card>
  );
}

export default PortfolioSummaryCard;
