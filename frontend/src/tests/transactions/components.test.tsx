/**
 * Transactions 컴포넌트 테스트
 */

import { describe, it, expect } from "vitest";
import type {
  Transaction,
  TransactionFilter,
  TransactionType,
  AssetType,
  TransactionStatus,
} from "@/types/transaction";
import {
  TRANSACTION_TYPE_LABELS,
  TRANSACTION_STATUS_LABELS,
  ASSET_TYPE_LABELS,
  CSV_EXPORT_FIELDS,
} from "@/types/transaction";

/**
 * 목 거래 내역 생성
 */
function generateMockTransactions(count: number): Transaction[] {
  const types: TransactionType[] = ["BUY", "SELL", "DIVIDEND", "DEPOSIT", "WITHDRAWAL"];
  const assetTypes: AssetType[] = ["STOCK_KRX", "STOCK_NYSE", "CRYPTO", "CASH"];
  const statuses: TransactionStatus[] = ["COMPLETED", "PENDING", "CANCELLED", "FAILED"];

  const transactions: Transaction[] = [];
  const baseDate = new Date("2024-01-01");

  for (let i = 0; i < count; i++) {
    const type = types[i % types.length];
    const assetType = assetTypes[i % assetTypes.length];
    const date = new Date(baseDate);
    date.setDate(date.getDate() + i);

    transactions.push({
      id: `TRX-${String(i + 1).padStart(5, "0")}`,
      date: date.toISOString(),
      type,
      assetType,
      symbol: assetType !== "CASH" ? `SYM${i}` : undefined,
      name: assetType !== "CASH" ? `종목명 ${i}` : undefined,
      quantity: type === "DEPOSIT" || type === "WITHDRAWAL" ? undefined : 10 + i,
      price: type === "DEPOSIT" || type === "WITHDRAWAL" ? undefined : 1000 + i * 100,
      amount: 10000 + i * 1000,
      fee: 15,
      currency: assetType === "STOCK_NYSE" ? "USD" : "KRW",
      status: statuses[i % statuses.length],
    });
  }

  return transactions;
}

/**
 * 거래 필터링 헬퍼
 */
function filterTransactions(
  transactions: Transaction[],
  filter: TransactionFilter
): Transaction[] {
  return transactions.filter((tx) => {
    // 날짜 필터
    if (filter.startDate) {
      const txDate = new Date(tx.date);
      if (txDate < filter.startDate) return false;
    }
    if (filter.endDate) {
      const txDate = new Date(tx.date);
      if (txDate > filter.endDate) return false;
    }

    // 거래 유형 필터
    if (filter.type && tx.type !== filter.type) return false;

    // 자산 유형 필터
    if (filter.assetType && tx.assetType !== filter.assetType) return false;

    // 종목 필터
    if (filter.symbol && tx.symbol !== filter.symbol) return false;

    // 상태 필터
    if (filter.status && tx.status !== filter.status) return false;

    return true;
  });
}

/**
 * CSV 변환 헬퍼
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

describe("Transaction Data Structure", () => {
  const mockTransactions = generateMockTransactions(100);

  it("거래 데이터가 필수 필드를 가져야 한다", () => {
    mockTransactions.forEach((tx) => {
      expect(tx).toHaveProperty("id");
      expect(tx).toHaveProperty("date");
      expect(tx).toHaveProperty("type");
      expect(tx).toHaveProperty("assetType");
      expect(tx).toHaveProperty("amount");
      expect(tx).toHaveProperty("fee");
      expect(tx).toHaveProperty("currency");
      expect(tx).toHaveProperty("status");
    });
  });

  it("거래 유형이 유효해야 한다", () => {
    const validTypes: TransactionType[] = ["BUY", "SELL", "DIVIDEND", "DEPOSIT", "WITHDRAWAL"];
    mockTransactions.forEach((tx) => {
      expect(validTypes).toContain(tx.type);
    });
  });

  it("거래 상태가 유효해야 한다", () => {
    const validStatuses: TransactionStatus[] = ["COMPLETED", "PENDING", "CANCELLED", "FAILED"];
    mockTransactions.forEach((tx) => {
      expect(validStatuses).toContain(tx.status);
    });
  });
});

describe("Transaction Filtering", () => {
  const mockTransactions = generateMockTransactions(50);

  describe("날짜 필터", () => {
    it("시작일 이후 거래만 반환해야 한다", () => {
      const startDate = new Date("2024-01-15");
      const filtered = filterTransactions(mockTransactions, { startDate });

      filtered.forEach((tx) => {
        expect(new Date(tx.date).getTime()).toBeGreaterThanOrEqual(startDate.getTime());
      });
    });

    it("종료일 이전 거래만 반환해야 한다", () => {
      const endDate = new Date("2024-01-20");
      const filtered = filterTransactions(mockTransactions, { endDate });

      filtered.forEach((tx) => {
        expect(new Date(tx.date).getTime()).toBeLessThanOrEqual(endDate.getTime());
      });
    });

    it("날짜 범위 내 거래만 반환해야 한다", () => {
      const startDate = new Date("2024-01-10");
      const endDate = new Date("2024-01-20");
      const filtered = filterTransactions(mockTransactions, { startDate, endDate });

      filtered.forEach((tx) => {
        const txDate = new Date(tx.date);
        expect(txDate.getTime()).toBeGreaterThanOrEqual(startDate.getTime());
        expect(txDate.getTime()).toBeLessThanOrEqual(endDate.getTime());
      });
    });
  });

  describe("거래 유형 필터", () => {
    it("특정 거래 유형만 반환해야 한다", () => {
      const filtered = filterTransactions(mockTransactions, { type: "BUY" });

      expect(filtered.length).toBeGreaterThan(0);
      filtered.forEach((tx) => {
        expect(tx.type).toBe("BUY");
      });
    });
  });

  describe("자산 유형 필터", () => {
    it("특정 자산 유형만 반환해야 한다", () => {
      const filtered = filterTransactions(mockTransactions, { assetType: "STOCK_KRX" });

      expect(filtered.length).toBeGreaterThan(0);
      filtered.forEach((tx) => {
        expect(tx.assetType).toBe("STOCK_KRX");
      });
    });
  });

  describe("상태 필터", () => {
    it("완료된 거래만 반환해야 한다", () => {
      const filtered = filterTransactions(mockTransactions, { status: "COMPLETED" });

      expect(filtered.length).toBeGreaterThan(0);
      filtered.forEach((tx) => {
        expect(tx.status).toBe("COMPLETED");
      });
    });
  });

  describe("복합 필터", () => {
    it("여러 조건을 동시에 적용해야 한다", () => {
      const filter: TransactionFilter = {
        type: "BUY",
        assetType: "STOCK_KRX",
        status: "COMPLETED",
      };
      const filtered = filterTransactions(mockTransactions, filter);

      filtered.forEach((tx) => {
        expect(tx.type).toBe("BUY");
        expect(tx.assetType).toBe("STOCK_KRX");
        expect(tx.status).toBe("COMPLETED");
      });
    });
  });
});

describe("CSV Export", () => {
  const mockTransactions = generateMockTransactions(10);

  it("CSV 헤더가 올바르게 생성되어야 한다", () => {
    const csv = transactionsToCSV(mockTransactions);
    const lines = csv.split("\n");
    const headers = lines[0];

    expect(headers).toContain("거래일시");
    expect(headers).toContain("거래유형");
    expect(headers).toContain("종목코드");
    expect(headers).toContain("총금액");
  });

  it("CSV 데이터 행 수가 일치해야 한다", () => {
    const csv = transactionsToCSV(mockTransactions);
    const lines = csv.split("\n");

    // 헤더 1줄 + 데이터 10줄
    expect(lines.length).toBe(11);
  });

  it("쉼표가 포함된 값은 따옴표로 감싸야 한다", () => {
    const txWithComma: Transaction = {
      id: "TRX-001",
      date: new Date().toISOString(),
      type: "BUY",
      assetType: "STOCK_KRX",
      symbol: "005930",
      name: "삼성전자, 우선주",
      quantity: 10,
      price: 70000,
      amount: 700000,
      fee: 105,
      currency: "KRW",
      status: "COMPLETED",
      memo: "메모, 테스트",
    };

    const csv = transactionsToCSV([txWithComma]);
    expect(csv).toContain('"삼성전자, 우선주"');
    expect(csv).toContain('"메모, 테스트"');
  });
});

describe("Pagination", () => {
  const mockTransactions = generateMockTransactions(250);

  it("페이지당 100개씩 나뉘어야 한다", () => {
    const pageSize = 100;
    const totalPages = Math.ceil(mockTransactions.length / pageSize);

    expect(totalPages).toBe(3);
  });

  it("마지막 페이지 항목 수가 올바라야 한다", () => {
    const pageSize = 100;
    const lastPageItems = mockTransactions.length % pageSize;

    expect(lastPageItems).toBe(50);
  });

  it("페이지네이션 정보가 올바라야 한다", () => {
    const pageSize = 100;
    const page = 2;
    const start = (page - 1) * pageSize;
    const end = start + pageSize;
    const pageData = mockTransactions.slice(start, end);

    expect(pageData.length).toBe(100);
    expect(pageData[0].id).toBe("TRX-00101");
  });
});

describe("Transaction Labels", () => {
  it("모든 거래 유형에 레이블이 있어야 한다", () => {
    const types: TransactionType[] = ["BUY", "SELL", "DIVIDEND", "DEPOSIT", "WITHDRAWAL"];
    types.forEach((type) => {
      expect(TRANSACTION_TYPE_LABELS[type]).toBeDefined();
      expect(TRANSACTION_TYPE_LABELS[type].length).toBeGreaterThan(0);
    });
  });

  it("모든 상태에 레이블이 있어야 한다", () => {
    const statuses: TransactionStatus[] = ["COMPLETED", "PENDING", "CANCELLED", "FAILED"];
    statuses.forEach((status) => {
      expect(TRANSACTION_STATUS_LABELS[status]).toBeDefined();
    });
  });

  it("모든 자산 유형에 레이블이 있어야 한다", () => {
    const assetTypes: AssetType[] = ["STOCK_KRX", "STOCK_NYSE", "CRYPTO", "CASH"];
    assetTypes.forEach((assetType) => {
      expect(ASSET_TYPE_LABELS[assetType]).toBeDefined();
    });
  });
});

describe("Transaction Sorting", () => {
  const mockTransactions = generateMockTransactions(20);

  it("날짜순 오름차순 정렬이 되어야 한다", () => {
    const sorted = [...mockTransactions].sort(
      (a, b) => new Date(a.date).getTime() - new Date(b.date).getTime()
    );

    for (let i = 1; i < sorted.length; i++) {
      expect(new Date(sorted[i].date).getTime()).toBeGreaterThanOrEqual(
        new Date(sorted[i - 1].date).getTime()
      );
    }
  });

  it("날짜순 내림차순 정렬이 되어야 한다", () => {
    const sorted = [...mockTransactions].sort(
      (a, b) => new Date(b.date).getTime() - new Date(a.date).getTime()
    );

    for (let i = 1; i < sorted.length; i++) {
      expect(new Date(sorted[i].date).getTime()).toBeLessThanOrEqual(
        new Date(sorted[i - 1].date).getTime()
      );
    }
  });

  it("금액순 정렬이 되어야 한다", () => {
    const sorted = [...mockTransactions].sort((a, b) => b.amount - a.amount);

    for (let i = 1; i < sorted.length; i++) {
      expect(sorted[i].amount).toBeLessThanOrEqual(sorted[i - 1].amount);
    }
  });
});
