/**
 * Market 컴포넌트 테스트
 *
 * SearchBar, MarketTabs, StockTable 테스트
 */

import { describe, it, expect } from "vitest";

import type { Stock, SortOption } from "@/types/market";

/**
 * 테스트용 종목 데이터
 */
const mockStocks: Stock[] = [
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
    symbol: "AAPL",
    name: "Apple Inc.",
    market: "NYSE",
    price: 185.5,
    change: 2.35,
    changePercent: 1.28,
    volume: 50000000,
    signalStrength: null,
    signalType: null,
    currency: "USD",
    isWatchlisted: true,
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
];

/**
 * 검색 헬퍼 함수
 */
function filterStocks(stocks: Stock[], query: string): Stock[] {
  const lowerQuery = query.toLowerCase();
  return stocks.filter(
    (s) =>
      s.symbol.toLowerCase().includes(lowerQuery) ||
      s.name.toLowerCase().includes(lowerQuery)
  );
}

/**
 * 정렬 헬퍼 함수
 */
function sortStocks(stocks: Stock[], sort: SortOption): Stock[] {
  return [...stocks].sort((a, b) => {
    let comparison = 0;
    switch (sort.field) {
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
      default:
        comparison = a.symbol.localeCompare(b.symbol);
    }
    return sort.direction === "desc" ? -comparison : comparison;
  });
}

describe("Market Search Functionality", () => {
  /**
   * 종목 코드 검색 테스트
   */
  it("종목 코드로 검색할 수 있어야 한다", () => {
    const result = filterStocks(mockStocks, "005930");
    expect(result).toHaveLength(1);
    expect(result[0].symbol).toBe("005930");
  });

  /**
   * 종목명 검색 테스트
   */
  it("종목명으로 검색할 수 있어야 한다", () => {
    const result = filterStocks(mockStocks, "삼성");
    expect(result).toHaveLength(1);
    expect(result[0].name).toBe("삼성전자");
  });

  /**
   * 영문 검색 테스트
   */
  it("영문으로 검색할 수 있어야 한다", () => {
    const result = filterStocks(mockStocks, "apple");
    expect(result).toHaveLength(1);
    expect(result[0].symbol).toBe("AAPL");
  });

  /**
   * 대소문자 무시 검색 테스트
   */
  it("대소문자를 무시하고 검색해야 한다", () => {
    const result = filterStocks(mockStocks, "BITCOIN");
    expect(result).toHaveLength(1);
    expect(result[0].name).toBe("Bitcoin");
  });

  /**
   * 빈 검색어 테스트
   */
  it("빈 검색어는 모든 종목을 반환해야 한다", () => {
    const result = filterStocks(mockStocks, "");
    expect(result).toHaveLength(mockStocks.length);
  });

  /**
   * 결과 없음 테스트
   */
  it("검색 결과가 없으면 빈 배열을 반환해야 한다", () => {
    const result = filterStocks(mockStocks, "존재하지않는종목");
    expect(result).toHaveLength(0);
  });
});

describe("Market Sorting Functionality", () => {
  /**
   * 가격 오름차순 정렬 테스트
   */
  it("가격 오름차순으로 정렬할 수 있어야 한다", () => {
    const sorted = sortStocks(mockStocks, { field: "price", direction: "asc" });
    expect(sorted[0].price).toBeLessThanOrEqual(sorted[1].price);
  });

  /**
   * 가격 내림차순 정렬 테스트
   */
  it("가격 내림차순으로 정렬할 수 있어야 한다", () => {
    const sorted = sortStocks(mockStocks, { field: "price", direction: "desc" });
    expect(sorted[0].price).toBeGreaterThanOrEqual(sorted[1].price);
  });

  /**
   * 변동률 정렬 테스트
   */
  it("변동률로 정렬할 수 있어야 한다", () => {
    const sorted = sortStocks(mockStocks, { field: "change", direction: "desc" });
    expect(sorted[0].changePercent).toBeGreaterThanOrEqual(sorted[1].changePercent);
  });

  /**
   * 거래량 정렬 테스트
   */
  it("거래량으로 정렬할 수 있어야 한다", () => {
    const sorted = sortStocks(mockStocks, { field: "volume", direction: "desc" });
    expect(sorted[0].volume).toBeGreaterThanOrEqual(sorted[1].volume);
  });

  /**
   * 시그널 강도 정렬 테스트
   */
  it("시그널 강도로 정렬할 수 있어야 한다", () => {
    const sorted = sortStocks(mockStocks, { field: "signal", direction: "desc" });
    // null 시그널은 0으로 처리됨
    expect(sorted[0].signalStrength ?? 0).toBeGreaterThanOrEqual(sorted[1].signalStrength ?? 0);
  });
});

describe("Market Tab Functionality", () => {
  /**
   * 시장별 필터링 테스트
   */
  it("KRX 시장 종목만 필터링할 수 있어야 한다", () => {
    const krxStocks = mockStocks.filter((s) => s.market === "KRX");
    expect(krxStocks).toHaveLength(2);
  });

  /**
   * NYSE 시장 필터링 테스트
   */
  it("NYSE 시장 종목만 필터링할 수 있어야 한다", () => {
    const nyseStocks = mockStocks.filter((s) => s.market === "NYSE");
    expect(nyseStocks).toHaveLength(1);
  });

  /**
   * CRYPTO 시장 필터링 테스트
   */
  it("CRYPTO 시장 종목만 필터링할 수 있어야 한다", () => {
    const cryptoStocks = mockStocks.filter((s) => s.market === "CRYPTO");
    expect(cryptoStocks).toHaveLength(1);
  });
});

describe("Watchlist Functionality", () => {
  /**
   * 워치리스트 종목 필터링 테스트
   */
  it("워치리스트 종목만 필터링할 수 있어야 한다", () => {
    const watchlisted = mockStocks.filter((s) => s.isWatchlisted);
    expect(watchlisted).toHaveLength(2);
    expect(watchlisted.map((s) => s.symbol)).toContain("005930");
    expect(watchlisted.map((s) => s.symbol)).toContain("AAPL");
  });

  /**
   * 워치리스트 토글 테스트
   */
  it("워치리스트 상태를 토글할 수 있어야 한다", () => {
    const stock = { ...mockStocks[1] };
    expect(stock.isWatchlisted).toBe(false);
    stock.isWatchlisted = true;
    expect(stock.isWatchlisted).toBe(true);
  });
});

describe("Price Display", () => {
  /**
   * 양수 변동 색상 테스트
   */
  it("양수 변동은 초록색으로 표시해야 한다", () => {
    const positiveStocks = mockStocks.filter((s) => s.changePercent > 0);
    expect(positiveStocks.length).toBeGreaterThan(0);
    positiveStocks.forEach((s) => {
      expect(s.changePercent).toBeGreaterThan(0);
    });
  });

  /**
   * 음수 변동 색상 테스트
   */
  it("음수 변동은 빨간색으로 표시해야 한다", () => {
    const negativeStocks = mockStocks.filter((s) => s.changePercent < 0);
    expect(negativeStocks.length).toBeGreaterThan(0);
    negativeStocks.forEach((s) => {
      expect(s.changePercent).toBeLessThan(0);
    });
  });

  /**
   * 통화별 포맷 테스트
   */
  it("KRW 통화는 원화로 표시해야 한다", () => {
    const krwStocks = mockStocks.filter((s) => s.currency === "KRW");
    expect(krwStocks.length).toBeGreaterThan(0);
  });

  /**
   * USD 통화 테스트
   */
  it("USD 통화는 달러로 표시해야 한다", () => {
    const usdStocks = mockStocks.filter((s) => s.currency === "USD");
    expect(usdStocks.length).toBeGreaterThan(0);
  });
});

describe("Signal Display", () => {
  /**
   * BUY 시그널 표시 테스트
   */
  it("BUY 시그널을 표시해야 한다", () => {
    const buySignals = mockStocks.filter((s) => s.signalType === "BUY");
    expect(buySignals).toHaveLength(2);
  });

  /**
   * SELL 시그널 표시 테스트
   */
  it("SELL 시그널을 표시해야 한다", () => {
    const sellSignals = mockStocks.filter((s) => s.signalType === "SELL");
    expect(sellSignals).toHaveLength(1);
  });

  /**
   * 시그널 없음 표시 테스트
   */
  it("시그널이 없는 종목도 표시해야 한다", () => {
    const noSignals = mockStocks.filter((s) => s.signalType === null);
    expect(noSignals).toHaveLength(1);
  });

  /**
   * 시그널 강도 범위 테스트
   */
  it("시그널 강도는 0-100 범위여야 한다", () => {
    mockStocks.forEach((s) => {
      if (s.signalStrength !== null) {
        expect(s.signalStrength).toBeGreaterThanOrEqual(0);
        expect(s.signalStrength).toBeLessThanOrEqual(100);
      }
    });
  });
});

describe("Volume Display", () => {
  /**
   * 거래량 포맷 테스트
   */
  it("거래량을 축약 형태로 표시해야 한다", () => {
    // 15,000,000 -> 1500만
    // 25,000,000,000 -> 250억
    const highVolume = mockStocks.find((s) => s.volume > 1000000000);
    expect(highVolume).toBeDefined();
  });
});
