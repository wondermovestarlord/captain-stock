/**
 * Dashboard 컴포넌트 단위 테스트
 *
 * PortfolioSummaryCard, HoldingsTable, AllocationChart, SignalsList 테스트
 */

import { describe, it, expect, vi } from "vitest";
import { render, screen } from "@testing-library/react";
import React from "react";

import { PortfolioSummaryCard } from "@/components/features/PortfolioSummaryCard";
import { HoldingsTable } from "@/components/features/HoldingsTable";
import { SignalsList } from "@/components/features/SignalsList";
import type { PortfolioSummary, Holding, Signal } from "@/types/dashboard";

/**
 * recharts 모킹
 */
vi.mock("recharts", () => ({
  ResponsiveContainer: ({ children }: { children: React.ReactNode }) => (
    <div data-testid="responsive-container">{children}</div>
  ),
  PieChart: ({ children }: { children: React.ReactNode }) => (
    <div data-testid="pie-chart">{children}</div>
  ),
  Pie: () => <div data-testid="pie" />,
  Cell: () => <div data-testid="cell" />,
  Tooltip: () => <div data-testid="tooltip" />,
  Legend: () => <div data-testid="legend" />,
}));

/**
 * 테스트용 포트폴리오 요약 데이터
 */
const mockSummary: PortfolioSummary = {
  totalValue: 125000000,
  cashBalance: 25000000,
  dailyPnl: 1250000,
  dailyPnlPercent: 1.02,
  monthlyPnl: 5000000,
  monthlyPnlPercent: 4.16,
  currency: "KRW",
};

/**
 * 테스트용 보유 종목 데이터
 */
const mockHoldings: Holding[] = [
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
];

/**
 * 테스트용 시그널 데이터
 */
const mockSignals: Signal[] = [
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
    symbol: "035720",
    name: "카카오",
    type: "SELL",
    strength: 72,
    reason: "MACD 데드크로스",
    createdAt: "2026-02-01T10:00:00Z",
  },
];

describe("PortfolioSummaryCard", () => {
  /**
   * 총 자산 표시 테스트
   */
  it("총 자산 가치를 표시해야 한다", () => {
    render(<PortfolioSummaryCard summary={mockSummary} />);

    expect(screen.getByTestId("total-value")).toHaveTextContent("₩125,000,000");
  });

  /**
   * 일일 손익 표시 테스트 (양수)
   */
  it("일일 손익이 양수일 때 초록색으로 표시해야 한다", () => {
    render(<PortfolioSummaryCard summary={mockSummary} />);

    const dailyPnl = screen.getByTestId("daily-pnl");
    expect(dailyPnl).toHaveTextContent("+₩1,250,000");
    expect(dailyPnl).toHaveClass("text-green-500");
  });

  /**
   * 일일 손익 표시 테스트 (음수)
   */
  it("일일 손익이 음수일 때 빨간색으로 표시해야 한다", () => {
    const negativeSummary: PortfolioSummary = {
      ...mockSummary,
      dailyPnl: -500000,
      dailyPnlPercent: -0.41,
    };

    render(<PortfolioSummaryCard summary={negativeSummary} />);

    const dailyPnl = screen.getByTestId("daily-pnl");
    expect(dailyPnl).toHaveClass("text-red-500");
  });

  /**
   * 현금 잔고 표시 테스트
   */
  it("현금 잔고를 표시해야 한다", () => {
    render(<PortfolioSummaryCard summary={mockSummary} />);

    expect(screen.getByTestId("cash-balance")).toHaveTextContent("₩25,000,000");
  });

  /**
   * 월간 손익률 표시 테스트
   */
  it("월간 손익률을 표시해야 한다", () => {
    render(<PortfolioSummaryCard summary={mockSummary} />);

    expect(screen.getByTestId("monthly-pnl")).toHaveTextContent("+4.16%");
  });

  /**
   * USD 통화 포맷 테스트
   */
  it("USD 통화를 올바르게 포맷해야 한다", () => {
    const usdSummary: PortfolioSummary = {
      ...mockSummary,
      totalValue: 100000,
      currency: "USD",
    };

    render(<PortfolioSummaryCard summary={usdSummary} />);

    expect(screen.getByTestId("total-value")).toHaveTextContent("$100,000.00");
  });
});

describe("HoldingsTable", () => {
  /**
   * 테이블 헤더 표시 테스트
   */
  it("테이블 헤더를 표시해야 한다", () => {
    render(<HoldingsTable holdings={mockHoldings} />);

    expect(screen.getByText("종목")).toBeInTheDocument();
    expect(screen.getByText("수량")).toBeInTheDocument();
    expect(screen.getByText("현재가")).toBeInTheDocument();
    expect(screen.getByText("평가금액")).toBeInTheDocument();
    expect(screen.getByText("손익")).toBeInTheDocument();
    expect(screen.getByText("비중")).toBeInTheDocument();
  });

  /**
   * 보유 종목 데이터 표시 테스트
   */
  it("보유 종목 데이터를 표시해야 한다", () => {
    render(<HoldingsTable holdings={mockHoldings} />);

    expect(screen.getByText("삼성전자")).toBeInTheDocument();
    expect(screen.getByText("005930")).toBeInTheDocument();
    expect(screen.getByText("카카오")).toBeInTheDocument();
  });

  /**
   * 빈 상태 표시 테스트
   */
  it("보유 종목이 없을 때 빈 상태를 표시해야 한다", () => {
    render(<HoldingsTable holdings={[]} />);

    expect(screen.getByTestId("empty-holdings")).toBeInTheDocument();
    expect(screen.getByText("보유 종목이 없습니다")).toBeInTheDocument();
  });

  /**
   * 종목 개수 표시 테스트
   */
  it("보유 종목 개수를 표시해야 한다", () => {
    render(<HoldingsTable holdings={mockHoldings} />);

    expect(screen.getByText("보유 종목 (2)")).toBeInTheDocument();
  });
});

describe("SignalsList", () => {
  /**
   * 시그널 목록 표시 테스트
   */
  it("시그널 목록을 표시해야 한다", () => {
    render(<SignalsList signals={mockSignals} />);

    expect(screen.getByText("삼성전자")).toBeInTheDocument();
    expect(screen.getByText("카카오")).toBeInTheDocument();
  });

  /**
   * 시그널 타입 뱃지 표시 테스트
   */
  it("시그널 타입 뱃지를 표시해야 한다", () => {
    render(<SignalsList signals={mockSignals} />);

    expect(screen.getByText("매수")).toBeInTheDocument();
    expect(screen.getByText("매도")).toBeInTheDocument();
  });

  /**
   * 시그널 강도 표시 테스트
   */
  it("시그널 강도를 표시해야 한다", () => {
    render(<SignalsList signals={mockSignals} />);

    expect(screen.getByTestId("signal-strength-s1")).toHaveTextContent("85%");
    expect(screen.getByTestId("signal-strength-s2")).toHaveTextContent("72%");
  });

  /**
   * 시그널 이유 표시 테스트
   */
  it("시그널 생성 이유를 표시해야 한다", () => {
    render(<SignalsList signals={mockSignals} />);

    expect(screen.getByText("3MA/5MA 골든크로스")).toBeInTheDocument();
    expect(screen.getByText("MACD 데드크로스")).toBeInTheDocument();
  });

  /**
   * 빈 상태 표시 테스트
   */
  it("시그널이 없을 때 빈 상태를 표시해야 한다", () => {
    render(<SignalsList signals={[]} />);

    expect(screen.getByTestId("empty-signals")).toBeInTheDocument();
    expect(screen.getByText("활성 시그널이 없습니다")).toBeInTheDocument();
  });

  /**
   * 강도 순 정렬 테스트
   */
  it("시그널을 강도 순으로 정렬해야 한다", () => {
    const signals: Signal[] = [
      { ...mockSignals[0], id: "low", strength: 50 },
      { ...mockSignals[0], id: "high", strength: 95 },
      { ...mockSignals[0], id: "mid", strength: 70 },
    ];

    render(<SignalsList signals={signals} maxItems={3} />);

    const strengthElements = screen.getAllByTestId(/signal-strength-/);
    expect(strengthElements[0]).toHaveTextContent("95%");
    expect(strengthElements[1]).toHaveTextContent("70%");
    expect(strengthElements[2]).toHaveTextContent("50%");
  });

  /**
   * maxItems 제한 테스트
   */
  it("maxItems 개수만큼만 표시해야 한다", () => {
    const manySignals = Array.from({ length: 10 }, (_, i) => ({
      ...mockSignals[0],
      id: `s${i}`,
      strength: 90 - i * 5,
    }));

    render(<SignalsList signals={manySignals} maxItems={3} />);

    expect(screen.getByText("TOP 3 시그널")).toBeInTheDocument();
  });
});
