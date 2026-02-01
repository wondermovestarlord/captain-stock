"use client";

/**
 * Market Explorer Page
 *
 * 시장 탐색 페이지 - 종목 검색, 필터링, 정렬, 워치리스트 관리
 */

import { useState, useMemo, useCallback } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { Card, CardContent } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Skeleton } from "@/components/ui/skeleton";
import { SearchBar } from "@/components/features/SearchBar";
import { MarketTabs } from "@/components/features/MarketTabs";
import { StockTable } from "@/components/features/StockTable";
import {
  RefreshCw,
  AlertCircle,
  Star,
} from "lucide-react";
import type {
  Stock,
  MarketType,
  SortField,
  SortDirection,
  SearchResult,
  MarketPageData,
} from "@/types/market";

/**
 * 목 데이터 fetcher
 *
 * TODO: 실제 API 연동 시 교체
 */
async function fetchMarketData(): Promise<MarketPageData> {
  // 개발용 목업 데이터
  return {
    stocks: [
      {
        symbol: "005930",
        name: "삼성전자",
        market: "KRX",
        price: 72000,
        change: 1500,
        changePercent: 2.13,
        volume: 15000000,
        signalStrength: 85,
        signalType: "BUY",
        currency: "KRW",
        isWatchlisted: true,
      },
      {
        symbol: "000660",
        name: "SK하이닉스",
        market: "KRX",
        price: 180000,
        change: -2000,
        changePercent: -1.1,
        volume: 5000000,
        signalStrength: 45,
        signalType: "SELL",
        currency: "KRW",
        isWatchlisted: false,
      },
      {
        symbol: "035720",
        name: "카카오",
        market: "KRX",
        price: 42000,
        change: 500,
        changePercent: 1.2,
        volume: 3000000,
        signalStrength: null,
        signalType: null,
        currency: "KRW",
        isWatchlisted: false,
      },
      {
        symbol: "035420",
        name: "NAVER",
        market: "KRX",
        price: 195000,
        change: -3000,
        changePercent: -1.52,
        volume: 2000000,
        signalStrength: 62,
        signalType: "HOLD",
        currency: "KRW",
        isWatchlisted: true,
      },
      {
        symbol: "AAPL",
        name: "Apple Inc.",
        market: "NYSE",
        price: 185.5,
        change: 2.35,
        changePercent: 1.28,
        volume: 50000000,
        signalStrength: 78,
        signalType: "BUY",
        currency: "USD",
        isWatchlisted: true,
      },
      {
        symbol: "MSFT",
        name: "Microsoft Corp.",
        market: "NYSE",
        price: 425.0,
        change: -5.2,
        changePercent: -1.21,
        volume: 30000000,
        signalStrength: 55,
        signalType: "HOLD",
        currency: "USD",
        isWatchlisted: false,
      },
      {
        symbol: "GOOGL",
        name: "Alphabet Inc.",
        market: "NYSE",
        price: 175.8,
        change: 3.1,
        changePercent: 1.8,
        volume: 25000000,
        signalStrength: 82,
        signalType: "BUY",
        currency: "USD",
        isWatchlisted: false,
      },
      {
        symbol: "BTC",
        name: "Bitcoin",
        market: "CRYPTO",
        price: 42500.0,
        change: 850.0,
        changePercent: 2.04,
        volume: 25000000000,
        signalStrength: 72,
        signalType: "BUY",
        currency: "USD",
        isWatchlisted: false,
      },
      {
        symbol: "ETH",
        name: "Ethereum",
        market: "CRYPTO",
        price: 2250.0,
        change: -45.0,
        changePercent: -1.96,
        volume: 15000000000,
        signalStrength: 48,
        signalType: "SELL",
        currency: "USD",
        isWatchlisted: true,
      },
    ],
    watchlist: [
      { symbol: "005930", market: "KRX", addedAt: "2026-01-15T09:00:00Z" },
      { symbol: "035420", market: "KRX", addedAt: "2026-01-20T09:00:00Z" },
      { symbol: "AAPL", market: "NYSE", addedAt: "2026-01-22T09:00:00Z" },
      { symbol: "ETH", market: "CRYPTO", addedAt: "2026-01-25T09:00:00Z" },
    ],
    lastUpdated: new Date().toISOString(),
  };
}

/**
 * 검색 제안 생성
 */
function generateSuggestions(stocks: Stock[], query: string): SearchResult[] {
  if (!query.trim()) return [];

  const lowerQuery = query.toLowerCase();
  return stocks
    .filter(
      (s) =>
        s.symbol.toLowerCase().includes(lowerQuery) ||
        s.name.toLowerCase().includes(lowerQuery)
    )
    .slice(0, 8)
    .map((s) => ({
      symbol: s.symbol,
      name: s.name,
      market: s.market,
      matchType: s.symbol.toLowerCase().includes(lowerQuery) ? "symbol" : "name",
    }));
}

/**
 * 종목 필터링
 */
function filterStocks(
  stocks: Stock[],
  market: MarketType,
  query: string,
  showWatchlistOnly: boolean
): Stock[] {
  return stocks.filter((s) => {
    if (s.market !== market) return false;
    if (showWatchlistOnly && !s.isWatchlisted) return false;
    if (query) {
      const lowerQuery = query.toLowerCase();
      if (
        !s.symbol.toLowerCase().includes(lowerQuery) &&
        !s.name.toLowerCase().includes(lowerQuery)
      ) {
        return false;
      }
    }
    return true;
  });
}

/**
 * 종목 정렬
 */
function sortStocks(
  stocks: Stock[],
  field: SortField,
  direction: SortDirection
): Stock[] {
  return [...stocks].sort((a, b) => {
    let comparison = 0;
    switch (field) {
      case "symbol":
        comparison = a.symbol.localeCompare(b.symbol);
        break;
      case "name":
        comparison = a.name.localeCompare(b.name);
        break;
      case "price":
        comparison = a.price - b.price;
        break;
      case "change":
        comparison = a.changePercent - b.changePercent;
        break;
      case "volume":
        comparison = a.volume - b.volume;
        break;
      case "signal":
        comparison = (a.signalStrength ?? 0) - (b.signalStrength ?? 0);
        break;
    }
    return direction === "desc" ? -comparison : comparison;
  });
}

/**
 * 로딩 스켈레톤
 */
function MarketSkeleton() {
  return (
    <div className="space-y-6" data-testid="market-skeleton">
      <Skeleton className="h-10 w-full max-w-md" />
      <Skeleton className="h-12 w-full" />
      <Card>
        <CardContent className="p-6 space-y-4">
          {Array.from({ length: 5 }).map((_, i) => (
            <Skeleton key={i} className="h-12 w-full" />
          ))}
        </CardContent>
      </Card>
    </div>
  );
}

/**
 * 에러 상태 컴포넌트
 */
function ErrorState({
  message,
  onRetry,
}: {
  message: string;
  onRetry: () => void;
}) {
  return (
    <Card className="p-6" data-testid="market-error">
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
 * Market Explorer 페이지 컴포넌트
 *
 * @returns JSX.Element
 */
export default function MarketPage() {
  // 상태 관리
  const [market, setMarket] = useState<MarketType>("KRX");
  const [searchQuery, setSearchQuery] = useState("");
  const [sortField, setSortField] = useState<SortField>("volume");
  const [sortDirection, setSortDirection] = useState<SortDirection>("desc");
  const [showWatchlistOnly, setShowWatchlistOnly] = useState(false);

  const queryClient = useQueryClient();

  /**
   * 마켓 데이터 쿼리
   */
  const { data, isLoading, isError, error, refetch } = useQuery({
    queryKey: ["market", market],
    queryFn: fetchMarketData,
    staleTime: 30 * 1000,
    refetchInterval: 10 * 1000, // 10초마다 실시간 갱신
  });

  /**
   * 워치리스트 토글 뮤테이션
   */
  const toggleWatchlistMutation = useMutation({
    mutationFn: async (symbol: string) => {
      // TODO: 실제 API 호출
      return { symbol };
    },
    onMutate: async (symbol) => {
      await queryClient.cancelQueries({ queryKey: ["market"] });
      const previousData = queryClient.getQueryData<MarketPageData>(["market", market]);

      if (previousData) {
        queryClient.setQueryData<MarketPageData>(["market", market], {
          ...previousData,
          stocks: previousData.stocks.map((s) =>
            s.symbol === symbol ? { ...s, isWatchlisted: !s.isWatchlisted } : s
          ),
        });
      }

      return { previousData };
    },
    onError: (_, __, context) => {
      if (context?.previousData) {
        queryClient.setQueryData(["market", market], context.previousData);
      }
    },
  });

  /**
   * 검색어 변경 핸들러
   */
  const handleSearch = useCallback((query: string) => {
    setSearchQuery(query);
  }, []);

  /**
   * 검색 결과 선택 핸들러
   */
  const handleSelectResult = useCallback((result: SearchResult) => {
    setMarket(result.market);
    setSearchQuery(result.symbol);
  }, []);

  /**
   * 정렬 변경 핸들러
   */
  const handleSort = useCallback(
    (field: SortField) => {
      if (field === sortField) {
        setSortDirection((d) => (d === "asc" ? "desc" : "asc"));
      } else {
        setSortField(field);
        setSortDirection("desc");
      }
    },
    [sortField]
  );

  /**
   * 워치리스트 토글 핸들러
   */
  const handleToggleWatchlist = useCallback(
    (symbol: string) => {
      toggleWatchlistMutation.mutate(symbol);
    },
    [toggleWatchlistMutation]
  );

  /**
   * 종목 데이터 메모이제이션
   */
  const stocks = useMemo(() => data?.stocks ?? [], [data?.stocks]);

  /**
   * 검색 제안 생성
   */
  const suggestions = useMemo(() => {
    if (stocks.length === 0) return [];
    return generateSuggestions(stocks, searchQuery);
  }, [stocks, searchQuery]);

  /**
   * 필터링 및 정렬된 종목 목록
   */
  const filteredStocks = useMemo(() => {
    if (stocks.length === 0) return [];
    const filtered = filterStocks(stocks, market, searchQuery, showWatchlistOnly);
    return sortStocks(filtered, sortField, sortDirection);
  }, [stocks, market, searchQuery, showWatchlistOnly, sortField, sortDirection]);

  /**
   * 로딩 상태
   */
  if (isLoading) {
    return (
      <div className="container mx-auto px-4 py-6">
        <h1 className="text-2xl font-bold mb-6">시장 탐색</h1>
        <MarketSkeleton />
      </div>
    );
  }

  /**
   * 에러 상태
   */
  if (isError) {
    return (
      <div className="container mx-auto px-4 py-6">
        <h1 className="text-2xl font-bold mb-6">시장 탐색</h1>
        <ErrorState
          message={error instanceof Error ? error.message : "알 수 없는 오류"}
          onRetry={() => refetch()}
        />
      </div>
    );
  }

  return (
    <div className="container mx-auto px-4 py-6">
      {/* 페이지 헤더 */}
      <div className="flex items-center justify-between mb-6">
        <h1 className="text-2xl font-bold">시장 탐색</h1>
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
        {/* 검색 바 */}
        <SearchBar
          onSearch={handleSearch}
          onSelect={handleSelectResult}
          suggestions={suggestions}
          placeholder="종목 코드 또는 이름 검색..."
        />

        {/* 시장 탭 */}
        <MarketTabs value={market} onChange={setMarket} />

        {/* 필터 옵션 */}
        <div className="flex items-center gap-4">
          <Button
            variant={showWatchlistOnly ? "default" : "outline"}
            size="sm"
            onClick={() => setShowWatchlistOnly(!showWatchlistOnly)}
            data-testid="watchlist-filter-btn"
          >
            <Star className="h-4 w-4 mr-2" />
            관심종목만
          </Button>
          <span className="text-sm text-muted-foreground">
            {filteredStocks.length}개 종목
          </span>
        </div>

        {/* 종목 테이블 */}
        <StockTable
          stocks={filteredStocks}
          sortField={sortField}
          sortDirection={sortDirection}
          onSort={handleSort}
          onToggleWatchlist={handleToggleWatchlist}
        />
      </div>
    </div>
  );
}
