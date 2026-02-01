"use client";

/**
 * HoldingsTable 컴포넌트
 *
 * 보유 종목 목록을 테이블 형태로 표시
 */

import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { formatKRW, formatPercent, formatNumber } from "@/lib/format";
import { cn } from "@/lib/utils";
import type { Holding } from "@/types/dashboard";

/**
 * HoldingsTable Props
 */
interface HoldingsTableProps {
  /** 보유 종목 목록 */
  holdings: Holding[];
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
 * 보유 종목 테이블 컴포넌트
 *
 * @param props - 컴포넌트 props
 * @returns JSX.Element
 *
 * @example
 * ```tsx
 * <HoldingsTable
 *   holdings={[
 *     {
 *       id: "h1",
 *       symbol: "005930",
 *       name: "삼성전자",
 *       quantity: 100,
 *       currentPrice: 72000,
 *       avgPrice: 68000,
 *       value: 7200000,
 *       pnl: 400000,
 *       pnlPercent: 5.88,
 *       weight: 5.76,
 *     },
 *   ]}
 * />
 * ```
 */
export function HoldingsTable({ holdings, className }: HoldingsTableProps) {
  /**
   * 빈 상태 렌더링
   */
  if (holdings.length === 0) {
    return (
      <Card className={cn("w-full", className)}>
        <CardHeader>
          <CardTitle className="text-sm font-medium">보유 종목</CardTitle>
        </CardHeader>
        <CardContent>
          <div
            className="flex items-center justify-center h-32 text-muted-foreground"
            data-testid="empty-holdings"
          >
            보유 종목이 없습니다
          </div>
        </CardContent>
      </Card>
    );
  }

  return (
    <Card className={cn("w-full", className)}>
      <CardHeader>
        <CardTitle className="text-sm font-medium">
          보유 종목 ({holdings.length})
        </CardTitle>
      </CardHeader>
      <CardContent className="p-0">
        <div className="overflow-x-auto">
          <Table>
            <TableHeader>
              <TableRow>
                <TableHead className="w-[120px]">종목</TableHead>
                <TableHead className="text-right">수량</TableHead>
                <TableHead className="text-right">현재가</TableHead>
                <TableHead className="text-right">평가금액</TableHead>
                <TableHead className="text-right">손익</TableHead>
                <TableHead className="text-right">비중</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {holdings.map((holding) => (
                <TableRow key={holding.id} data-testid={`holding-${holding.symbol}`}>
                  {/* 종목 정보 */}
                  <TableCell>
                    <div>
                      <p className="font-medium">{holding.name}</p>
                      <p className="text-xs text-muted-foreground">
                        {holding.symbol}
                      </p>
                    </div>
                  </TableCell>

                  {/* 수량 */}
                  <TableCell className="text-right">
                    {formatNumber(holding.quantity)}
                  </TableCell>

                  {/* 현재가 */}
                  <TableCell className="text-right">
                    {formatKRW(holding.currentPrice)}
                  </TableCell>

                  {/* 평가금액 */}
                  <TableCell className="text-right font-medium">
                    {formatKRW(holding.value)}
                  </TableCell>

                  {/* 손익 */}
                  <TableCell className="text-right">
                    <div className={cn("font-medium", getPnlColorClass(holding.pnl))}>
                      <p>{formatKRW(holding.pnl)}</p>
                      <p className="text-xs">
                        {formatPercent(holding.pnlPercent, true)}
                      </p>
                    </div>
                  </TableCell>

                  {/* 비중 */}
                  <TableCell className="text-right">
                    <div className="flex items-center justify-end gap-2">
                      <div className="w-16 bg-muted rounded-full h-1.5">
                        <div
                          className="bg-primary h-1.5 rounded-full"
                          style={{ width: `${Math.min(holding.weight, 100)}%` }}
                        />
                      </div>
                      <span className="text-xs text-muted-foreground w-12">
                        {formatPercent(holding.weight, false, 1)}
                      </span>
                    </div>
                  </TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </div>
      </CardContent>
    </Card>
  );
}

export default HoldingsTable;
