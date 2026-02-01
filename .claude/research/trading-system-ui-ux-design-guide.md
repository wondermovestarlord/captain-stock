# 트레이딩 시스템 UI/UX 완벽 설계 가이드

> **글로벌 트레이딩 플랫폼 (한국/미국 증시 + 가상화폐)**
> **기술: React 18 + shadcn/ui + Tailwind CSS + TradingView Charts**

**작성일**: 2026-02-01
**버전**: 1.0
**목적**: 금융 서비스 UX 베스트 프랙티스 기반 완벽한 설계

---

## 📋 Executive Summary

### 설계 목표

| 목표 | 세부 내용 |
|------|----------|
| **직관성** | 금융 초보자도 5분 내 사용 가능 |
| **실시간성** | WebSocket 기반 1초 내 데이터 갱신 |
| **신뢰성** | 99.9% 업타임, 거래 오류 0% |
| **반응성** | 모든 디바이스 완벽 지원 (Desktop/Tablet/Mobile) |

### 핵심 발견

| 구분 | 결과 |
|------|------|
| **참조 템플릿** | shadcnuikit.com 대시보드 48개 분석 완료 |
| **컴포넌트** | shadcn/ui 27개 + Custom 13개 = 총 40개 |
| **색상 체계** | 상승(Green #10B981) / 하락(Red #EF4444) |
| **성능 목표** | FCP 1.5초, LCP 2.5초, TTI 3.5초 |

---

## 🎨 Part 1: 화면 구성 설계 (8개 주요 화면)

### 1.1 메인 대시보드 (`/dashboard`)

**목적**: 전체 포트폴리오 현황 한눈에 파악

**레이아웃 (Desktop 1920×1080)**

```
┌─────────────────────────────────────────────────────────────┐
│ [Logo]  Dashboard  Markets  Portfolio  Signals  Settings   │ TopNav
├────┬────────────────────────────────────────────────────────┤
│    │  ┌──────────────────────────────────────────────────┐  │
│ S  │  │ Portfolio Overview                                │  │
│ i  │  │  Total Value: ₩125,342,200 (+3.2% ▲)            │  │
│ d  │  │  [Line Chart - 1M Performance]                   │  │
│ e  │  └──────────────────────────────────────────────────┘  │
│ b  │                                                         │
│ a  │  ┌──────────┬──────────┬──────────┬──────────┐         │
│ r  │  │ KRX      │ NYSE     │ Crypto   │ Cash     │         │
│    │  │ 60M      │ 25M      │ 20M      │ 20M      │         │
│    │  │ +2.5%    │ +4.1%    │ +8.7%    │ 0%       │         │
│    │  └──────────┴──────────┴──────────┴──────────┘         │
│    │                                                         │
│    │  ┌────────────────────┬────────────────────┐           │
│    │  │ Recent Signals     │ Quick Actions      │           │
│    │  │ TSLA BUY (5min ago)│ [Rebalance]        │           │
│    │  │ BTC SELL (12m ago) │ [Strategy Change]  │           │
│    │  └────────────────────┴────────────────────┘           │
└────┴─────────────────────────────────────────────────────────┘
```

**주요 컴포넌트**

| 영역 | shadcn/ui 컴포넌트 | Custom 컴포넌트 |
|------|-------------------|----------------|
| 상단 네비게이션 | `NavigationMenu` | `RealTimeClock` |
| 포트폴리오 개요 | `Card`, `Badge` | `PerformanceLineChart` |
| 자산 분산 | `Card`, `Progress` | `AssetDistributionCard` |
| 최근 신호 | `Card`, `ScrollArea` | `SignalFeed` |
| 빠른 액션 | `Button`, `DropdownMenu` | - |

**인터랙션**

- 차트 호버: 특정 날짜 수익률 툴팁
- 자산 카드 클릭: 해당 시장 상세 페이지 이동
- 실시간 갱신: WebSocket 1초마다 총 자산 업데이트

**데이터 요구사항**

```typescript
interface DashboardData {
  totalValue: number;
  dailyChange: number;
  dailyChangePercent: number;
  performance: { date: string; value: number }[];
  assets: {
    market: 'KRX' | 'NYSE' | 'Crypto' | 'Cash';
    value: number;
    changePercent: number;
  }[];
  recentSignals: Signal[];
}
```

---

### 1.2 마켓 오버뷰 (`/markets`)

**목적**: 3개 시장 실시간 시세 모니터링

**레이아웃**

```
┌─────────────────────────────────────────────────────────────┐
│ Markets   [KRX] [NYSE] [Crypto] [All]            [Search]   │
├─────────────────────────────────────────────────────────────┤
│ ┌─────────────────────────────────────────────────────────┐ │
│ │ Market Heatmap (Sector-based)                           │ │
│ │ [Technology] [Finance] [Energy] [Consumer] [Healthcare] │ │
│ │   (Color: Green/Red based on % change)                  │ │
│ └─────────────────────────────────────────────────────────┘ │
│                                                             │
│ ┌─────────────────────────────────────────────────────────┐ │
│ │ Symbol  │ Price    │ Change  │ Volume   │ Chart  │ Act  │ │
│ ├─────────┼──────────┼─────────┼──────────┼────────┼──────┤ │
│ │ 005930  │ 72,500   │ +2.3%▲ │ 12.5M    │ [Mini] │[Buy] │ │
│ │ TSLA    │ $245.32  │ -1.5%▼ │ 85.3M    │ [Mini] │[Buy] │ │
│ │ BTC     │ $98,234  │ +5.7%▲ │ $45.2B   │ [Mini] │[Buy] │ │
│ └─────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────┘
```

**주요 컴포넌트**

| 영역 | shadcn/ui | Custom |
|------|-----------|--------|
| 탭 필터 | `Tabs` | - |
| 검색 | `Input`, `Command` | `SymbolAutocomplete` |
| 히트맵 | - | `SectorHeatmap` (D3.js) |
| 테이블 | `Table`, `DataTable` | `MiniSparkline` |

**인터랙션**

- 정렬: 클릭으로 가격/변동률/거래량 정렬
- 필터: 시장별 탭, 섹터별 필터
- 미니 차트: 호버 시 확대, 클릭 시 종목 상세
- 실시간: WebSocket으로 가격/거래량 1초마다 갱신

**성능 최적화**

```typescript
// Virtual Scrolling for 500+ symbols
import { useVirtualizer } from '@tanstack/react-virtual';

function MarketTable({ symbols }: { symbols: Symbol[] }) {
  const parentRef = React.useRef<HTMLDivElement>(null);

  const virtualizer = useVirtualizer({
    count: symbols.length,
    getScrollElement: () => parentRef.current,
    estimateSize: () => 60, // 행 높이
  });

  return (
    <div ref={parentRef} className="h-[600px] overflow-auto">
      {virtualizer.getVirtualItems().map((virtualRow) => (
        <TableRow key={virtualRow.index} symbol={symbols[virtualRow.index]} />
      ))}
    </div>
  );
}
```

---

### 1.3 포트폴리오 상세 (`/portfolio`)

**목적**: 보유 종목 관리 및 리밸런싱

**레이아웃**

```
┌─────────────────────────────────────────────────────────────┐
│ Portfolio                  Total: ₩125.3M (+3.2%)  [Export] │
├─────────────────────────────────────────────────────────────┤
│ ┌─────────────────────┬─────────────────────┐               │
│ │ Asset Distribution  │ Performance (1M)    │               │
│ │ [Donut Chart]       │ [Line Chart]        │               │
│ │  KRX 48%            │  +3.2%              │               │
│ │  NYSE 20%           │                     │               │
│ │  Crypto 16%         │                     │               │
│ │  Cash 16%           │                     │               │
│ └─────────────────────┴─────────────────────┘               │
│                                                             │
│ ┌─────────────────────────────────────────────────────────┐ │
│ │ Symbol│ Qty │ Avg Price│ Current │ P/L    │ Action     │ │
│ ├───────┼─────┼──────────┼─────────┼────────┼────────────┤ │
│ │ 005930│ 100 │ 68,500   │ 72,500  │+5.8%▲ │[Sell][+]   │ │
│ │ TSLA  │ 50  │ 250.00   │ 245.32  │-1.9%▼ │[Sell][+]   │ │
│ │ BTC   │ 0.5 │ 92,000   │ 98,234  │+6.8%▲ │[Sell][+]   │ │
│ └─────────────────────────────────────────────────────────┘ │
│                                                             │
│ ┌─────────────────────────────────────────────────────────┐ │
│ │ Rebalancing Suggestion                                  │ │
│ │ • Reduce KRX exposure: -8% (₩10M)                       │ │
│ │ • Increase Cash reserve: +8% (₩10M)                     │ │
│ │ [Apply Suggestion]                                      │ │
│ └─────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────┘
```

**주요 컴포넌트**

| 영역 | shadcn/ui | Custom |
|------|-----------|--------|
| 자산 분산 | `Card` | `DonutChart` (Recharts) |
| 성과 차트 | `Card` | `PerformanceChart` |
| 보유 테이블 | `Table`, `Badge` | - |
| 리밸런싱 | `Card`, `Button`, `Alert` | `RebalancingEngine` |

**인터랙션**

- 차트 전환: 1D/1W/1M/3M/1Y 버튼
- 매도 버튼: 모달 열어 수량 입력
- [+] 버튼: 추가 매수 모달
- 리밸런싱 적용: 확인 다이얼로그 후 자동 주문

---

### 1.4 종목 상세 (`/symbol/:id`)

**목적**: 개별 종목 심층 분석 및 매매

**레이아웃 (Full Screen)**

```
┌─────────────────────────────────────────────────────────────┐
│ TSLA  $245.32  -1.5% ▼                       [★ Watchlist] │
├───────────────────────────────┬─────────────────────────────┤
│                               │  Order Panel                │
│  [TradingView Chart]          │  ┌──────────────────────┐   │
│  - Candlestick                │  │ [Buy] [Sell]         │   │
│  - Indicators (MA, RSI, MACD) │  │ Quantity: [____]     │   │
│  - Drawing Tools              │  │ Price: Market        │   │
│  - Period: 1D/1W/1M/3M/1Y     │  │ [Place Order]        │   │
│                               │  └──────────────────────┘   │
│                               │                             │
│                               │  Order History              │
│                               │  ┌──────────────────────┐   │
│                               │  │ 2026-02-01 09:15     │   │
│                               │  │ BUY 50 @ $250.00     │   │
│                               │  └──────────────────────┘   │
├───────────────────────────────┴─────────────────────────────┤
│ [Info] [Financials] [News] [Signals]                       │
│ ┌─────────────────────────────────────────────────────────┐ │
│ │ Recent News                                             │ │
│ │ • Tesla reports Q4 earnings beat... (2h ago)            │ │
│ │ • Musk announces new Gigafactory... (5h ago)            │ │
│ └─────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────┘
```

**주요 컴포넌트**

| 영역 | 라이브러리 | 컴포넌트 |
|------|----------|---------|
| 차트 | TradingView Lightweight Charts | `CandlestickChart` |
| 주문 패널 | shadcn/ui `Card`, `Input`, `Button` | `OrderForm` |
| 주문 히스토리 | shadcn/ui `ScrollArea`, `Table` | - |
| 뉴스 | shadcn/ui `Card`, `Tabs` | `NewsFeed` |

**차트 인터랙션**

```typescript
// TradingView Lightweight Charts 기본 설정
const chartOptions: ChartOptions = {
  layout: {
    background: { color: '#0F172A' }, // Dark mode
    textColor: '#94A3B8',
  },
  grid: {
    vertLines: { color: '#1E293B' },
    horzLines: { color: '#1E293B' },
  },
  crosshair: {
    mode: CrosshairMode.Normal,
  },
  timeScale: {
    borderColor: '#334155',
    timeVisible: true,
    secondsVisible: false,
  },
};

// 실시간 데이터 업데이트
candlestickSeries.update({
  time: Date.now() / 1000,
  open: 245.00,
  high: 246.50,
  low: 244.20,
  close: 245.32,
});
```

**주문 폼 유효성 검사**

```typescript
const orderSchema = z.object({
  side: z.enum(['BUY', 'SELL']),
  quantity: z.number().positive().max(availableBalance),
  orderType: z.enum(['MARKET', 'LIMIT']),
  price: z.number().positive().optional(), // LIMIT 주문 시 필수
});

// 실시간 유효성 검사 (Zod + React Hook Form)
const { register, handleSubmit, formState: { errors } } = useForm({
  resolver: zodResolver(orderSchema),
});
```

---

### 1.5 전략 설정 (`/strategy`)

**목적**: 리스크 프로파일 진단 및 전략 선택

**레이아웃**

```
┌─────────────────────────────────────────────────────────────┐
│ Strategy Builder                              [Save Draft]  │
├─────────────────────────────────────────────────────────────┤
│ Step 1: Risk Profile                           [1/3]        │
│ ┌─────────────────────────────────────────────────────────┐ │
│ │ 1. What is your investment goal?                        │ │
│ │ ○ Stable income (5-10% annually)                        │ │
│ │ ● Moderate growth (15-25% annually)                     │ │
│ │ ○ Aggressive growth (30%+ annually)                     │ │
│ │                                                         │ │
│ │ 2. How much loss can you tolerate per month?            │ │
│ │ ○ Less than 3%                                          │ │
│ │ ● 5-10%                                                 │ │
│ │ ○ More than 15%                                         │ │
│ │                                  [Previous] [Next Step] │ │
│ └─────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────┘
```

**전략 추천 화면 (Step 2)**

```
┌─────────────────────────────────────────────────────────────┐
│ Step 2: Recommended Strategies                 [2/3]        │
├─────────────────────────────────────────────────────────────┤
│ Based on your profile: Moderate Risk                        │
│                                                             │
│ ┌─────────────────┬─────────────────┬─────────────────┐    │
│ │ Smart Balance   │ Hybrid Leverage │ Crypto Alpha    │    │
│ │ ⭐ Recommended   │ ⚡ Aggressive    │ ⚠️ High Risk    │    │
│ │ • 15-25% return │ • 30-60% return │ • 50-150% return│    │
│ │ • MDD: 15-20%   │ • MDD: 25-35%   │ • MDD: 40-60%   │    │
│ │ • Backtest:     │ • Backtest:     │ • Backtest:     │    │
│ │   ₩10M → ₩23M   │   ₩10M → ₩52M   │   ₩10M → ₩112M  │    │
│ │   (5 years)     │   (5 years)     │   (5 years)     │    │
│ │ [Select]        │ [Select]        │ [Select]        │    │
│ └─────────────────┴─────────────────┴─────────────────┘    │
└─────────────────────────────────────────────────────────────┘
```

**파라미터 조정 화면 (Step 3)**

```
┌─────────────────────────────────────────────────────────────┐
│ Step 3: Fine-tune Parameters                   [3/3]        │
├─────────────────────────────────────────────────────────────┤
│ Strategy: Smart Balance                                     │
│                                                             │
│ Asset Allocation                                            │
│ ┌─────────────────────────────────────────────────────────┐ │
│ │ KRX:    [========60%========]  60%                      │ │
│ │ NYSE:   [====25%====]          25%                      │ │
│ │ Crypto: [==15%==]              15%                      │ │
│ └─────────────────────────────────────────────────────────┘ │
│                                                             │
│ Risk Management                                             │
│ ┌─────────────────────────────────────────────────────────┐ │
│ │ Daily Loss Limit:   [====3%====]  3%                    │ │
│ │ Monthly Loss Limit: [======8%======]  8%                │ │
│ │ Take Profit:        [========13%========]  13%          │ │
│ │ Stop Loss:          [===5%===]  5%                      │ │
│ └─────────────────────────────────────────────────────────┘ │
│                                                             │
│ Backtest Results (2020-2025)                                │
│ ┌─────────────────────────────────────────────────────────┐ │
│ │ Expected Return: 19.2% annually                         │ │
│ │ Sharpe Ratio: 1.35                                      │ │
│ │ Max Drawdown: -18.4%                                    │ │
│ │ [View Full Report]                    [Apply Strategy]  │ │
│ └─────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────┘
```

**주요 컴포넌트**

| 영역 | shadcn/ui | Custom |
|------|-----------|--------|
| 진행 표시 | `Progress`, `Stepper` | - |
| 질문 폼 | `RadioGroup`, `Label` | `QuizForm` |
| 전략 카드 | `Card`, `Badge`, `Button` | `StrategyCard` |
| 슬라이더 | `Slider` | - |
| 백테스트 | `Card` | `BacktestChart` |

**인터랙션**

- 슬라이더 조정: 실시간 백테스트 재계산 (Debounce 500ms)
- 전략 비교: 3개 카드 동시 표시, 클릭으로 선택
- 저장: LocalStorage에 임시 저장, "Apply" 버튼으로 서버 저장

---

### 1.6 알림/신호 (`/signals`)

**목적**: 실시간 트레이딩 시그널 모니터링

**레이아웃**

```
┌─────────────────────────────────────────────────────────────┐
│ Signals       [All] [BUY] [SELL] [HOLD]      [Filter ▼]     │
├─────────────────────────────────────────────────────────────┤
│ ┌─────────────────────────────────────────────────────────┐ │
│ │ 🟢 STRONG BUY - TSLA                       2 minutes ago │ │
│ │ • 3MA/5MA Golden Cross                                  │ │
│ │ • RSI: 58 (Neutral)                                     │ │
│ │ • Target: $260 (+6%)  Stop: $240 (-2%)                  │ │
│ │ [View Chart] [Execute Trade]                            │ │
│ └─────────────────────────────────────────────────────────┘ │
│                                                             │
│ ┌─────────────────────────────────────────────────────────┐ │
│ │ 🔴 SELL - BTC                              12 minutes ago│ │
│ │ • MACD Bearish Divergence                               │ │
│ │ • Support broken: $97,500                               │ │
│ │ • Target: $95,000 (-3%)  Stop: $99,000 (+1%)            │ │
│ │ [View Chart] [Execute Trade]                            │ │
│ └─────────────────────────────────────────────────────────┘ │
│                                                             │
│ ┌─────────────────────────────────────────────────────────┐ │
│ │ 🟡 HOLD - 삼성전자                          1 hour ago    │ │
│ │ • Consolidation phase                                   │ │
│ │ • Wait for breakout above ₩74,000                       │ │
│ │ [View Chart]                                            │ │
│ └─────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────┘
```

**주요 컴포넌트**

| 영역 | shadcn/ui | Custom |
|------|-----------|--------|
| 필터 | `Tabs`, `DropdownMenu` | - |
| 신호 카드 | `Card`, `Badge` | `SignalCard` |
| 실행 버튼 | `Button`, `Dialog` | `QuickTradeDialog` |

**실시간 업데이트**

```typescript
// WebSocket 연결 (Socket.IO)
const socket = io('wss://api.tradingsystem.com/signals');

socket.on('new_signal', (signal: Signal) => {
  // 새 신호 알림 (Toast + 사운드)
  toast({
    title: `${signal.type} - ${signal.symbol}`,
    description: signal.reason,
    action: <Button onClick={() => router.push(`/symbol/${signal.symbol}`)}>View</Button>,
  });

  // 브라우저 알림 (권한 필요)
  new Notification(`New Signal: ${signal.symbol}`, {
    body: `${signal.type} - ${signal.reason}`,
    icon: '/logo.png',
  });
});
```

**알림 설정**

| 옵션 | 설명 |
|------|------|
| **Push Notification** | 브라우저 알림 (Desktop/Mobile) |
| **Email** | 중요 신호만 이메일 |
| **Telegram** | 텔레그램 봇 연동 |
| **Sound** | 신호 타입별 사운드 |

---

### 1.7 성과 분석 (`/performance`)

**목적**: 투자 성과 상세 분석

**레이아웃**

```
┌─────────────────────────────────────────────────────────────┐
│ Performance     [1M] [3M] [6M] [1Y] [All]      [Export PDF] │
├─────────────────────────────────────────────────────────────┤
│ ┌─────────────────────────────────────────────────────────┐ │
│ │ Cumulative Return vs Benchmark                          │ │
│ │ [Line Chart]                                            │ │
│ │  - Your Portfolio: +19.2% (Blue)                        │ │
│ │  - KOSPI: +8.5% (Gray)                                  │ │
│ │  - S&P 500: +12.3% (Gray)                               │ │
│ └─────────────────────────────────────────────────────────┘ │
│                                                             │
│ ┌──────────┬──────────┬──────────┬──────────┐              │
│ │ Total    │ Annual   │ Sharpe   │ Max DD   │              │
│ │ Return   │ Return   │ Ratio    │          │              │
│ │ +19.2%   │ +19.2%   │ 1.35     │ -18.4%   │              │
│ └──────────┴──────────┴──────────┴──────────┘              │
│                                                             │
│ ┌─────────────────────────────────────────────────────────┐ │
│ │ Monthly Returns Heatmap                                 │ │
│ │     Jan  Feb  Mar  Apr  May  Jun  Jul  Aug  Sep  Oct    │ │
│ │ 25  +2.1 +3.5 -1.2 +4.8 +2.3 +1.7 +3.2 +1.5 +2.8 +1.9    │ │
│ │ 24  +1.8 +2.9 +3.4 -0.8 +2.1 +1.3 +2.7 +1.2 +2.5 +1.6    │ │
│ └─────────────────────────────────────────────────────────┘ │
│                                                             │
│ ┌─────────────────────────────────────────────────────────┐ │
│ │ Trade Statistics                                        │ │
│ │ • Total Trades: 142                                     │ │
│ │ • Win Rate: 58.5% (83 wins / 59 losses)                 │ │
│ │ • Avg Win: +4.2%  Avg Loss: -2.1%                       │ │
│ │ • Profit Factor: 2.35                                   │ │
│ └─────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────┘
```

**주요 컴포넌트**

| 영역 | 라이브러리 | 컴포넌트 |
|------|----------|---------|
| 누적 수익 | Recharts `LineChart` | `CumulativeReturnChart` |
| 지표 카드 | shadcn/ui `Card` | `MetricCard` |
| 히트맵 | - | `MonthlyReturnsHeatmap` (D3.js) |
| 통계 | shadcn/ui `Card` | - |

**PDF 내보내기**

```typescript
import jsPDF from 'jspdf';
import html2canvas from 'html2canvas';

async function exportPDF() {
  const element = document.getElementById('performance-report');
  const canvas = await html2canvas(element);
  const imgData = canvas.toDataURL('image/png');

  const pdf = new jsPDF('p', 'mm', 'a4');
  const imgWidth = 210; // A4 width
  const imgHeight = (canvas.height * imgWidth) / canvas.width;

  pdf.addImage(imgData, 'PNG', 0, 0, imgWidth, imgHeight);
  pdf.save('performance-report.pdf');
}
```

---

### 1.8 설정 (`/settings`)

**목적**: 계정, 거래소 연동, 알림 설정

**레이아웃**

```
┌─────────────────────────────────────────────────────────────┐
│ Settings                                                    │
├────┬────────────────────────────────────────────────────────┤
│    │ Account                                                │
│ A  │ ┌─────────────────────────────────────────────────┐   │
│ c  │ │ Name: John Doe                                  │   │
│ c  │ │ Email: john@example.com                         │   │
│ o  │ │ [Edit Profile]                                  │   │
│ u  │ └─────────────────────────────────────────────────┘   │
│ n  │                                                        │
│ t  │ Exchange Connections                                   │
│    │ ┌─────────────────────────────────────────────────┐   │
├────┤ │ Upbit   [Connected ✓]  [Test] [Disconnect]     │   │
│ E  │ │ KIS     [Not Connected]  [Connect]              │   │
│ x  │ └─────────────────────────────────────────────────┘   │
│ c  │                                                        │
│ h  │ Notification Settings                                  │
│ a  │ ┌─────────────────────────────────────────────────┐   │
│ n  │ │ ☑ Push Notifications                            │   │
│ g  │ │ ☑ Email Alerts (Important only)                 │   │
│ e  │ │ ☑ Telegram Bot                                  │   │
├────┤ │ ☐ Sound Effects                                 │   │
│ N  │ └─────────────────────────────────────────────────┘   │
│ o  │                                                        │
│ t  │ Appearance                                             │
│ i  │ ┌─────────────────────────────────────────────────┐   │
│ f  │ │ Theme: ○ Light  ● Dark  ○ System               │   │
│ i  │ │ Language: [English ▼]                           │   │
├────┤ └─────────────────────────────────────────────────┘   │
│ A  │                                                        │
│ p  │ Security                                               │
│ p  │ ┌─────────────────────────────────────────────────┐   │
│ e  │ │ Two-Factor Authentication: [Enabled ✓]          │   │
│ a  │ │ [Change Password]                               │   │
│ r  │ └─────────────────────────────────────────────────┘   │
└────┴────────────────────────────────────────────────────────┘
```

**주요 컴포넌트**

| 영역 | shadcn/ui | Custom |
|------|-----------|--------|
| 사이드바 | `NavigationMenu` | - |
| 폼 | `Form`, `Input`, `Switch`, `RadioGroup` | - |
| 거래소 연동 | `Card`, `Button`, `Badge` | `ExchangeConnector` |

**거래소 API 연동**

```typescript
// Upbit API 연동 예시
interface ExchangeConnection {
  id: string;
  name: 'Upbit' | 'KIS' | 'Binance';
  apiKey: string;
  secretKey: string;
  status: 'connected' | 'error' | 'not_connected';
}

async function testConnection(conn: ExchangeConnection) {
  try {
    const response = await fetch('/api/exchange/test', {
      method: 'POST',
      body: JSON.stringify(conn),
    });

    if (response.ok) {
      toast({ title: 'Connection successful', variant: 'success' });
    } else {
      toast({ title: 'Connection failed', variant: 'destructive' });
    }
  } catch (error) {
    toast({ title: 'Error testing connection', variant: 'destructive' });
  }
}
```

---

## 🎨 Part 2: 디자인 시스템

### 2.1 색상 체계 (Tailwind CSS)

**Primary Colors**

| 용도 | Light Mode | Dark Mode | CSS 변수 |
|------|-----------|----------|----------|
| **Background** | `#FFFFFF` | `#0F172A` | `--background` |
| **Foreground** | `#0F172A` | `#F8FAFC` | `--foreground` |
| **Primary** | `#3B82F6` | `#60A5FA` | `--primary` |
| **Secondary** | `#64748B` | `#94A3B8` | `--secondary` |
| **Muted** | `#F1F5F9` | `#1E293B` | `--muted` |

**Financial Colors**

| 용도 | 색상 | Hex | CSS 변수 |
|------|------|-----|----------|
| **상승 (Positive)** | 초록 | `#10B981` | `--chart-positive` |
| **하락 (Negative)** | 빨강 | `#EF4444` | `--chart-negative` |
| **중립 (Neutral)** | 회색 | `#6B7280` | `--chart-neutral` |
| **경고 (Warning)** | 주황 | `#F59E0B` | `--warning` |
| **위험 (Danger)** | 빨강 | `#DC2626` | `--danger` |

**Tailwind Config**

```typescript
// tailwind.config.ts
export default {
  theme: {
    extend: {
      colors: {
        border: 'hsl(var(--border))',
        background: 'hsl(var(--background))',
        foreground: 'hsl(var(--foreground))',
        chart: {
          positive: '#10B981',
          negative: '#EF4444',
          neutral: '#6B7280',
        },
      },
    },
  },
};
```

---

### 2.2 타이포그래피

**폰트 패밀리**

| 용도 | 폰트 | 적용 |
|------|------|------|
| **헤드라인** | Inter | 제목, 네비게이션 |
| **숫자** | Roboto Mono | 가격, 수익률, 거래량 |
| **본문** | Inter | 설명, 버튼, 레이블 |

**폰트 크기 (Tailwind)**

| 요소 | 크기 | Tailwind 클래스 | 사용 예시 |
|------|------|----------------|----------|
| **H1** | 36px / 2.25rem | `text-4xl` | 페이지 제목 |
| **H2** | 24px / 1.5rem | `text-2xl` | 섹션 제목 |
| **H3** | 20px / 1.25rem | `text-xl` | 카드 제목 |
| **숫자 (대)** | 32px / 2rem | `text-3xl font-mono` | 총 자산 |
| **숫자 (중)** | 20px / 1.25rem | `text-xl font-mono` | 종목 가격 |
| **숫자 (소)** | 16px / 1rem | `text-base font-mono` | 테이블 숫자 |
| **본문** | 14px / 0.875rem | `text-sm` | 설명 텍스트 |
| **캡션** | 12px / 0.75rem | `text-xs` | 부가 정보 |

**CSS 예시**

```css
/* globals.css */
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Roboto+Mono:wght@400;500;600&display=swap');

:root {
  --font-sans: 'Inter', sans-serif;
  --font-mono: 'Roboto Mono', monospace;
}

.font-sans {
  font-family: var(--font-sans);
}

.font-mono {
  font-family: var(--font-mono);
}

/* 숫자 일관성 (Tabular Nums) */
.font-mono {
  font-variant-numeric: tabular-nums;
}
```

---

### 2.3 컴포넌트 맵핑 (shadcn/ui + Custom)

**shadcn/ui 컴포넌트 (27개)**

| 카테고리 | 컴포넌트 | 사용 화면 |
|---------|---------|----------|
| **Layout** | `Card`, `Separator`, `Tabs`, `ScrollArea` | 모든 화면 |
| **Navigation** | `NavigationMenu`, `DropdownMenu`, `Breadcrumb` | TopNav, Sidebar |
| **Form** | `Form`, `Input`, `Button`, `Label`, `Switch`, `RadioGroup`, `Checkbox`, `Slider` | 전략 설정, 주문 폼 |
| **Data Display** | `Table`, `Badge`, `Avatar`, `Progress`, `Tooltip` | 테이블, 지표 |
| **Feedback** | `Toast`, `Alert`, `Dialog`, `AlertDialog`, `Sheet` | 알림, 확인 |
| **Utility** | `Command`, `Popover`, `Skeleton` | 검색, 로딩 |

**Custom 컴포넌트 (13개)**

| 컴포넌트 | 라이브러리 | 용도 |
|---------|----------|------|
| `CandlestickChart` | TradingView Lightweight Charts | 종목 상세 차트 |
| `PerformanceLineChart` | Recharts | 포트폴리오 성과 |
| `DonutChart` | Recharts | 자산 분산 |
| `SectorHeatmap` | D3.js | 시장 히트맵 |
| `MiniSparkline` | Recharts `Sparkline` | 테이블 미니 차트 |
| `SignalFeed` | Custom (Infinite Scroll) | 실시간 신호 |
| `AssetDistributionCard` | Recharts `PieChart` | 자산 비율 |
| `RebalancingEngine` | Custom | 리밸런싱 제안 |
| `BacktestChart` | Recharts `ComposedChart` | 백테스트 결과 |
| `MonthlyReturnsHeatmap` | D3.js | 월별 수익률 |
| `SymbolAutocomplete` | shadcn/ui `Command` + Custom | 종목 검색 |
| `RealTimeClock` | Custom | 시장 시간 표시 |
| `QuickTradeDialog` | shadcn/ui `Dialog` + Custom | 빠른 주문 |

**컴포넌트 폴더 구조**

```
src/components/
├── ui/                   # shadcn/ui 컴포넌트 (자동 생성)
│   ├── card.tsx
│   ├── button.tsx
│   ├── input.tsx
│   └── ...
├── charts/               # 차트 컴포넌트
│   ├── candlestick-chart.tsx
│   ├── performance-line-chart.tsx
│   ├── donut-chart.tsx
│   └── sector-heatmap.tsx
├── dashboard/            # 대시보드 전용
│   ├── portfolio-overview.tsx
│   ├── asset-distribution-card.tsx
│   ├── signal-feed.tsx
│   └── quick-actions.tsx
├── markets/              # 마켓 화면
│   ├── market-table.tsx
│   ├── mini-sparkline.tsx
│   └── symbol-autocomplete.tsx
├── portfolio/            # 포트폴리오 화면
│   ├── holdings-table.tsx
│   ├── rebalancing-engine.tsx
│   └── ...
├── symbol/               # 종목 상세
│   ├── order-form.tsx
│   ├── order-history.tsx
│   └── news-feed.tsx
├── strategy/             # 전략 설정
│   ├── quiz-form.tsx
│   ├── strategy-card.tsx
│   └── backtest-chart.tsx
└── layout/               # 레이아웃
    ├── top-nav.tsx
    ├── sidebar.tsx
    └── footer.tsx
```

---

## 📱 Part 3: 사용자 플로우

### 3.1 신규 사용자 온보딩

```
┌────────────────────────────────────────────────────────┐
│                 New User Onboarding                     │
├────────────────────────────────────────────────────────┤
│                                                         │
│  1. Sign Up                                             │
│     • Email / Google / Apple                            │
│     • Email verification                                │
│                                                         │
│  2. Risk Profile Quiz (8 questions, 3 min)              │
│     • Investment goal                                   │
│     • Loss tolerance                                    │
│     • Investment experience                             │
│     • Time horizon                                      │
│     → Result: Risk Level (1-5)                          │
│                                                         │
│  3. Strategy Recommendation                             │
│     • 3 strategies based on risk level                  │
│     • Backtest results (5 years)                        │
│     • Expected return / MDD                             │
│     → User selects 1 strategy                           │
│                                                         │
│  4. Portfolio Setup                                     │
│     • Initial investment amount                         │
│     • Asset allocation (auto-filled, adjustable)        │
│     • Risk parameters (TP/SL)                           │
│     → Backtest with user's settings                     │
│                                                         │
│  5. Exchange Connection (Optional)                      │
│     • Connect Upbit / KIS API                           │
│     • Paper Trading by default                          │
│                                                         │
│  6. Dashboard (First View)                              │
│     • Welcome message                                   │
│     • Guided tour (5 steps)                             │
│     • Sample data (demo portfolio)                      │
│                                                         │
└────────────────────────────────────────────────────────┘
```

**Guided Tour (Interactive)**

```typescript
// Using react-joyride
const tourSteps = [
  {
    target: '#portfolio-overview',
    content: 'This is your portfolio overview. Track your total assets and daily performance here.',
  },
  {
    target: '#signals-tab',
    content: 'Check real-time trading signals. Click to view details and execute trades.',
  },
  {
    target: '#markets-tab',
    content: 'Browse 3 markets: KRX, NYSE, and Crypto. All in one place.',
  },
  {
    target: '#strategy-settings',
    content: 'Adjust your strategy anytime. Fine-tune parameters to optimize returns.',
  },
  {
    target: '#notification-icon',
    content: 'Never miss important signals. Enable notifications here.',
  },
];
```

---

### 3.2 일상적 사용 플로우

**시나리오 A: 아침 체크 (5분)**

```
1. 로그인 (자동 로그인 설정 시 생략)
   ↓
2. 대시보드 확인
   • 총 자산: ₩125.3M (+3.2% ▲)
   • 최근 신호: TSLA BUY (5분 전)
   ↓
3. 신호 클릭 → 종목 상세 화면
   • 차트 확인 (3MA/5MA 크로스오버)
   • 뉴스 확인 (Tesla Q4 earnings beat)
   ↓
4. 결정: 매수
   • Quantity: 10주
   • Order Type: Market
   • [Place Order] 클릭
   ↓
5. 확인 다이얼로그
   • "Buy 10 TSLA at Market Price?"
   • [Confirm] 클릭
   ↓
6. 주문 실행 (Paper Trading 또는 실전)
   • Toast: "Order placed successfully"
   • 포트폴리오에 반영
   ↓
7. 대시보드 복귀
   • 보유 종목에 TSLA 추가됨
```

**시나리오 B: 전략 변경 (15분)**

```
1. 대시보드 → [Strategy] 탭
   ↓
2. 현재 전략 확인
   • Smart Balance (19.2% return, -18.4% MDD)
   ↓
3. "시장이 강세로 전환됨" → 더 공격적 전략 고려
   ↓
4. [Change Strategy] 클릭
   ↓
5. 전략 카드 비교
   • Smart Balance (현재)
   • Hybrid Leverage (+30-60% return, -25-35% MDD)
   • Crypto Alpha (+50-150% return, -40-60% MDD)
   ↓
6. Hybrid Leverage 선택
   ↓
7. 파라미터 조정
   • Asset Allocation: KRX 40% / NYSE 30% / Crypto 20% / Cash 10%
   • Daily Loss Limit: 5%
   ↓
8. 백테스트 확인
   • Expected Return: 42.7% annually
   • Sharpe Ratio: 0.95
   • Max Drawdown: -31.2%
   ↓
9. [Apply Strategy] 클릭
   ↓
10. 확인 다이얼로그
    • "This will rebalance your portfolio. Continue?"
    • [Yes, Apply]
    ↓
11. 리밸런싱 실행
    • 매도: 삼성전자 50주, 카카오 30주
    • 매수: TSLA 20주, BTC 0.2개
    ↓
12. Toast: "Strategy updated. Rebalancing in progress."
    ↓
13. 대시보드 복귀
    • 새 전략 적용됨
```

---

### 3.3 에러 처리 플로우

**시나리오: 주문 실패**

```
1. 사용자: [Place Order] 클릭
   ↓
2. API 요청 실패 (잔고 부족)
   ↓
3. Toast 알림 (Destructive)
   • Title: "Order Failed"
   • Description: "Insufficient balance. Available: $1,234"
   • Action: [Add Funds]
   ↓
4. 사용자가 [Add Funds] 클릭
   ↓
5. 입금 안내 다이얼로그
   • "Deposit KRW to your exchange account"
   • [Open Exchange Site] 버튼
```

**시나리오: WebSocket 연결 끊김**

```
1. WebSocket 연결 끊김 감지
   ↓
2. 자동 재연결 시도 (3회, 5초 간격)
   ↓
3. 재연결 성공 → Toast: "Connection restored"
   ↓
4. 재연결 실패 → Alert 표시
   • Title: "Connection Lost"
   • Description: "Cannot connect to server. Check your internet."
   • [Retry] [Reload Page]
```

---

## 🎨 Part 4: 인터랙션 디자인

### 4.1 차트 인터랙션

**TradingView Lightweight Charts**

| 인터랙션 | 데스크톱 | 모바일 |
|---------|---------|--------|
| **줌 인/아웃** | 마우스 휠 | 핀치 제스처 |
| **패닝** | 드래그 | 스와이프 |
| **크로스헤어** | 마우스 호버 | 터치 & 홀드 |
| **기간 선택** | 버튼 클릭 | 버튼 탭 |
| **지표 추가** | 드롭다운 메뉴 | 바텀 시트 |
| **드로잉 도구** | 툴바 클릭 | 터치 드로잉 |

**기간 선택 버튼**

```typescript
const periods = ['1D', '1W', '1M', '3M', '6M', '1Y', 'ALL'];

<div className="flex gap-2">
  {periods.map((period) => (
    <Button
      key={period}
      variant={selectedPeriod === period ? 'default' : 'outline'}
      size="sm"
      onClick={() => handlePeriodChange(period)}
    >
      {period}
    </Button>
  ))}
</div>
```

**지표 오버레이**

```typescript
// 기술적 지표 추가
const indicators = [
  { id: 'ma3', name: '3MA', color: '#10B981' },
  { id: 'ma5', name: '5MA', color: '#EF4444' },
  { id: 'rsi', name: 'RSI', color: '#F59E0B' },
  { id: 'macd', name: 'MACD', color: '#3B82F6' },
];

// 지표 추가 시
chart.addLineSeries({
  color: '#10B981',
  lineWidth: 2,
  priceLineVisible: false,
}).setData(ma3Data);
```

---

### 4.2 테이블 인터랙션

**정렬 (Sortable Columns)**

```typescript
// shadcn/ui DataTable with sorting
import { ColumnDef } from '@tanstack/react-table';

const columns: ColumnDef<Symbol>[] = [
  {
    accessorKey: 'symbol',
    header: 'Symbol',
    enableSorting: true,
  },
  {
    accessorKey: 'price',
    header: ({ column }) => (
      <Button
        variant="ghost"
        onClick={() => column.toggleSorting(column.getIsSorted() === 'asc')}
      >
        Price
        <ArrowUpDown className="ml-2 h-4 w-4" />
      </Button>
    ),
    cell: ({ row }) => {
      const price = parseFloat(row.getValue('price'));
      return <span className="font-mono">${price.toFixed(2)}</span>;
    },
  },
  // ...
];
```

**필터 (Multi-select)**

```typescript
// Market filter
<DropdownMenu>
  <DropdownMenuTrigger asChild>
    <Button variant="outline">
      Market: {selectedMarkets.join(', ')}
      <ChevronDown className="ml-2 h-4 w-4" />
    </Button>
  </DropdownMenuTrigger>
  <DropdownMenuContent>
    <DropdownMenuCheckboxItem
      checked={selectedMarkets.includes('KRX')}
      onCheckedChange={() => toggleMarket('KRX')}
    >
      KRX
    </DropdownMenuCheckboxItem>
    <DropdownMenuCheckboxItem
      checked={selectedMarkets.includes('NYSE')}
      onCheckedChange={() => toggleMarket('NYSE')}
    >
      NYSE
    </DropdownMenuCheckboxItem>
    <DropdownMenuCheckboxItem
      checked={selectedMarkets.includes('Crypto')}
      onCheckedChange={() => toggleMarket('Crypto')}
    >
      Crypto
    </DropdownMenuCheckboxItem>
  </DropdownMenuContent>
</DropdownMenu>
```

**검색 (Command Palette)**

```typescript
// shadcn/ui Command for symbol search
<Command>
  <CommandInput placeholder="Search symbol..." />
  <CommandList>
    <CommandEmpty>No results found.</CommandEmpty>
    <CommandGroup heading="KRX">
      <CommandItem onSelect={() => navigateTo('005930')}>
        <span className="font-mono">005930</span>
        <span className="ml-2">삼성전자</span>
      </CommandItem>
    </CommandGroup>
    <CommandGroup heading="NYSE">
      <CommandItem onSelect={() => navigateTo('TSLA')}>
        <span className="font-mono">TSLA</span>
        <span className="ml-2">Tesla Inc.</span>
      </CommandItem>
    </CommandGroup>
  </CommandList>
</Command>
```

---

### 4.3 폼 인터랙션

**실시간 유효성 검사**

```typescript
// Zod + React Hook Form
import { z } from 'zod';
import { zodResolver } from '@hookform/resolvers/zod';
import { useForm } from 'react-hook-form';

const orderSchema = z.object({
  symbol: z.string().min(1, 'Symbol is required'),
  quantity: z.number().positive('Quantity must be positive').max(1000),
  orderType: z.enum(['MARKET', 'LIMIT']),
  price: z.number().positive().optional(),
}).refine((data) => {
  if (data.orderType === 'LIMIT' && !data.price) {
    return false; // LIMIT 주문은 price 필수
  }
  return true;
}, {
  message: 'Limit orders require a price',
  path: ['price'],
});

const form = useForm<z.infer<typeof orderSchema>>({
  resolver: zodResolver(orderSchema),
  mode: 'onChange', // 실시간 검증
});

// 인라인 에러 표시
<FormField
  control={form.control}
  name="quantity"
  render={({ field }) => (
    <FormItem>
      <FormLabel>Quantity</FormLabel>
      <FormControl>
        <Input type="number" {...field} />
      </FormControl>
      <FormMessage /> {/* 에러 메시지 자동 표시 */}
    </FormItem>
  )}
/>
```

**자동 완성**

```typescript
// Symbol autocomplete with debounce
import { useDebouncedCallback } from 'use-debounce';

const [suggestions, setSuggestions] = useState<Symbol[]>([]);

const handleSearch = useDebouncedCallback(async (query: string) => {
  if (query.length < 2) {
    setSuggestions([]);
    return;
  }

  const results = await fetch(`/api/symbols/search?q=${query}`).then(r => r.json());
  setSuggestions(results);
}, 300); // 300ms debounce
```

**키보드 단축키**

```typescript
// Using react-hotkeys-hook
import { useHotkeys } from 'react-hotkeys-hook';

useHotkeys('ctrl+k, cmd+k', (e) => {
  e.preventDefault();
  openCommandPalette();
});

useHotkeys('b', () => {
  openBuyDialog();
});

useHotkeys('s', () => {
  openSellDialog();
});
```

---

## ⚡ Part 5: 성능 최적화

### 5.1 렌더링 최적화

**Virtual Scrolling (대량 데이터)**

```typescript
// @tanstack/react-virtual
import { useVirtualizer } from '@tanstack/react-virtual';

function MarketTable({ symbols }: { symbols: Symbol[] }) {
  const parentRef = React.useRef<HTMLDivElement>(null);

  const rowVirtualizer = useVirtualizer({
    count: symbols.length,
    getScrollElement: () => parentRef.current,
    estimateSize: () => 60,
    overscan: 10, // 화면 밖 10개 미리 렌더링
  });

  return (
    <div ref={parentRef} className="h-[600px] overflow-auto">
      <div
        style={{
          height: `${rowVirtualizer.getTotalSize()}px`,
          position: 'relative',
        }}
      >
        {rowVirtualizer.getVirtualItems().map((virtualRow) => (
          <div
            key={virtualRow.index}
            style={{
              position: 'absolute',
              top: 0,
              left: 0,
              width: '100%',
              height: `${virtualRow.size}px`,
              transform: `translateY(${virtualRow.start}px)`,
            }}
          >
            <SymbolRow symbol={symbols[virtualRow.index]} />
          </div>
        ))}
      </div>
    </div>
  );
}
```

**Memoization (차트 컴포넌트)**

```typescript
// React.memo for expensive chart components
import React, { memo } from 'react';

const CandlestickChart = memo(
  ({ data, options }: { data: OHLCV[]; options: ChartOptions }) => {
    // 차트 렌더링 로직
    return <div ref={chartContainerRef} />;
  },
  (prevProps, nextProps) => {
    // Custom comparison (데이터 변경 시만 리렌더)
    return JSON.stringify(prevProps.data) === JSON.stringify(nextProps.data);
  }
);
```

**Skeleton Loading**

```typescript
// shadcn/ui Skeleton
import { Skeleton } from '@/components/ui/skeleton';

function DashboardSkeleton() {
  return (
    <div className="space-y-4">
      <Skeleton className="h-12 w-full" /> {/* 헤더 */}
      <div className="grid grid-cols-4 gap-4">
        {[...Array(4)].map((_, i) => (
          <Skeleton key={i} className="h-24 w-full" /> // 자산 카드
        ))}
      </div>
      <Skeleton className="h-64 w-full" /> {/* 차트 */}
    </div>
  );
}

// Suspense와 함께 사용
<Suspense fallback={<DashboardSkeleton />}>
  <Dashboard />
</Suspense>
```

---

### 5.2 데이터 갱신 최적화

**WebSocket (실시간)**

```typescript
// Socket.IO 클라이언트
import { io, Socket } from 'socket.io-client';
import { useEffect, useState } from 'react';

function useRealtimePrice(symbol: string) {
  const [price, setPrice] = useState<number>(0);
  const [socket, setSocket] = useState<Socket | null>(null);

  useEffect(() => {
    const s = io('wss://api.tradingsystem.com');

    s.emit('subscribe', { symbol });

    s.on('price_update', (data: { symbol: string; price: number }) => {
      if (data.symbol === symbol) {
        setPrice(data.price);
      }
    });

    setSocket(s);

    return () => {
      s.emit('unsubscribe', { symbol });
      s.disconnect();
    };
  }, [symbol]);

  return price;
}
```

**SWR (캐싱 + 재검증)**

```typescript
// SWR for data fetching
import useSWR from 'swr';

const fetcher = (url: string) => fetch(url).then(r => r.json());

function usePortfolio() {
  const { data, error, mutate } = useSWR<Portfolio>(
    '/api/portfolio',
    fetcher,
    {
      refreshInterval: 60000, // 1분마다 재검증
      revalidateOnFocus: true, // 탭 포커스 시 재검증
      dedupingInterval: 5000, // 5초 내 중복 요청 방지
    }
  );

  return {
    portfolio: data,
    isLoading: !error && !data,
    isError: error,
    mutate, // 수동 재검증
  };
}
```

**Optimistic Update**

```typescript
// 주문 실행 시 즉시 UI 업데이트 (낙관적 업데이트)
async function placeOrder(order: Order) {
  // 1. UI 즉시 업데이트
  mutate(
    '/api/portfolio',
    (currentPortfolio) => {
      // 낙관적으로 포트폴리오 업데이트
      return {
        ...currentPortfolio,
        holdings: [...currentPortfolio.holdings, order],
      };
    },
    false // 재검증 안 함
  );

  // 2. API 요청
  try {
    const result = await fetch('/api/orders', {
      method: 'POST',
      body: JSON.stringify(order),
    });

    if (!result.ok) throw new Error('Order failed');

    // 3. 성공 시 서버 데이터로 재검증
    mutate('/api/portfolio');
  } catch (error) {
    // 4. 실패 시 롤백
    mutate('/api/portfolio'); // 서버 데이터로 복구
    toast({ title: 'Order failed', variant: 'destructive' });
  }
}
```

---

### 5.3 번들 크기 최적화

**Code Splitting**

```typescript
// Next.js dynamic import
import dynamic from 'next/dynamic';

const CandlestickChart = dynamic(
  () => import('@/components/charts/candlestick-chart'),
  {
    loading: () => <Skeleton className="h-96 w-full" />,
    ssr: false, // 클라이언트 전용 (TradingView Charts)
  }
);

const PerformanceChart = dynamic(
  () => import('@/components/charts/performance-chart'),
  { ssr: true } // SSR 가능
);
```

**Tree Shaking**

```typescript
// ❌ 전체 라이브러리 import (번들 크기 증가)
import _ from 'lodash';

// ✅ 필요한 함수만 import
import debounce from 'lodash/debounce';
import throttle from 'lodash/throttle';
```

**성능 목표**

| 지표 | 목표 | 측정 도구 |
|------|------|----------|
| **First Contentful Paint (FCP)** | < 1.5초 | Lighthouse |
| **Largest Contentful Paint (LCP)** | < 2.5초 | Lighthouse |
| **Time to Interactive (TTI)** | < 3.5초 | Lighthouse |
| **Total Blocking Time (TBT)** | < 300ms | Lighthouse |
| **Cumulative Layout Shift (CLS)** | < 0.1 | Lighthouse |
| **번들 크기 (JS)** | < 500KB (gzipped) | webpack-bundle-analyzer |

---

## 📱 Part 6: 모바일 반응형 디자인

### 6.1 레이아웃 변경

**Desktop (1920×1080)**

```
┌──────┬──────────────────────────────────────┐
│      │ Top Navigation                       │
│ Side ├──────────────────────────────────────┤
│ bar  │                                      │
│      │        Main Content                  │
│      │                                      │
└──────┴──────────────────────────────────────┘
```

**Tablet (768px - 1023px)**

```
┌────────────────────────────────────────────┐
│ Top Navigation                       [≡]   │
├────────────────────────────────────────────┤
│                                            │
│          Main Content (Full Width)         │
│                                            │
└────────────────────────────────────────────┘
[≡] 클릭 시 Sidebar Sheet 열림
```

**Mobile (< 768px)**

```
┌────────────────────────┐
│ Top Nav         [≡]    │
├────────────────────────┤
│                        │
│   Main Content         │
│   (단일 컬럼)            │
│                        │
├────────────────────────┤
│ [Dashboard] [Markets]  │
│ [Portfolio] [Signals]  │
└────────────────────────┘
Bottom Tab Navigation
```

**Tailwind CSS 반응형 클래스**

```typescript
<div className="
  grid
  grid-cols-1          // Mobile: 1열
  md:grid-cols-2       // Tablet: 2열
  lg:grid-cols-4       // Desktop: 4열
  gap-4
">
  {/* 자산 카드 4개 */}
</div>

<Sidebar className="
  hidden              // Mobile: 숨김
  lg:block            // Desktop: 표시
" />

<Sheet>              {/* Mobile: Sheet로 표시 */}
  <SheetTrigger asChild>
    <Button className="lg:hidden">Menu</Button>
  </SheetTrigger>
  <SheetContent side="left">
    <SidebarContent />
  </SheetContent>
</Sheet>
```

---

### 6.2 터치 최적화

**최소 터치 영역 (48px × 48px)**

```typescript
// 버튼 최소 크기
<Button className="
  min-h-[48px]
  min-w-[48px]
  md:min-h-[40px]  // Desktop: 더 작게
  md:min-w-[40px]
">
  Buy
</Button>

// 테이블 행 터치 영역
<TableRow className="
  cursor-pointer
  min-h-[60px]     // Mobile: 큰 행 높이
  md:min-h-[48px]  // Desktop: 작은 행 높이
">
  {/* ... */}
</TableRow>
```

**제스처 지원**

```typescript
// react-swipeable for mobile gestures
import { useSwipeable } from 'react-swipeable';

const handlers = useSwipeable({
  onSwipedLeft: () => navigateToNextTab(),
  onSwipedRight: () => navigateToPrevTab(),
  preventScrollOnSwipe: true,
  trackMouse: false, // 마우스 드래그 무시 (모바일 전용)
});

<div {...handlers} className="touch-pan-y">
  {/* 탭 콘텐츠 */}
</div>
```

**진동 피드백 (Haptic)**

```typescript
// 주문 확인 시 진동
function vibrate(pattern: number | number[]) {
  if ('vibrate' in navigator) {
    navigator.vibrate(pattern);
  }
}

function handleOrderPlaced() {
  vibrate(200); // 200ms 진동
  toast({ title: 'Order placed' });
}

function handleOrderFailed() {
  vibrate([100, 50, 100]); // 패턴 진동
  toast({ title: 'Order failed', variant: 'destructive' });
}
```

---

### 6.3 모바일 전용 UI

**바텀 시트 (Bottom Sheet)**

```typescript
// shadcn/ui Sheet (bottom)
<Sheet>
  <SheetTrigger asChild>
    <Button>Add Indicator</Button>
  </SheetTrigger>
  <SheetContent side="bottom" className="h-[80vh]">
    <SheetHeader>
      <SheetTitle>Add Technical Indicator</SheetTitle>
    </SheetHeader>
    <div className="grid grid-cols-2 gap-4 mt-4">
      <Button variant="outline">MA (3, 5)</Button>
      <Button variant="outline">RSI</Button>
      <Button variant="outline">MACD</Button>
      <Button variant="outline">Bollinger Bands</Button>
    </div>
  </SheetContent>
</Sheet>
```

**풀스크린 차트 (Mobile)**

```typescript
// 모바일에서 차트 클릭 시 전체 화면
function SymbolChart({ symbol }: { symbol: string }) {
  const [isFullscreen, setIsFullscreen] = useState(false);

  return (
    <>
      <div
        className="cursor-pointer md:cursor-default"
        onClick={() => setIsFullscreen(true)}
      >
        <CandlestickChart symbol={symbol} />
      </div>

      {/* Mobile Fullscreen Modal */}
      <Dialog open={isFullscreen} onOpenChange={setIsFullscreen}>
        <DialogContent className="max-w-full h-screen p-0 md:hidden">
          <div className="h-full flex flex-col">
            <div className="p-4 border-b">
              <DialogTitle>{symbol}</DialogTitle>
            </div>
            <div className="flex-1">
              <CandlestickChart symbol={symbol} fullscreen />
            </div>
          </div>
        </DialogContent>
      </Dialog>
    </>
  );
}
```

---

## 🛡️ Part 7: 접근성 (Accessibility)

### 7.1 키보드 내비게이션

```typescript
// Focus management
import { useFocusTrap } from '@/hooks/use-focus-trap';

function OrderDialog({ open, onClose }: { open: boolean; onClose: () => void }) {
  const dialogRef = useFocusTrap<HTMLDivElement>(open);

  return (
    <Dialog open={open} onOpenChange={onClose}>
      <DialogContent ref={dialogRef}>
        {/* Tab으로 모든 입력 필드 이동 가능 */}
        <Input placeholder="Symbol" autoFocus />
        <Input placeholder="Quantity" />
        <Button>Place Order</Button>
      </DialogContent>
    </Dialog>
  );
}
```

**키보드 단축키 안내**

```typescript
// 단축키 도움말
<Dialog>
  <DialogTrigger asChild>
    <Button variant="ghost">Keyboard Shortcuts (Ctrl+/)</Button>
  </DialogTrigger>
  <DialogContent>
    <DialogHeader>
      <DialogTitle>Keyboard Shortcuts</DialogTitle>
    </DialogHeader>
    <div className="space-y-2">
      <div className="flex justify-between">
        <kbd className="px-2 py-1 bg-muted rounded">Ctrl+K</kbd>
        <span>Search symbols</span>
      </div>
      <div className="flex justify-between">
        <kbd className="px-2 py-1 bg-muted rounded">B</kbd>
        <span>Buy</span>
      </div>
      <div className="flex justify-between">
        <kbd className="px-2 py-1 bg-muted rounded">S</kbd>
        <span>Sell</span>
      </div>
    </div>
  </DialogContent>
</Dialog>
```

---

### 7.2 ARIA 속성

```typescript
// 스크린 리더 지원
<Button
  aria-label="Buy TSLA"
  aria-describedby="tsla-price"
>
  Buy
</Button>

<span id="tsla-price" className="sr-only">
  Tesla stock price: $245.32, down 1.5%
</span>

// Live region for real-time updates
<div
  role="status"
  aria-live="polite"
  aria-atomic="true"
  className="sr-only"
>
  {`Portfolio value updated: ${formatCurrency(portfolioValue)}`}
</div>
```

---

## 📊 Part 8: 구현 우선순위 및 로드맵

### Phase 1: Core UI (Week 1-3)

| 작업 | 산출물 | 우선순위 |
|------|--------|---------|
| shadcn/ui 초기화 | 27개 컴포넌트 설치 | P0 |
| 레이아웃 (TopNav, Sidebar) | `layout.tsx` | P0 |
| 대시보드 화면 | `/dashboard` | P0 |
| 색상/타이포그래피 설정 | `tailwind.config.ts`, `globals.css` | P0 |
| 다크모드 전환 | `ThemeProvider` | P1 |

**산출물**

```
src/
├── app/
│   ├── layout.tsx           // Root layout (TopNav + Sidebar)
│   ├── dashboard/page.tsx   // 대시보드
│   └── globals.css          // 색상 변수
├── components/
│   ├── ui/                  // shadcn/ui
│   ├── layout/
│   │   ├── top-nav.tsx
│   │   └── sidebar.tsx
│   └── dashboard/
│       ├── portfolio-overview.tsx
│       ├── asset-distribution-card.tsx
│       └── signal-feed.tsx
└── lib/
    └── utils.ts             // cn() 유틸
```

---

### Phase 2: Charts & Data (Week 4-6)

| 작업 | 산출물 | 우선순위 |
|------|--------|---------|
| TradingView Charts 통합 | `candlestick-chart.tsx` | P0 |
| Recharts 통합 | `performance-chart.tsx`, `donut-chart.tsx` | P0 |
| 마켓 테이블 (Virtual Scrolling) | `/markets` | P0 |
| WebSocket 연결 | `useRealtimePrice` hook | P1 |
| SWR 데이터 페칭 | `usePortfolio`, `useSignals` hooks | P1 |

**산출물**

```
src/
├── components/
│   ├── charts/
│   │   ├── candlestick-chart.tsx
│   │   ├── performance-line-chart.tsx
│   │   ├── donut-chart.tsx
│   │   └── sector-heatmap.tsx
│   └── markets/
│       ├── market-table.tsx
│       ├── mini-sparkline.tsx
│       └── symbol-autocomplete.tsx
└── hooks/
    ├── use-realtime-price.ts
    ├── use-portfolio.ts
    └── use-signals.ts
```

---

### Phase 3: User Flows (Week 7-9)

| 작업 | 산출물 | 우선순위 |
|------|--------|---------|
| 리스크 프로파일 퀴즈 | `/strategy` (Step 1) | P0 |
| 전략 추천 | `/strategy` (Step 2) | P0 |
| 파라미터 조정 | `/strategy` (Step 3) | P0 |
| 주문 폼 (Buy/Sell) | `order-form.tsx` | P0 |
| 온보딩 가이드 투어 | `react-joyride` | P1 |

**산출물**

```
src/
├── app/
│   ├── strategy/page.tsx    // 전략 설정
│   ├── symbol/[id]/page.tsx // 종목 상세
│   └── onboarding/page.tsx  // 온보딩
└── components/
    ├── strategy/
    │   ├── quiz-form.tsx
    │   ├── strategy-card.tsx
    │   └── backtest-chart.tsx
    ├── symbol/
    │   ├── order-form.tsx
    │   ├── order-history.tsx
    │   └── news-feed.tsx
    └── onboarding/
        └── guided-tour.tsx
```

---

### Phase 4: Mobile & Optimization (Week 10-12)

| 작업 | 산출물 | 우선순위 |
|------|--------|---------|
| 모바일 반응형 (모든 화면) | Tailwind breakpoints | P0 |
| 바텀 탭 네비게이션 (Mobile) | `bottom-nav.tsx` | P0 |
| 풀스크린 차트 (Mobile) | `fullscreen-chart-dialog.tsx` | P1 |
| 성능 최적화 (Code Splitting) | `next/dynamic` | P1 |
| 접근성 (ARIA, 키보드) | - | P2 |

**산출물**

```
src/
├── components/
│   ├── layout/
│   │   └── bottom-nav.tsx   // Mobile only
│   └── mobile/
│       ├── fullscreen-chart-dialog.tsx
│       └── bottom-sheet.tsx
└── lighthouse-report.json   // 성능 측정 결과
```

---

## 📚 참고 자료

### 공식 문서

| 기술 | URL |
|------|-----|
| **shadcn/ui** | https://ui.shadcn.com/ |
| **Tailwind CSS** | https://tailwindcss.com/ |
| **TradingView Lightweight Charts** | https://tradingview.github.io/lightweight-charts/ |
| **Recharts** | https://recharts.org/ |
| **Next.js** | https://nextjs.org/ |
| **React** | https://react.dev/ |

### 디자인 참고

| 리소스 | URL |
|--------|-----|
| **shadcnuikit.com Dashboards** | https://shadcnuikit.com/dashboard/ |
| **TailAdmin React** | https://tailadmin.com/react |
| **Untitled UI React** | https://www.untitledui.com/react/components/dashboards |

### 금융 UI/UX 트렌드

- **Web3 UX Design Trends 2026** (Bricx Labs)
- **Crypto Trading Dashboard UI** (Dribbble)
- **AI-Powered Crypto Exchanges** (Medium)

---

## ✅ 체크리스트

### 개발 시작 전

- [ ] shadcn/ui 초기화 완료
- [ ] Tailwind CSS 설정 완료
- [ ] 색상 변수 정의 (globals.css)
- [ ] 폰트 (Inter, Roboto Mono) 설정
- [ ] 다크모드 Provider 설정

### 화면별 체크리스트

**대시보드**

- [ ] 포트폴리오 개요 카드
- [ ] 자산 분산 카드 (4개)
- [ ] 성과 라인 차트
- [ ] 최근 신호 피드
- [ ] 빠른 액션 버튼

**마켓 오버뷰**

- [ ] 탭 필터 (KRX/NYSE/Crypto)
- [ ] 검색 (Command Palette)
- [ ] 섹터 히트맵
- [ ] Virtual Scrolling 테이블
- [ ] 미니 스파크라인

**종목 상세**

- [ ] TradingView 캔들스틱 차트
- [ ] 기술적 지표 오버레이
- [ ] 주문 폼 (Buy/Sell)
- [ ] 주문 히스토리
- [ ] 뉴스 피드

**전략 설정**

- [ ] 리스크 프로파일 퀴즈
- [ ] 전략 추천 카드 (3개)
- [ ] 파라미터 조정 슬라이더
- [ ] 백테스트 결과 차트

**성과 분석**

- [ ] 누적 수익률 차트 (벤치마크 비교)
- [ ] 지표 카드 (4개)
- [ ] 월별 수익률 히트맵
- [ ] 거래 통계
- [ ] PDF 내보내기

---

## 🎯 핵심 권장사항

### Do's

| 권장 사항 | 이유 |
|----------|------|
| ✅ shadcn/ui 컴포넌트 우선 사용 | 일관성, 유지보수성 |
| ✅ Tailwind 유틸리티 클래스 사용 | 빠른 개발, 작은 번들 크기 |
| ✅ TradingView Charts (금융 차트) | 업계 표준, 고성능 |
| ✅ WebSocket 실시간 갱신 | 1초 내 데이터 반영 |
| ✅ Virtual Scrolling (500+ 항목) | 성능 유지 |
| ✅ Optimistic Update | 빠른 UI 반응 |
| ✅ Code Splitting | 초기 로딩 속도 |
| ✅ 다크모드 기본 | 금융 트레이더 선호 |

### Don'ts

| 금지 사항 | 이유 |
|----------|------|
| ❌ 인라인 스타일 남용 | Tailwind와 충돌 |
| ❌ 불필요한 라이브러리 추가 | 번들 크기 증가 |
| ❌ 동기 API 호출 | UI 블로킹 |
| ❌ 48px 미만 터치 영역 (Mobile) | 사용성 저하 |
| ❌ 실시간 데이터 polling | 서버 부하, WebSocket 사용 |
| ❌ 전체 페이지 리렌더 | 성능 저하 |

---

**문서 끝**

*이 가이드는 트레이딩 시스템 UI/UX 베스트 프랙티스를 종합한 완벽한 설계 문서입니다.*
*최종 업데이트: 2026-02-01*
