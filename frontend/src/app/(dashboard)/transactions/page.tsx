"use client";

/**
 * Transactions Page
 *
 * 거래 내역 페이지 - 필터링, 정렬, 페이지네이션, CSV 내보내기
 */

import { useState, useMemo, useCallback } from "react";
import { useQuery } from "@tanstack/react-query";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Skeleton } from "@/components/ui/skeleton";
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table";
import { FilterPanel } from "@/components/features/FilterPanel";
import { formatCurrency, formatNumber } from "@/lib/format";
import { cn } from "@/lib/utils";
import { format } from "date-fns";
import { ko } from "date-fns/locale";
import {
  Download,
  RefreshCw,
  AlertCircle,
  ChevronLeft,
  ChevronRight,
  ArrowUpDown,
  ArrowUp,
  ArrowDown,
} from "lucide-react";
import type {
  Transaction,
  TransactionFilter,
  TransactionSort,
  TransactionResponse,
  TransactionType,
  TransactionStatus,
} from "@/types/transaction";
import {
  TRANSACTION_TYPE_LABELS,
  TRANSACTION_STATUS_LABELS,
  ASSET_TYPE_LABELS,
  CSV_EXPORT_FIELDS,
} from "@/types/transaction";

/**
 * 페이지당 항목 수
 */
const PAGE_SIZE = 100;

/**
 * 목 거래 내역 생성
 */
function generateMockTransactions(count: number): Transaction[] {
  const types: TransactionType[] = ["BUY", "SELL", "DIVIDEND", "DEPOSIT", "WITHDRAWAL"];
  const statuses: TransactionStatus[] = ["COMPLETED", "PENDING", "CANCELLED", "FAILED"];
  const symbols = [
    { symbol: "005930", name: "삼성전자", assetType: "STOCK_KRX" as const },
    { symbol: "AAPL", name: "Apple Inc.", assetType: "STOCK_NYSE" as const },
    { symbol: "BTC", name: "Bitcoin", assetType: "CRYPTO" as const },
  ];

  const transactions: Transaction[] = [];
  const baseDate = new Date();
  baseDate.setMonth(baseDate.getMonth() - 3);

  for (let i = 0; i < count; i++) {
    const type = types[i % types.length];
    const status = statuses[Math.floor(Math.random() * statuses.length)];
    const isCash = type === "DEPOSIT" || type === "WITHDRAWAL";
    const symbolInfo = isCash ? null : symbols[i % symbols.length];
    const date = new Date(baseDate);
    date.setHours(date.getHours() + i * 2);

    transactions.push({
      id: `TRX-${String(i + 1).padStart(6, "0")}`,
      date: date.toISOString(),
      type,
      assetType: isCash ? "CASH" : symbolInfo!.assetType,
      symbol: isCash ? undefined : symbolInfo!.symbol,
      name: isCash ? undefined : symbolInfo!.name,
      quantity: isCash ? undefined : Math.floor(Math.random() * 100) + 1,
      price: isCash ? undefined : Math.floor(Math.random() * 100000) + 10000,
      amount: Math.floor(Math.random() * 10000000) + 100000,
      fee: Math.floor(Math.random() * 1000) + 10,
      currency: symbolInfo?.assetType === "STOCK_NYSE" ? "USD" : "KRW",
      status,
    });
  }

  return transactions.sort((a, b) => new Date(b.date).getTime() - new Date(a.date).getTime());
}

/**
 * 거래 내역 fetcher
 */
async function fetchTransactions(
  filter: TransactionFilter,
  sort: TransactionSort,
  page: number
): Promise<TransactionResponse> {
  // TODO: 실제 API 연동
  const allTransactions = generateMockTransactions(350);

  // 필터링
  let filtered = allTransactions.filter((tx) => {
    if (filter.startDate && new Date(tx.date) < filter.startDate) return false;
    if (filter.endDate && new Date(tx.date) > filter.endDate) return false;
    if (filter.type && tx.type !== filter.type) return false;
    if (filter.assetType && tx.assetType !== filter.assetType) return false;
    if (filter.status && tx.status !== filter.status) return false;
    return true;
  });

  // 정렬
  filtered = filtered.sort((a, b) => {
    let comparison = 0;
    switch (sort.field) {
      case "date":
        comparison = new Date(a.date).getTime() - new Date(b.date).getTime();
        break;
      case "amount":
        comparison = a.amount - b.amount;
        break;
      case "type":
        comparison = a.type.localeCompare(b.type);
        break;
      case "symbol":
        comparison = (a.symbol || "").localeCompare(b.symbol || "");
        break;
    }
    return sort.direction === "desc" ? -comparison : comparison;
  });

  // 페이지네이션
  const totalItems = filtered.length;
  const totalPages = Math.ceil(totalItems / PAGE_SIZE);
  const start = (page - 1) * PAGE_SIZE;
  const transactions = filtered.slice(start, start + PAGE_SIZE);

  return {
    transactions,
    pagination: {
      page,
      pageSize: PAGE_SIZE,
      totalItems,
      totalPages,
    },
  };
}

/**
 * CSV 변환
 */
function transactionsToCSV(transactions: Transaction[]): string {
  const headers = CSV_EXPORT_FIELDS.map((f) => f.label).join(",");
  const rows = transactions.map((tx) => {
    return CSV_EXPORT_FIELDS.map((field) => {
      const value = tx[field.key as keyof Transaction];
      if (value === undefined || value === null) return "";
      if (typeof value === "string" && value.includes(",")) {
        return `"${value}"`;
      }
      return String(value);
    }).join(",");
  });

  return [headers, ...rows].join("\n");
}

/**
 * 로딩 스켈레톤
 */
function TransactionsSkeleton() {
  return (
    <div className="space-y-4" data-testid="transactions-skeleton">
      <Skeleton className="h-20 w-full" />
      <Skeleton className="h-[400px] w-full" />
    </div>
  );
}

/**
 * 에러 상태 컴포넌트
 */
function ErrorState({ message, onRetry }: { message: string; onRetry: () => void }) {
  return (
    <Card className="p-6" data-testid="transactions-error">
      <CardContent className="flex flex-col items-center justify-center py-12">
        <AlertCircle className="h-12 w-12 text-destructive mb-4" />
        <h3 className="text-lg font-semibold mb-2">거래 내역 로딩 실패</h3>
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
 * 거래 유형별 배지 색상
 */
function getTypeBadgeVariant(type: TransactionType): "default" | "secondary" | "destructive" | "outline" {
  switch (type) {
    case "BUY":
      return "default";
    case "SELL":
      return "destructive";
    case "DIVIDEND":
      return "secondary";
    default:
      return "outline";
  }
}

/**
 * 상태별 배지 색상
 */
function getStatusBadgeVariant(status: TransactionStatus): "default" | "secondary" | "destructive" | "outline" {
  switch (status) {
    case "COMPLETED":
      return "default";
    case "PENDING":
      return "secondary";
    case "FAILED":
    case "CANCELLED":
      return "destructive";
    default:
      return "outline";
  }
}

/**
 * Transactions 페이지 컴포넌트
 */
export default function TransactionsPage() {
  // 필터 상태
  const [filter, setFilter] = useState<TransactionFilter>({});

  // 정렬 상태
  const [sort, setSort] = useState<TransactionSort>({
    field: "date",
    direction: "desc",
  });

  // 페이지 상태
  const [page, setPage] = useState(1);

  // 데이터 쿼리
  const { data, isLoading, isError, error, refetch } = useQuery({
    queryKey: ["transactions", filter, sort, page],
    queryFn: () => fetchTransactions(filter, sort, page),
    staleTime: 60 * 1000,
  });

  /**
   * 필터 변경 핸들러
   */
  const handleFilterChange = useCallback((newFilter: TransactionFilter) => {
    setFilter(newFilter);
    setPage(1); // 필터 변경 시 첫 페이지로
  }, []);

  /**
   * 정렬 변경 핸들러
   */
  const handleSortChange = useCallback(
    (field: TransactionSort["field"]) => {
      setSort((prev) => ({
        field,
        direction: prev.field === field && prev.direction === "desc" ? "asc" : "desc",
      }));
    },
    []
  );

  /**
   * CSV 내보내기
   */
  const handleExportCSV = useCallback(async () => {
    if (!data) return;

    // 전체 데이터 가져오기
    const allData = await fetchTransactions(filter, sort, 1);
    const fullData: Transaction[] = [];

    for (let p = 1; p <= allData.pagination.totalPages; p++) {
      const pageData = await fetchTransactions(filter, sort, p);
      fullData.push(...pageData.transactions);
    }

    const csv = transactionsToCSV(fullData);
    const blob = new Blob(["\uFEFF" + csv], { type: "text/csv;charset=utf-8" });
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = `transactions_${format(new Date(), "yyyyMMdd_HHmmss")}.csv`;
    link.click();
    URL.revokeObjectURL(url);
  }, [data, filter, sort]);

  /**
   * 정렬 아이콘
   */
  const getSortIcon = useCallback(
    (field: TransactionSort["field"]) => {
      if (sort.field !== field) {
        return <ArrowUpDown className="ml-1 h-4 w-4" />;
      }
      return sort.direction === "desc" ? (
        <ArrowDown className="ml-1 h-4 w-4" />
      ) : (
        <ArrowUp className="ml-1 h-4 w-4" />
      );
    },
    [sort]
  );

  // 로딩 상태
  if (isLoading) {
    return (
      <div className="container mx-auto px-4 py-6">
        <h1 className="text-2xl font-bold mb-6">거래 내역</h1>
        <TransactionsSkeleton />
      </div>
    );
  }

  // 에러 상태
  if (isError) {
    return (
      <div className="container mx-auto px-4 py-6">
        <h1 className="text-2xl font-bold mb-6">거래 내역</h1>
        <ErrorState
          message={error instanceof Error ? error.message : "알 수 없는 오류"}
          onRetry={() => refetch()}
        />
      </div>
    );
  }

  if (!data) return null;

  const { transactions, pagination } = data;

  return (
    <div className="container mx-auto px-4 py-6">
      {/* 헤더 */}
      <div className="flex items-center justify-between mb-6">
        <h1 className="text-2xl font-bold">거래 내역</h1>
        <div className="flex items-center gap-2">
          <Button
            variant="outline"
            onClick={handleExportCSV}
            data-testid="export-csv-btn"
          >
            <Download className="h-4 w-4 mr-2" />
            CSV 내보내기
          </Button>
          <Button variant="ghost" size="icon" onClick={() => refetch()}>
            <RefreshCw className="h-5 w-5" />
          </Button>
        </div>
      </div>

      {/* 필터 패널 */}
      <FilterPanel
        filter={filter}
        onFilterChange={handleFilterChange}
        className="mb-4"
      />

      {/* 결과 요약 */}
      <div className="flex items-center justify-between mb-4">
        <p className="text-sm text-muted-foreground">
          총 {formatNumber(pagination.totalItems)}건
        </p>
      </div>

      {/* 거래 내역 테이블 */}
      <Card>
        <Table>
          <TableHeader>
            <TableRow>
              <TableHead
                className="cursor-pointer hover:bg-muted/50"
                onClick={() => handleSortChange("date")}
              >
                <div className="flex items-center">
                  거래일시
                  {getSortIcon("date")}
                </div>
              </TableHead>
              <TableHead
                className="cursor-pointer hover:bg-muted/50"
                onClick={() => handleSortChange("type")}
              >
                <div className="flex items-center">
                  유형
                  {getSortIcon("type")}
                </div>
              </TableHead>
              <TableHead>자산</TableHead>
              <TableHead
                className="cursor-pointer hover:bg-muted/50"
                onClick={() => handleSortChange("symbol")}
              >
                <div className="flex items-center">
                  종목
                  {getSortIcon("symbol")}
                </div>
              </TableHead>
              <TableHead className="text-right">수량</TableHead>
              <TableHead className="text-right">단가</TableHead>
              <TableHead
                className="text-right cursor-pointer hover:bg-muted/50"
                onClick={() => handleSortChange("amount")}
              >
                <div className="flex items-center justify-end">
                  금액
                  {getSortIcon("amount")}
                </div>
              </TableHead>
              <TableHead className="text-right">수수료</TableHead>
              <TableHead>상태</TableHead>
            </TableRow>
          </TableHeader>
          <TableBody>
            {transactions.length === 0 ? (
              <TableRow>
                <TableCell colSpan={9} className="text-center py-8 text-muted-foreground">
                  거래 내역이 없습니다
                </TableCell>
              </TableRow>
            ) : (
              transactions.map((tx) => (
                <TableRow key={tx.id} data-testid={`tx-row-${tx.id}`}>
                  <TableCell className="whitespace-nowrap">
                    {format(new Date(tx.date), "yyyy-MM-dd HH:mm", { locale: ko })}
                  </TableCell>
                  <TableCell>
                    <Badge variant={getTypeBadgeVariant(tx.type)}>
                      {TRANSACTION_TYPE_LABELS[tx.type]}
                    </Badge>
                  </TableCell>
                  <TableCell>
                    <span className="text-sm text-muted-foreground">
                      {ASSET_TYPE_LABELS[tx.assetType]}
                    </span>
                  </TableCell>
                  <TableCell>
                    {tx.symbol ? (
                      <div>
                        <p className="font-medium">{tx.symbol}</p>
                        <p className="text-xs text-muted-foreground">{tx.name}</p>
                      </div>
                    ) : (
                      <span className="text-muted-foreground">-</span>
                    )}
                  </TableCell>
                  <TableCell className="text-right">
                    {tx.quantity ? formatNumber(tx.quantity) : "-"}
                  </TableCell>
                  <TableCell className="text-right">
                    {tx.price ? formatCurrency(tx.price, tx.currency) : "-"}
                  </TableCell>
                  <TableCell
                    className={cn(
                      "text-right font-medium",
                      tx.type === "BUY" || tx.type === "WITHDRAWAL" ? "text-red-500" : "text-green-500"
                    )}
                  >
                    {tx.type === "BUY" || tx.type === "WITHDRAWAL" ? "-" : "+"}
                    {formatCurrency(tx.amount, tx.currency)}
                  </TableCell>
                  <TableCell className="text-right text-muted-foreground">
                    {formatCurrency(tx.fee, tx.currency)}
                  </TableCell>
                  <TableCell>
                    <Badge variant={getStatusBadgeVariant(tx.status)}>
                      {TRANSACTION_STATUS_LABELS[tx.status]}
                    </Badge>
                  </TableCell>
                </TableRow>
              ))
            )}
          </TableBody>
        </Table>
      </Card>

      {/* 페이지네이션 */}
      {pagination.totalPages > 1 && (
        <div className="flex items-center justify-center gap-2 mt-4" data-testid="pagination">
          <Button
            variant="outline"
            size="sm"
            onClick={() => setPage((p) => Math.max(1, p - 1))}
            disabled={page === 1}
          >
            <ChevronLeft className="h-4 w-4" />
          </Button>
          <span className="text-sm text-muted-foreground">
            {page} / {pagination.totalPages}
          </span>
          <Button
            variant="outline"
            size="sm"
            onClick={() => setPage((p) => Math.min(pagination.totalPages, p + 1))}
            disabled={page === pagination.totalPages}
          >
            <ChevronRight className="h-4 w-4" />
          </Button>
        </div>
      )}
    </div>
  );
}
