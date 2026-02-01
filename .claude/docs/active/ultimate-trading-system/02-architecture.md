# Architecture Design: Ultimate Trading System

> **Production-Ready Multi-Market Trading Platform Architecture**
>
> 작성일: 2026-02-01
> 버전: 1.0
> 기반 문서: 01-PRD.md, global-trading-system-architecture.md

---

## 1. Overview

### 1.1 System Context

Ultimate Trading System은 한국/미국 증시 + 암호화폐 3개 시장을 통합하여 개인 투자자에게 AI 기반 매매 신호와 자동화된 리스크 관리를 제공하는 프로덕션 레디 트레이딩 플랫폼입니다.

**핵심 특징:**
- **21시간 연속 트레이딩**: 한국 증시(09:00-15:30 KST) + 미국 증시(23:30-06:00 KST) + 암호화폐(24/7)
- **AI 기반 의사결정**: 기술적 분석(40%) + AI 예측(30%) + 감성 분석(20%) + 펀더멘털(10%)
- **실시간 리스크 관리**: 자동 TP/SL, 포지션 제한(최대 20종목), 일일 손실 한도(3%)

### 1.2 Design Goals

| 목표 | 지표 |
|------|------|
| **성능** | API 응답 P95 < 100ms, 페이지 FCP < 1.5초 |
| **가용성** | 99.9% Uptime (연간 8.76시간 다운타임) |
| **확장성** | 10,000 동시 사용자, 50 Celery Worker |
| **보안** | OWASP Top 10 대응, 2FA 인증, TLS 1.3 |
| **사용성** | Lighthouse 90점+, WCAG 2.1 AA 준수 |

---

## 2. Architecture

### 2.1 C4 Model - Context Diagram

```
┌──────────────────────────────────────────────────────────────┐
│                       External Users                          │
│  개인 투자자 (초보~전문가) - 웹/모바일 접속                  │
└──────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌──────────────────────────────────────────────────────────────┐
│            Ultimate Trading System (Platform)                 │
│  - AI 매매 신호 생성                                          │
│  - 자동 리스크 관리 (TP/SL)                                   │
│  - 3개 시장 통합 포트폴리오                                   │
└──────────────────────────────────────────────────────────────┘
                    │        │         │        │
        ┌───────────┘        │         │        └─────────────┐
        ▼                    ▼         ▼                      ▼
┌───────────────┐  ┌─────────────┐  ┌──────────────┐  ┌──────────────┐
│ 한국 증시     │  │ 미국 증시   │  │ 암호화폐     │  │ AI/ML 서비스 │
│ (pykrx/KIS)   │  │ (Polygon.io)│  │ (Upbit API)  │  │ (OpenAI GPT) │
└───────────────┘  └─────────────┘  └──────────────┘  └──────────────┘
```

### 2.2 C4 Model - Container Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                     Frontend Layer                               │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │ Next.js 15 App (SSR/CSR)                                  │   │
│  │ - React 19 컴포넌트                                       │   │
│  │ - shadcn/ui + Tailwind CSS 4                             │   │
│  │ - TradingView Lightweight Charts                         │   │
│  │ - TanStack Query (서버 상태)                             │   │
│  │ - Zustand (클라이언트 상태)                              │   │
│  └──────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────┘
                    │ HTTPS/WebSocket
                    ▼
┌─────────────────────────────────────────────────────────────────┐
│                     API Gateway Layer                            │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │ NGINX Load Balancer (2대)                                │   │
│  │ - Rate Limiting (100 req/min)                            │   │
│  │ - SSL Termination (TLS 1.3)                              │   │
│  │ - WebSocket Proxy                                        │   │
│  └──────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────┘
                    │
                    ▼
┌─────────────────────────────────────────────────────────────────┐
│                   Application Layer                              │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │ FastAPI Backend (Python 3.11+)                           │   │
│  │ - 비동기 처리 (async/await)                              │   │
│  │ - Pydantic 데이터 검증                                   │   │
│  │ - JWT 인증 (Access + Refresh Token)                      │   │
│  │ - Auto Scaling (3-20 인스턴스)                           │   │
│  └──────────────────────────────────────────────────────────┘   │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │ Celery Worker (분산 작업 큐)                             │   │
│  │ - 데이터 수집 Worker (시장별 분리)                       │   │
│  │ - AI 신호 생성 Worker                                    │   │
│  │ - 리밸런싱 Worker                                        │   │
│  │ - 최대 50 Worker 동시 실행                               │   │
│  └──────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────┘
                    │
                    ▼
┌─────────────────────────────────────────────────────────────────┐
│                    AI/ML Layer                                   │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │ PyTorch + Stable-Baselines3                              │   │
│  │ - LSTM 가격 예측 모델                                    │   │
│  │ - PPO/DQN 강화학습 (포트폴리오 최적화)                  │   │
│  │ - 앙상블 신호 생성                                       │   │
│  └──────────────────────────────────────────────────────────┘   │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │ OpenAI GPT-4 (감성 분석)                                 │   │
│  │ - 뉴스 요약 (3줄 요약)                                   │   │
│  │ - 감성 점수 (긍정/부정/중립)                            │   │
│  │ - 주가 영향도 예측                                       │   │
│  └──────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────┘
                    │
                    ▼
┌─────────────────────────────────────────────────────────────────┐
│                     Data Layer                                   │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │ PostgreSQL 15 + TimescaleDB 2.0                          │   │
│  │ - 시계열 데이터 (Hypertable, 월별 파티셔닝)             │   │
│  │ - Master-Slave 복제 (3 Replica)                         │   │
│  │ - Connection Pool (10-50)                                │   │
│  └──────────────────────────────────────────────────────────┘   │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │ Redis 7.0 (캐싱 + 세션 + 큐)                             │   │
│  │ - 거래일 캘린더 캐싱 (1년 TTL)                           │   │
│  │ - 가격 데이터 캐싱 (15분 TTL)                            │   │
│  │ - Celery Broker/Result Backend                           │   │
│  │ - Redis Sentinel (자동 장애 조치)                        │   │
│  └──────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────┘
                    │
                    ▼
┌─────────────────────────────────────────────────────────────────┐
│                External Data Sources                             │
│  한국: pykrx (무료) / KIS API (실시간)                          │
│  미국: Polygon.io ($99/월, 실시간 WebSocket)                   │
│  가상화폐: Upbit WebSocket (무료, 실시간)                       │
│  환율: Alpha Vantage ($50/월, USD/KRW)                          │
└─────────────────────────────────────────────────────────────────┘
```

### 2.3 Component Diagram (Application Layer)

```
┌─────────────────────────────────────────────────────────────────┐
│                     FastAPI Application                          │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │ API Routers (RESTful Endpoints)                          │  │
│  │ ┌──────────────┐  ┌──────────────┐  ┌───────────────┐   │  │
│  │ │ /auth        │  │ /market      │  │ /portfolio    │   │  │
│  │ │ /signals     │  │ /orders      │  │ /transactions │   │  │
│  │ │ /alerts      │  │ /backtests   │  │ /settings     │   │  │
│  │ └──────────────┘  └──────────────┘  └───────────────┘   │  │
│  └──────────────────────────────────────────────────────────┘  │
│                         │                                       │
│                         ▼                                       │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │ Service Layer (Business Logic)                           │  │
│  │ ┌──────────────┐  ┌──────────────┐  ┌───────────────┐   │  │
│  │ │ AuthService  │  │ MarketService│  │ TradingService│   │  │
│  │ │ SignalService│  │ RiskManager  │  │ PortfolioMgr  │   │  │
│  │ └──────────────┘  └──────────────┘  └───────────────┘   │  │
│  └──────────────────────────────────────────────────────────┘  │
│                         │                                       │
│                         ▼                                       │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │ Repository Layer (Data Access)                           │  │
│  │ ┌──────────────┐  ┌──────────────┐  ┌───────────────┐   │  │
│  │ │ UserRepo     │  │ AssetRepo    │  │ PositionRepo  │   │  │
│  │ │ SignalRepo   │  │ PriceRepo    │  │ OrderRepo     │   │  │
│  │ └──────────────┘  └──────────────┘  └───────────────┘   │  │
│  └──────────────────────────────────────────────────────────┘  │
│                         │                                       │
│                         ▼                                       │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │ Database (PostgreSQL + TimescaleDB)                      │  │
│  └──────────────────────────────────────────────────────────┘  │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

### 2.4 Dependency Rules

```
Presentation Layer (Frontend)
        ↓ (API 호출만 가능)
API Layer (FastAPI Routers)
        ↓ (Service 호출만 가능)
Service Layer (Business Logic)
        ↓ (Repository 호출만 가능)
Repository Layer (Data Access)
        ↓ (DB 직접 접근)
Data Layer (PostgreSQL/Redis)
```

**규칙:**
- Inner 레이어는 Outer 레이어를 알지 못함
- 의존성은 항상 안쪽(Domain)을 향함
- Repository는 Interface를 통해 DI (Dependency Injection)

---

## 3. Frontend Architecture

### 3.1 Next.js App Router 구조

```
app/
├── (auth)/
│   ├── login/
│   │   └── page.tsx
│   └── signup/
│       └── page.tsx
├── (dashboard)/
│   ├── layout.tsx              # 공통 레이아웃 (사이드바, 헤더)
│   ├── page.tsx                # 대시보드 홈
│   ├── market/
│   │   └── page.tsx            # 시장 탐색
│   ├── chart/[symbol]/
│   │   └── page.tsx            # 종목 차트 (동적 라우팅)
│   ├── portfolio/
│   │   └── page.tsx            # 포트폴리오
│   ├── transactions/
│   │   └── page.tsx            # 거래 내역
│   ├── alerts/
│   │   └── page.tsx            # 알림 설정
│   └── settings/
│       └── page.tsx            # 설정
└── api/                        # API Routes (BFF 패턴)
    ├── auth/
    │   └── route.ts
    └── websocket/
        └── route.ts
```

### 3.2 컴포넌트 트리 (shadcn/ui 기반)

```
App
├── Providers
│   ├── ThemeProvider (다크 모드)
│   ├── TanStackQueryProvider (서버 상태)
│   └── ZustandProvider (클라이언트 상태)
│
├── Layout
│   ├── Header
│   │   ├── Logo
│   │   ├── NavigationMenu (shadcn/ui)
│   │   └── UserMenu (Avatar + Dropdown)
│   ├── Sidebar (Sheet - 모바일)
│   └── Footer
│
└── Pages
    ├── DashboardPage
    │   ├── PortfolioSummaryCard (Card)
    │   ├── AssetAllocationChart (Chart - Pie)
    │   ├── HoldingsTable (Data Table)
    │   └── TopSignalsCard (Card + Badge)
    │
    ├── MarketPage
    │   ├── SearchBar (Input + Command)
    │   ├── MarketTabs (Tabs - KRX/NYSE/CRYPTO)
    │   └── StockListTable (Data Table + 실시간 업데이트)
    │
    ├── ChartPage
    │   ├── TradingViewChart (Lightweight Charts)
    │   ├── TimeframeButtons (Button Group)
    │   ├── IndicatorSelector (Popover)
    │   └── OrderPanel (Sheet - 모바일)
    │
    ├── PortfolioPage
    │   ├── PortfolioValueChart (Chart - Area)
    │   ├── PeriodSelector (Button Group)
    │   └── PositionsTable (Data Table)
    │
    ├── TransactionsPage
    │   ├── FilterPanel (Select + DatePicker)
    │   ├── TransactionTable (Data Table)
    │   └── ExportButton (Button)
    │
    ├── AlertsPage
    │   ├── AlertCard (Card + Switch)
    │   └── CreateAlertDialog (Dialog)
    │
    └── SettingsPage
        ├── ProfileSection (Input + Button)
        ├── SecuritySection (Switch + Dialog)
        └── ThemeSection (RadioGroup)
```

### 3.3 상태 관리

**TanStack Query (서버 상태)**
```tsx
// 실시간 가격 데이터
useQuery({
  queryKey: ['price', symbol],
  queryFn: () => fetchPrice(symbol),
  refetchInterval: 1000, // 1초마다 갱신
})

// 포트폴리오 데이터
useQuery({
  queryKey: ['portfolio'],
  queryFn: fetchPortfolio,
})
```

**Zustand (클라이언트 상태)**
```tsx
interface AppStore {
  theme: 'light' | 'dark';
  selectedMarket: 'KRX' | 'NYSE' | 'CRYPTO';
  toggleTheme: () => void;
  setMarket: (market: string) => void;
}

const useAppStore = create<AppStore>((set) => ({
  theme: 'dark',
  selectedMarket: 'KRX',
  toggleTheme: () => set((state) => ({
    theme: state.theme === 'light' ? 'dark' : 'light'
  })),
  setMarket: (market) => set({ selectedMarket: market }),
}));
```

### 3.4 shadcn/ui 컴포넌트 매핑

| 화면 | shadcn/ui 컴포넌트 |
|------|-------------------|
| **대시보드** | Card, Chart (Pie/Area), Badge, Data Table |
| **시장** | Input, Command, Tabs, Data Table |
| **차트** | Button, Popover, Sheet (모바일) |
| **주문** | Tabs, Input, Select, Slider, Dialog |
| **포트폴리오** | Chart (Area/Line), Data Table, Badge |
| **거래 내역** | Data Table, DatePicker, Select, Button |
| **알림** | Card, Switch, Dialog, Input |
| **설정** | Input, Switch, Select, RadioGroup, Button |

---

## 4. Backend Architecture

### 4.1 FastAPI 레이어 구조

```
src/
├── api/                        # API Routers
│   ├── v1/
│   │   ├── auth.py             # 인증/인가 (JWT)
│   │   ├── market.py           # 시장 데이터 조회
│   │   ├── signals.py          # AI 신호 조회
│   │   ├── orders.py           # 주문 실행
│   │   ├── portfolio.py        # 포트폴리오 조회
│   │   ├── transactions.py     # 거래 내역
│   │   ├── alerts.py           # 알림 설정
│   │   ├── backtests.py        # 백테스팅
│   │   └── settings.py         # 사용자 설정
│   └── deps.py                 # Dependency Injection
│
├── services/                   # Business Logic
│   ├── auth_service.py
│   ├── market_service.py
│   ├── signal_service.py       # AI 신호 생성 로직
│   ├── trading_service.py      # 주문 실행 로직
│   ├── risk_manager.py         # TP/SL 관리
│   └── portfolio_manager.py    # 포트폴리오 관리
│
├── repositories/               # Data Access
│   ├── user_repo.py
│   ├── asset_repo.py
│   ├── price_repo.py
│   ├── signal_repo.py
│   ├── position_repo.py
│   └── order_repo.py
│
├── models/                     # SQLAlchemy Models
│   ├── user.py
│   ├── asset.py
│   ├── price.py
│   ├── signal.py
│   ├── position.py
│   └── order.py
│
├── schemas/                    # Pydantic Schemas
│   ├── auth.py
│   ├── market.py
│   ├── signal.py
│   ├── order.py
│   └── portfolio.py
│
├── core/                       # 공통 설정
│   ├── config.py               # 환경 변수
│   ├── security.py             # JWT, 암호화
│   └── database.py             # DB 연결
│
├── workers/                    # Celery Workers
│   ├── krx_worker.py           # 한국 증시 데이터 수집
│   ├── us_worker.py            # 미국 증시 데이터 수집
│   ├── crypto_worker.py        # 가상화폐 실시간 스트리밍
│   ├── signal_worker.py        # AI 신호 생성
│   └── rebalance_worker.py     # 포트폴리오 리밸런싱
│
└── ml/                         # AI/ML Models
    ├── lstm_model.py           # 가격 예측
    ├── rl_model.py             # 강화학습 (PPO/DQN)
    ├── sentiment_analyzer.py   # GPT-4 감성 분석
    └── ensemble.py             # 앙상블 신호
```

### 4.2 도메인 분리

| 도메인 | 책임 | 주요 엔티티 |
|--------|------|------------|
| **User** | 인증/인가, 프로필 관리 | User, Session, RiskProfile |
| **Portfolio** | 자산 관리, 손익 계산 | Portfolio, Position, Transaction |
| **Trading** | 주문 실행, TP/SL 관리 | Order, TPSLOrder |
| **Market** | 시장 데이터 조회, 종목 검색 | Asset, Price, MarketData |
| **Signal** | AI 신호 생성, 백테스팅 | Signal, Strategy, Backtest |

### 4.3 API 엔드포인트 목록 (26개 FR 기반)

| 엔드포인트 | 메서드 | 설명 | FR 매핑 |
|----------|--------|------|---------|
| `/api/v1/auth/register` | POST | 회원가입 | FR-1 |
| `/api/v1/auth/login` | POST | 로그인 (JWT 발급) | FR-1 |
| `/api/v1/auth/2fa/enable` | POST | 2FA 활성화 | FR-1 |
| `/api/v1/market/prices` | GET | 실시간 시세 조회 | FR-2 |
| `/api/v1/market/search` | GET | 종목 검색 | FR-7 |
| `/api/v1/signals/generate` | POST | AI 신호 생성 | FR-3 |
| `/api/v1/signals/list` | GET | 신호 조회 | FR-3 |
| `/api/v1/orders/create` | POST | 주문 실행 | FR-9 |
| `/api/v1/orders/cancel` | DELETE | 주문 취소 | FR-9 |
| `/api/v1/portfolio/summary` | GET | 포트폴리오 요약 | FR-5, FR-6 |
| `/api/v1/portfolio/positions` | GET | 보유 종목 조회 | FR-5 |
| `/api/v1/transactions/history` | GET | 거래 내역 조회 | FR-10 |
| `/api/v1/transactions/export` | GET | CSV 다운로드 | FR-10 |
| `/api/v1/alerts/create` | POST | 알림 생성 | FR-11 |
| `/api/v1/alerts/list` | GET | 알림 조회 | FR-11 |
| `/api/v1/settings/profile` | PUT | 프로필 수정 | FR-12 |
| `/api/v1/settings/theme` | PUT | 테마 변경 | FR-12 |
| `/api/v1/risk/profile` | POST | 리스크 프로파일링 | FR-13 |
| `/api/v1/backtests/run` | POST | 백테스팅 실행 | FR-16 |
| `/api/v1/backtests/results` | GET | 백테스팅 결과 조회 | FR-16 |
| `/api/v1/news/summary` | GET | GPT-4 뉴스 요약 | FR-21 |
| `/api/v1/tax/calculate` | GET | 세금 계산 | FR-22 |
| `/api/v1/calendar/trading-days` | GET | 거래일 조회 | FR-26 |
| `/api/v1/community/strategies` | GET | 전략 공유 조회 | FR-17 |
| `/api/v1/leaderboard/rankings` | GET | 수익률 랭킹 | FR-18 |
| `/api/v1/automation/toggle` | POST | 자동매매 on/off | FR-15 |

---

## 5. Data Layer Architecture

### 5.1 TimescaleDB 하이퍼테이블 설계

**파티셔닝 전략:**
- **시간 기반 파티셔닝**: 월별 자동 파티션 생성
- **보관 정책**: 1분봉(30일), 5분봉(90일), 일봉(5년), 신호(1년)

**하이퍼테이블 목록:**
```sql
-- 가격 데이터 (핵심)
SELECT create_hypertable('prices', 'timestamp', chunk_time_interval => INTERVAL '1 month');

-- 신호 데이터
SELECT create_hypertable('signals', 'signal_time', chunk_time_interval => INTERVAL '1 month');

-- 포지션 (entry_date 기준)
SELECT create_hypertable('positions', 'entry_date', chunk_time_interval => INTERVAL '1 month');

-- 거래 내역
SELECT create_hypertable('transactions', 'executed_at', chunk_time_interval => INTERVAL '1 month');

-- 환율 데이터
SELECT create_hypertable('exchange_rates', 'timestamp', chunk_time_interval => INTERVAL '1 day');
```

### 5.2 Redis 캐싱 전략

| 키 패턴 | TTL | 용도 |
|---------|-----|------|
| `price:{asset_id}:{date}` | 15분 | 일일 가격 데이터 |
| `calendar:{market}:{year}` | 1년 | 거래일 캘린더 |
| `fx:USD-KRW:latest` | 1시간 | 최신 환율 |
| `signal:{asset_id}:latest` | 5분 | 최신 AI 신호 |
| `session:{user_id}` | 30분 | 사용자 세션 |
| `rate_limit:{ip}` | 1분 | Rate Limiting |

### 5.3 데이터 파이프라인

```
┌─────────────────────────────────────────────────────────────┐
│ Phase 1: 데이터 수집 (Celery Workers)                       │
├─────────────────────────────────────────────────────────────┤
│ KRXWorker     → pykrx API      → 한국 증시 EOD 데이터       │
│ USWorker      → Polygon.io API → 미국 증시 실시간 데이터    │
│ CryptoWorker  → Upbit WebSocket → 가상화폐 실시간 스트리밍  │
│ FXWorker      → Alpha Vantage  → USD/KRW 환율 (1시간마다)  │
└─────────────────────────────────────────────────────────────┘
                    ↓ (저장)
┌─────────────────────────────────────────────────────────────┐
│ Phase 2: 데이터 정규화 (UTC 변환)                          │
├─────────────────────────────────────────────────────────────┤
│ TimezoneManager                                              │
│ - KST → UTC, EST → UTC                                      │
│ - DST 자동 처리 (pytz)                                      │
│ - 시장별 거래일 캘린더 적용                                 │
└─────────────────────────────────────────────────────────────┘
                    ↓ (저장)
┌─────────────────────────────────────────────────────────────┐
│ Phase 3: 지표 계산 (Celery Task)                           │
├─────────────────────────────────────────────────────────────┤
│ TA-Lib / pandas-ta                                           │
│ - MA (3, 5, 20, 60, 120일)                                  │
│ - RSI (14일), MACD (12, 26, 9)                              │
│ - Bollinger Band (20일, 2σ)                                 │
│ - ATR (14일) - 변동성                                       │
└─────────────────────────────────────────────────────────────┘
                    ↓
┌─────────────────────────────────────────────────────────────┐
│ Phase 4: AI 신호 생성 (ML Worker)                          │
├─────────────────────────────────────────────────────────────┤
│ JessieStrategy (3MA/5MA + 전고점 돌파)                      │
│ + LSTM 가격 예측 (30%)                                      │
│ + GPT-4 감성 분석 (20%)                                     │
│ + 펀더멘털 (10%)                                            │
│ → 앙상블 신호 (신뢰도 70%+만 표시)                         │
└─────────────────────────────────────────────────────────────┘
                    ↓
┌─────────────────────────────────────────────────────────────┐
│ Phase 5: 리스크 관리 (RiskManager)                         │
├─────────────────────────────────────────────────────────────┤
│ - TP/SL 자동 설정 (매수 체결 즉시)                         │
│ - 포지션 크기 검증 (최대 20종목)                            │
│ - 일일 손실 한도 체크 (3%)                                  │
│ - 월간 손실 한도 체크 (8%)                                  │
└─────────────────────────────────────────────────────────────┘
```

---

## 6. AI/ML Pipeline Architecture

### 6.1 모델 학습 파이프라인

```
┌─────────────────────────────────────────────────────────────┐
│ Step 1: 데이터 준비                                         │
├─────────────────────────────────────────────────────────────┤
│ TimescaleDB → pandas DataFrame                              │
│ - 학습 데이터: 2021-2023 (3년)                             │
│ - 검증 데이터: 2024-2025 (2년)                             │
│ - Feature Engineering: MA, RSI, MACD, Volume, etc.         │
└─────────────────────────────────────────────────────────────┘
                    ↓
┌─────────────────────────────────────────────────────────────┐
│ Step 2: 모델 학습 (PyTorch)                                │
├─────────────────────────────────────────────────────────────┤
│ LSTM 가격 예측 모델                                         │
│ - 입력: 과거 60일 OHLCV + 지표                             │
│ - 출력: 익일 종가 예측                                      │
│ - Loss: MSE                                                 │
│ - Optimizer: Adam (lr=0.001)                                │
│ - Epochs: 100 (Early Stopping)                              │
└─────────────────────────────────────────────────────────────┘
                    ↓
┌─────────────────────────────────────────────────────────────┐
│ Step 3: 강화학습 (Stable-Baselines3)                       │
├─────────────────────────────────────────────────────────────┤
│ PPO/DQN 포트폴리오 최적화                                   │
│ - 상태: 보유 포지션, 현금 비율, 시장 상태                  │
│ - 행동: 매수, 매도, 홀드                                    │
│ - 보상: Sharpe Ratio 최대화                                 │
│ - 학습 에피소드: 1,000회                                    │
└─────────────────────────────────────────────────────────────┘
                    ↓
┌─────────────────────────────────────────────────────────────┐
│ Step 4: 모델 배포 (FastAPI Endpoint)                       │
├─────────────────────────────────────────────────────────────┤
│ /api/v1/ml/predict                                          │
│ - 입력: 종목 코드, 날짜                                     │
│ - 출력: 예측 가격, 신뢰도                                   │
│ - 응답 시간: < 5초                                          │
└─────────────────────────────────────────────────────────────┘
```

### 6.2 추론 서비스 아키텍처

```python
# ml/inference_service.py
class InferenceService:
    """모델 추론 서비스"""

    def __init__(self):
        self.lstm_model = load_model('lstm_v1.pt')
        self.rl_agent = load_agent('ppo_v1.zip')

    async def predict_price(self, asset_id: int, date: date) -> float:
        """LSTM 가격 예측"""
        # 과거 60일 데이터 조회
        historical_data = await get_historical_prices(asset_id, days=60)

        # Feature 생성
        features = self.prepare_features(historical_data)

        # 예측
        prediction = self.lstm_model(features)

        return prediction.item()

    async def suggest_action(self, portfolio_state: dict) -> str:
        """강화학습 행동 추천"""
        # 상태 벡터 생성
        state = self.prepare_state(portfolio_state)

        # 행동 선택
        action, _ = self.rl_agent.predict(state)

        return action  # 'BUY', 'SELL', 'HOLD'
```

### 6.3 앙상블 신호 생성 로직

```python
# services/signal_service.py
class SignalService:
    """앙상블 신호 생성"""

    async def generate_ensemble_signal(self, asset_id: int) -> Signal:
        """4개 소스 통합 신호"""

        # 1. 기술적 분석 (40%)
        ta_signal = await self.technical_analysis(asset_id)
        ta_score = ta_signal.confidence * 0.40

        # 2. LSTM 예측 (30%)
        lstm_signal = await self.lstm_prediction(asset_id)
        lstm_score = lstm_signal.confidence * 0.30

        # 3. GPT-4 감성 분석 (20%)
        sentiment_signal = await self.sentiment_analysis(asset_id)
        sentiment_score = sentiment_signal.confidence * 0.20

        # 4. 펀더멘털 (10%)
        fundamental_signal = await self.fundamental_analysis(asset_id)
        fundamental_score = fundamental_signal.confidence * 0.10

        # 앙상블 점수
        total_score = ta_score + lstm_score + sentiment_score + fundamental_score

        # 신뢰도 70% 이상만 표시
        if total_score >= 0.70:
            return Signal(
                asset_id=asset_id,
                signal_type='BUY' if total_score >= 0.75 else 'WATCH',
                confidence=total_score,
                sources=['TA', 'LSTM', 'GPT4', 'FUNDAMENTAL']
            )

        return None
```

---

## 7. Infrastructure Architecture

### 7.1 Kubernetes 클러스터 구성

```yaml
# k8s/cluster-topology.yaml
클러스터: ultimate-trading-cluster
노드 수: 3 (Master 1, Worker 2)

┌────────────────────────────────────────────────────┐
│ Node 1 (Master + Worker)                           │
│ - Control Plane                                    │
│ - NGINX Ingress Controller                         │
│ - FastAPI Pods (3 Replica)                         │
│ - Redis Sentinel (Primary)                         │
└────────────────────────────────────────────────────┘

┌────────────────────────────────────────────────────┐
│ Node 2 (Worker)                                    │
│ - FastAPI Pods (3 Replica)                         │
│ - Celery Worker Pods (10 Replica)                  │
│ - PostgreSQL Primary                                │
└────────────────────────────────────────────────────┘

┌────────────────────────────────────────────────────┐
│ Node 3 (Worker)                                    │
│ - FastAPI Pods (3 Replica)                         │
│ - Celery Worker Pods (10 Replica)                  │
│ - PostgreSQL Replica (Read Only)                   │
└────────────────────────────────────────────────────┘
```

**Deployment 설정:**
```yaml
# k8s/fastapi-deployment.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: fastapi-backend
spec:
  replicas: 3
  selector:
    matchLabels:
      app: fastapi
  template:
    metadata:
      labels:
        app: fastapi
    spec:
      containers:
      - name: fastapi
        image: ultimate-trading/fastapi:latest
        ports:
        - containerPort: 8000
        resources:
          requests:
            memory: "512Mi"
            cpu: "500m"
          limits:
            memory: "2Gi"
            cpu: "2000m"
        env:
        - name: DATABASE_URL
          valueFrom:
            secretKeyRef:
              name: db-secret
              key: url
        livenessProbe:
          httpGet:
            path: /health
            port: 8000
          initialDelaySeconds: 30
          periodSeconds: 10
        readinessProbe:
          httpGet:
            path: /ready
            port: 8000
          initialDelaySeconds: 10
          periodSeconds: 5
```

### 7.2 CI/CD 파이프라인 (GitHub Actions)

```yaml
# .github/workflows/deploy.yml
name: Deploy to Production

on:
  push:
    branches: [main]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - name: Run Tests
        run: |
          pytest tests/ --cov=src --cov-report=xml

  build:
    needs: test
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - name: Build Docker Image
        run: |
          docker build -t ultimate-trading/fastapi:${{ github.sha }} .
          docker tag ultimate-trading/fastapi:${{ github.sha }} ultimate-trading/fastapi:latest
      - name: Push to Registry
        run: |
          docker push ultimate-trading/fastapi:${{ github.sha }}
          docker push ultimate-trading/fastapi:latest

  deploy:
    needs: build
    runs-on: ubuntu-latest
    steps:
      - name: Deploy to Kubernetes
        run: |
          kubectl set image deployment/fastapi-backend fastapi=ultimate-trading/fastapi:${{ github.sha }}
          kubectl rollout status deployment/fastapi-backend
```

### 7.3 모니터링 스택

```
┌────────────────────────────────────────────────────┐
│ Prometheus (메트릭 수집)                           │
│ - FastAPI 응답 시간 (P50, P95, P99)                │
│ - Celery 작업 큐 길이                              │
│ - DB Connection Pool 사용률                        │
│ - Redis 메모리 사용률                              │
└────────────────────────────────────────────────────┘
                    ↓
┌────────────────────────────────────────────────────┐
│ Grafana (시각화)                                   │
│ - 대시보드: API Performance, DB Health, Worker     │
│ - 알림: CPU > 80%, 응답 시간 > 200ms               │
└────────────────────────────────────────────────────┘
                    ↓
┌────────────────────────────────────────────────────┐
│ Sentry (에러 추적)                                 │
│ - Python 예외 자동 캡처                            │
│ - JS 에러 모니터링                                 │
│ - 알림: Slack 연동                                 │
└────────────────────────────────────────────────────┘
```

---

## 8. Security Architecture

### 8.1 인증/인가 플로우

```
┌────────────────────────────────────────────────────┐
│ Step 1: 로그인                                     │
│ POST /api/v1/auth/login                            │
│ { email, password }                                │
│                                                    │
│ → bcrypt 비밀번호 검증                             │
│ → JWT 토큰 생성                                    │
│   - Access Token (30분)                            │
│   - Refresh Token (7일)                            │
└────────────────────────────────────────────────────┘
                    ↓
┌────────────────────────────────────────────────────┐
│ Step 2: 2FA 인증 (선택)                            │
│ POST /api/v1/auth/2fa/verify                       │
│ { otp_code }                                       │
│                                                    │
│ → TOTP 검증 (Google Authenticator)                │
│ → 세션 활성화                                      │
└────────────────────────────────────────────────────┘
                    ↓
┌────────────────────────────────────────────────────┐
│ Step 3: API 요청                                   │
│ GET /api/v1/portfolio                              │
│ Headers: Authorization: Bearer <access_token>      │
│                                                    │
│ → JWT 검증 (서명, 만료 시간)                       │
│ → 권한 체크 (RBAC)                                 │
│ → 응답                                             │
└────────────────────────────────────────────────────┘
                    ↓
┌────────────────────────────────────────────────────┐
│ Step 4: 토큰 갱신 (30분 후)                        │
│ POST /api/v1/auth/refresh                          │
│ { refresh_token }                                  │
│                                                    │
│ → Refresh Token 검증                               │
│ → 새 Access Token 발급                             │
└────────────────────────────────────────────────────┘
```

### 8.2 API Gateway 보안

```
NGINX Ingress Controller
├── Rate Limiting: 100 req/min (사용자당)
├── CORS: 허용 도메인 화이트리스트
├── DDoS Protection: Fail2ban + CloudFlare
├── SSL/TLS 1.3: Let's Encrypt 인증서
└── IP Whitelist: Admin API (/api/v1/admin/*)
```

### 8.3 데이터 암호화 전략

| 레이어 | 암호화 방법 |
|--------|------------|
| **전송** | TLS 1.3 (HTTPS, WSS) |
| **저장** | PostgreSQL TDE (Transparent Data Encryption) |
| **비밀번호** | bcrypt (salt rounds: 12) |
| **API 키** | AES-256-GCM |
| **JWT** | RS256 (RSA 비대칭 키) |

---

## 9. Scalability & Fault Tolerance

### 9.1 Auto Scaling 정책

**Horizontal Pod Autoscaler (HPA):**
```yaml
# k8s/hpa.yaml
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: fastapi-hpa
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: fastapi-backend
  minReplicas: 3
  maxReplicas: 20
  metrics:
  - type: Resource
    resource:
      name: cpu
      target:
        type: Utilization
        averageUtilization: 70
  - type: Resource
    resource:
      name: memory
      target:
        type: Utilization
        averageUtilization: 80
```

**Celery Worker Auto Scaling:**
```python
# workers/autoscale.py
CELERY_WORKER_AUTOSCALE = '50,10'  # 최대 50, 최소 10
CELERY_WORKER_PREFETCH_MULTIPLIER = 4
```

### 9.2 장애 복구 전략

| 컴포넌트 | 장애 감지 | 복구 전략 | RTO | RPO |
|---------|----------|----------|-----|-----|
| **FastAPI** | Liveness Probe (10초) | K8s Auto Restart | < 30초 | 0분 |
| **PostgreSQL** | pg_isready (5초) | Master → Replica Failover | < 5분 | < 1분 |
| **Redis** | Redis Sentinel | Auto Failover | < 1분 | 0분 |
| **Celery** | Flower 모니터링 | 수동 재시작 | < 10분 | < 15분 |

### 9.3 백업 및 복원

**PostgreSQL 백업:**
```bash
# 전체 백업 (일 1회, 03:00 KST)
pg_dump -Fc ultimate_trading > backup_$(date +%Y%m%d).dump

# 증분 백업 (15분마다, WAL 아카이빙)
archive_command = 'cp %p /mnt/wal_archive/%f'
```

**Redis 백업:**
```bash
# RDB 스냅샷 (시간마다)
save 3600 1

# AOF (실시간 로그)
appendonly yes
appendfsync everysec
```

---

## 10. Technical Decisions

### 10.1 Patterns Used

| 패턴 | 설명 | 적용 이유 |
|------|------|----------|
| **Repository Pattern** | 데이터 액세스 추상화 | DB 교체 용이성, 테스트 용이성 |
| **Service Layer** | 비즈니스 로직 분리 | 재사용성, 유지보수성 |
| **Dependency Injection** | 의존성 주입 | 느슨한 결합, 테스트 용이성 |
| **CQRS (읽기/쓰기 분리)** | 읽기는 Replica, 쓰기는 Master | 성능 최적화 |
| **Event-Driven** | Celery + Redis 메시지 큐 | 비동기 처리, 확장성 |
| **BFF (Backend for Frontend)** | Next.js API Routes | 클라이언트 맞춤 API |

### 10.2 Trade-offs

| 결정 | 선택 | 대안 | 선택 이유 |
|------|------|------|----------|
| **DB** | PostgreSQL + TimescaleDB | MongoDB (NoSQL) | 시계열 데이터 최적화, ACID 보장 |
| **캐싱** | Redis | Memcached | 영속성, 자료구조 다양성 |
| **API** | FastAPI | Django REST, Flask | 비동기 성능, 자동 문서화 |
| **프론트엔드** | Next.js 15 | Vite + React | SSR, SEO, App Router |
| **차트** | TradingView Lightweight | Recharts, D3.js | 전문성, 성능, 커뮤니티 |
| **ML** | PyTorch | TensorFlow | 동적 그래프, 커뮤니티 |
| **오케스트레이션** | Kubernetes | Docker Swarm | 생태계, 자동 스케일링 |

---

## 11. File Structure

```
ultimate-trading-system/
├── frontend/                   # Next.js 15 Frontend
│   ├── app/                    # App Router
│   │   ├── (auth)/
│   │   ├── (dashboard)/
│   │   └── api/
│   ├── components/             # React 컴포넌트
│   │   ├── ui/                 # shadcn/ui 컴포넌트
│   │   ├── charts/             # TradingView Charts
│   │   └── features/           # 기능별 컴포넌트
│   ├── lib/                    # 유틸리티
│   ├── hooks/                  # Custom Hooks
│   └── styles/                 # Tailwind CSS
│
├── backend/                    # FastAPI Backend
│   ├── src/
│   │   ├── api/                # API Routers
│   │   ├── services/           # Business Logic
│   │   ├── repositories/       # Data Access
│   │   ├── models/             # SQLAlchemy Models
│   │   ├── schemas/            # Pydantic Schemas
│   │   ├── core/               # 설정
│   │   ├── workers/            # Celery Workers
│   │   └── ml/                 # AI/ML Models
│   ├── tests/                  # pytest 테스트
│   ├── migrations/             # Alembic 마이그레이션
│   └── requirements.txt
│
├── k8s/                        # Kubernetes 설정
│   ├── deployments/
│   ├── services/
│   ├── ingress/
│   └── configmaps/
│
├── scripts/                    # 운영 스크립트
│   ├── deploy.sh
│   ├── backup.sh
│   └── migrate.sh
│
├── .github/
│   └── workflows/
│       └── deploy.yml          # CI/CD
│
├── docker-compose.yml          # 로컬 개발 환경
└── README.md
```

---

## 12. 검증 기준

### 12.1 성능 검증

- [ ] API 응답 시간 P95 < 100ms (Prometheus 측정)
- [ ] 페이지 로드 시간 FCP < 1.5초 (Lighthouse 90점+)
- [ ] WebSocket 지연 < 50ms (서버 로그 분석)
- [ ] TimescaleDB 쿼리 10,000 TPS (pgbench 벤치마크)
- [ ] 동시 사용자 10,000명 (K6 부하 테스트 통과)

### 12.2 보안 검증

- [ ] OWASP Top 10 취약점 0건 (침투 테스트 통과)
- [ ] 2FA 활성화 사용자 로그인 성공률 99%+
- [ ] API Rate Limiting 정상 동작 (100 req/min 초과 시 429 에러)
- [ ] JWT 토큰 탈취 시 Refresh Token 즉시 무효화
- [ ] SQL Injection, XSS 공격 차단 (Snyk 스캔 통과)

### 12.3 가용성 검증

- [ ] Uptime 99.9% (월간 43분 다운타임 이내)
- [ ] RTO < 1시간 (장애 복구 시간)
- [ ] RPO < 15분 (데이터 손실 최소화)
- [ ] MTTR < 30분 (평균 복구 시간)

---

**문서 끝**

*작성일: 2026-02-01*
*버전: 1.0*
*기반 문서: 01-PRD.md, global-trading-system-architecture.md, 02-ui-ux-design-guide.md*
