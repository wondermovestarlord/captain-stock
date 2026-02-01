"use client";

/**
 * StockTable 컴포넌트
 *
 * 실시간 종목 리스트 테이블
 */

import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { formatCurrency, formatPercent, formatCompactNumber } from "@/lib/format";
import { cn } from "@/lib/utils";
import type { Stock, SortField, SortDirection } from "@/types/market";
import { Star, ArrowUpDown, ArrowUp, ArrowDown, TrendingUp, TrendingDown, Minus } from "lucide-react";

/**
 * StockTable Props
 */
interface StockTableProps {
  /** 종목 목록 */
  stocks: Stock[];
  /** 정렬 필드 */
  sortField: SortField;
  /** 정렬 방향 */
  sortDirection: SortDirection;
  /** 정렬 변경 핸들러 */
  onSort: (field: SortField) => void;
  /** 워치리스트 토글 핸들러 */
  onToggleWatchlist: (symbol: string) => void;
  /** 종목 클릭 핸들러 */
  onStockClick?: (stock: Stock) => void;
  /** 추가 CSS 클래스 */
  className?: string;
}

/**
 * 변동률 색상 클래스
 */
function getChangeColorClass(change: number): string {
  if (change > 0) return "text-green-500";
  if (change < 0) return "text-red-500";
  return "text-muted-foreground";
}

/**
 * 시그널 타입 배지 variant
 */
const SIGNAL_BADGE_VARIANTS = {
  BUY: "default" as const,
  SELL: "destructive" as const,
  HOLD: "secondary" as const,
};

/**
 * 시그널 타입 텍스트
 */
const SIGNAL_TYPE_TEXT = {
  BUY: "매수",
  SELL: "매도",
  HOLD: "관망",
};

/**
 * 정렬 아이콘 컴포넌트
 */
function SortIcon({
  field,
  currentField,
  direction,
}: {
  field: SortField;
  currentField: SortField;
  direction: SortDirection;
}) {
  if (field !== currentField) {
    return <ArrowUpDown className="ml-1 h-3 w-3" />;
  }
  return direction === "asc" ? (
    <ArrowUp className="ml-1 h-3 w-3" />
  ) : (
    <ArrowDown className="ml-1 h-3 w-3" />
  );
}

/**
 * 변동 아이콘 컴포넌트
 */
function ChangeIcon({ change }: { change: number }) {
  if (change > 0) return <TrendingUp className="h-3 w-3" />;
  if (change < 0) return <TrendingDown className="h-3 w-3" />;
  return <Minus className="h-3 w-3" />;
}

/**
 * 정렬 가능한 헤더
 */
interface SortableHeaderProps {
  field: SortField;
  label: string;
  currentField: SortField;
  direction: SortDirection;
  onSort: (field: SortField) => void;
  className?: string;
}

/**
 * 정렬 가능한 헤더 컴포넌트
 */
function SortableHeader({
  field,
  label,
  currentField,
  direction,
  onSort,
  className,
}: SortableHeaderProps) {
  return (
    <TableHead className={className}>
      <Button
        variant="ghost"
        size="sm"
        className="-ml-3 h-8 data-[state=open]:bg-accent"
        onClick={() => onSort(field)}
      >
        {label}
        <SortIcon field={field} currentField={currentField} direction={direction} />
      </Button>
    </TableHead>
  );
}

/**
 * 종목 테이블 컴포넌트
 *
 * @param props - 컴포넌트 props
 * @returns JSX.Element
 *
 * @example
 * ```tsx
 * <StockTable
 *   stocks={stocks}
 *   sortField="price"
 *   sortDirection="desc"
 *   onSort={(field) => setSortField(field)}
 *   onToggleWatchlist={(symbol) => toggleWatchlist(symbol)}
 * />
 * ```
 */
export function StockTable({
  stocks,
  sortField,
  sortDirection,
  onSort,
  onToggleWatchlist,
  onStockClick,
  className,
}: StockTableProps) {
  /**
   * 빈 상태 렌더링
   */
  if (stocks.length === 0) {
    return (
      <Card className={cn("w-full", className)}>
        <CardHeader>
          <CardTitle className="text-sm font-medium">종목 목록</CardTitle>
        </CardHeader>
        <CardContent>
          <div
            className="flex items-center justify-center h-32 text-muted-foreground"
            data-testid="empty-stocks"
          >
            종목이 없습니다
          </div>
        </CardContent>
      </Card>
    );
  }

  return (
    <Card className={cn("w-full", className)}>
      <CardContent className="p-0">
        <div className="overflow-x-auto">
          <Table>
            <TableHeader>
              <TableRow>
                {/* 워치리스트 */}
                <TableHead className="w-[40px]"></TableHead>
                {/* 종목 */}
                <SortableHeader
                  field="symbol"
                  label="종목"
                  currentField={sortField}
                  direction={sortDirection}
                  onSort={onSort}
                  className="w-[140px]"
                />
                {/* 현재가 */}
                <SortableHeader
                  field="price"
                  label="현재가"
                  currentField={sortField}
                  direction={sortDirection}
                  onSort={onSort}
                  className="text-right"
                />
                {/* 변동률 */}
                <SortableHeader
                  field="change"
                  label="변동"
                  currentField={sortField}
                  direction={sortDirection}
                  onSort={onSort}
                  className="text-right"
                />
                {/* 거래량 */}
                <SortableHeader
                  field="volume"
                  label="거래량"
                  currentField={sortField}
                  direction={sortDirection}
                  onSort={onSort}
                  className="text-right"
                />
                {/* AI 시그널 */}
                <SortableHeader
                  field="signal"
                  label="AI 시그널"
                  currentField={sortField}
                  direction={sortDirection}
                  onSort={onSort}
                  className="text-center"
                />
              </TableRow>
            </TableHeader>
            <TableBody>
              {stocks.map((stock) => (
                <TableRow
                  key={`${stock.market}-${stock.symbol}`}
                  className={cn(
                    "cursor-pointer hover:bg-muted/50",
                    onStockClick && "cursor-pointer"
                  )}
                  onClick={() => onStockClick?.(stock)}
                  data-testid={`stock-row-${stock.symbol}`}
                >
                  {/* 워치리스트 버튼 */}
                  <TableCell className="w-[40px]">
                    <Button
                      variant="ghost"
                      size="icon"
                      className="h-8 w-8"
                      onClick={(e) => {
                        e.stopPropagation();
                        onToggleWatchlist(stock.symbol);
                      }}
                      data-testid={`watchlist-btn-${stock.symbol}`}
                    >
                      <Star
                        className={cn(
                          "h-4 w-4",
                          stock.isWatchlisted
                            ? "fill-yellow-400 text-yellow-400"
                            : "text-muted-foreground"
                        )}
                      />
                    </Button>
                  </TableCell>

                  {/* 종목 정보 */}
                  <TableCell>
                    <div>
                      <p className="font-medium">{stock.symbol}</p>
                      <p className="text-xs text-muted-foreground truncate max-w-[100px]">
                        {stock.name}
                      </p>
                    </div>
                  </TableCell>

                  {/* 현재가 */}
                  <TableCell className="text-right font-medium">
                    {formatCurrency(stock.price, stock.currency)}
                  </TableCell>

                  {/* 변동 */}
                  <TableCell className="text-right">
                    <div
                      className={cn(
                        "flex items-center justify-end gap-1",
                        getChangeColorClass(stock.changePercent)
                      )}
                    >
                      <ChangeIcon change={stock.changePercent} />
                      <span>{formatPercent(stock.changePercent, true)}</span>
                    </div>
                  </TableCell>

                  {/* 거래량 */}
                  <TableCell className="text-right text-muted-foreground">
                    {formatCompactNumber(stock.volume)}
                  </TableCell>

                  {/* AI 시그널 */}
                  <TableCell className="text-center">
                    {stock.signalType ? (
                      <div className="flex flex-col items-center gap-1">
                        <Badge
                          variant={SIGNAL_BADGE_VARIANTS[stock.signalType]}
                          className="text-xs"
                        >
                          {SIGNAL_TYPE_TEXT[stock.signalType]}
                        </Badge>
                        <span className="text-xs text-muted-foreground">
                          {stock.signalStrength}%
                        </span>
                      </div>
                    ) : (
                      <span className="text-xs text-muted-foreground">-</span>
                    )}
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

export default StockTable;
