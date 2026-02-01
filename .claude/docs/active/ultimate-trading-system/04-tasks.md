# Tasks: Ultimate Trading System - Phase 1

> **Week 1-8: Paper Trading MVP**
>
> 작성일: 2026-02-01
> 버전: 1.0
> 기반 문서: 01-PRD.md, 02-architecture.md, 03-ERD.md

---

## Summary

- **Total Tasks**: 26개
- **Duration**: Week 1-8 (8주)
- **Goal**: Paper Trading 가능한 MVP 완성
- **Domain Distribution**:
  - Infrastructure/DevOps: 6개
  - Backend: 13개
  - Frontend: 6개
  - QA: 1개

---

## Task List by Week

### Week 1-2: Infrastructure Setup

#### TASK-001: Setup Kubernetes cluster and base infrastructure
- **Layer**: Infrastructure
- **Priority**: P0
- **Estimated Hours**: 16h
- **Dependencies**: None

**Acceptance Criteria:**

*로컬 환경 (minikube):*
- [x] K8s cluster operational (1 node)
- [x] NGINX Ingress Controller installed (minikube addon)
- [x] Self-signed TLS certificates configured
- [x] Namespaces created (development, staging, production, monitoring)
- [x] kubectl access configured

*프로덕션 환경 (향후):*
- [ ] K8s cluster operational with 3 nodes (GKE/EKS/AKS)
- [ ] NGINX Ingress Controller with HA
- [ ] SSL/TLS 1.3 certificates (Let's Encrypt + cert-manager)
- [ ] Namespaces with resource quotas

**Deliverables:**
- k8s/cluster-topology.yaml
- k8s/ingress/nginx-ingress.yaml
- k8s/namespaces.yaml

---

#### TASK-002: Setup PostgreSQL 15 + TimescaleDB database
- **Layer**: Infrastructure
- **Priority**: P0
- **Estimated Hours**: 12h
- **Dependencies**: TASK-001

**Acceptance Criteria:**

*로컬 환경 (minikube):*
- [x] PostgreSQL 15 deployed on K8s with StatefulSet (1 replica)
- [x] TimescaleDB 2.25.0 extension enabled
- [x] Database connection validated
- [x] Persistent storage (10Gi PVC)

*프로덕션 환경 (향후):*
- [ ] Master-Slave replication (3 replicas)
- [ ] Connection pooling (PgBouncer)
- [ ] Automated backups (daily + incremental)

**TDD Workflow:**
- RED: Write connection test (should connect with < 100ms latency)
- GREEN: Deploy PostgreSQL StatefulSet
- REFACTOR: Optimize connection pool settings

---

#### TASK-003: Setup Redis 7.0 with Sentinel
- **Layer**: Infrastructure
- **Priority**: P0
- **Estimated Hours**: 10h
- **Dependencies**: TASK-001

**Acceptance Criteria:**
- [ ] Redis deployed with 3 nodes (1 Primary + 2 Replicas)
- [ ] Redis Sentinel configured for automatic failover
- [ ] Celery broker/backend configured
- [ ] Cache TTL policies configured (15min for prices, 1 year for calendar)
- [ ] Monitoring configured (Prometheus exporter)

**TDD Workflow:**
- RED: Write failover test (sentinel should promote replica in < 1min)
- GREEN: Deploy Redis StatefulSet + Sentinel
- REFACTOR: Tune eviction policies

---

#### TASK-004: Create database schema and migrations
- **Layer**: Application (Database)
- **Priority**: P0
- **Estimated Hours**: 14h
- **Dependencies**: TASK-002

**Acceptance Criteria:**
- [ ] All 20+ tables created with correct schema
- [ ] TimescaleDB hypertables configured (prices, signals, positions, transactions)
- [ ] Foreign key constraints applied (CASCADE delete)
- [ ] Indexes created (composite indexes for frequent queries)
- [ ] Seed data loaded (markets, strategies, sample assets)

**TDD Workflow:**
- RED: Write schema validation tests
- GREEN: Create Alembic migration files
- REFACTOR: Optimize index strategy

**Files:**
- backend/migrations/001_initial_schema.py
- backend/tests/test_schema_validation.py

---

#### TASK-005: Implement User authentication domain (JWT + 2FA)
- **Layer**: Domain
- **Priority**: P0
- **Estimated Hours**: 18h
- **Dependencies**: TASK-004

**Acceptance Criteria:**
- [ ] User registration endpoint with email verification
- [ ] Login endpoint with JWT (Access 30min + Refresh 7 days)
- [ ] 2FA TOTP implementation (Google Authenticator compatible)
- [ ] Password hashing with bcrypt (salt rounds: 12)
- [ ] Login attempt tracking (5 failed attempts = 10min lockout)

**TDD Workflow:**
- RED: Write auth tests (login, 2FA, token refresh)
- GREEN: Implement AuthService + JWT utilities
- REFACTOR: Extract security config

**Files:**
- backend/src/services/auth_service.py
- backend/src/api/v1/auth.py
- backend/src/core/security.py
- backend/tests/test_auth_service.py

---

#### TASK-006: Setup Celery worker infrastructure
- **Layer**: Infrastructure
- **Priority**: P0
- **Estimated Hours**: 12h
- **Dependencies**: TASK-003

**Acceptance Criteria:**
- [ ] Celery worker deployment (10-50 workers with autoscaling)
- [ ] Redis broker/backend configuration
- [ ] Celery beat scheduler for periodic tasks
- [ ] Flower monitoring dashboard deployed
- [ ] Task priority queues configured (realtime > indicators > AI)

**TDD Workflow:**
- RED: Write task execution test (should complete in < 5s)
- GREEN: Deploy Celery workers on K8s
- REFACTOR: Optimize worker concurrency settings

---

### Week 3-4: Data Collection Pipeline

#### TASK-007: Implement KRX data collection worker (pykrx)
- **Layer**: Application
- **Priority**: P0
- **Estimated Hours**: 16h
- **Dependencies**: TASK-006

**Acceptance Criteria:**
- [ ] Daily EOD data collection from pykrx (OHLCV)
- [ ] KOSPI + KOSDAQ top 200 stocks covered
- [ ] Trading calendar integration (skip holidays)
- [ ] Data validation (no NULL prices, volume > 0)
- [ ] Duplicate prevention using distributed locks (Redlock)

**TDD Workflow:**
- RED: Write data collection test (should fetch Samsung Electronics data)
- GREEN: Implement KRXWorker with pykrx API calls
- REFACTOR: Add retry logic for API failures

**Files:**
- backend/src/workers/krx_worker.py
- backend/tests/test_krx_worker.py

---

#### TASK-008: Implement US market data collection worker (Polygon.io)
- **Layer**: Application
- **Priority**: P0
- **Estimated Hours**: 18h
- **Dependencies**: TASK-006

**Acceptance Criteria:**
- [ ] WebSocket connection to Polygon.io (NYSE/NASDAQ)
- [ ] Real-time price updates (< 500ms latency)
- [ ] S&P 500 stocks covered
- [ ] Auto-reconnection on disconnect (3 retries with exponential backoff)
- [ ] Data stored in TimescaleDB (1-min bars)

**TDD Workflow:**
- RED: Write WebSocket test (should receive AAPL tick in < 1s)
- GREEN: Implement USWorker with Polygon.io client
- REFACTOR: Extract WebSocket manager

**Files:**
- backend/src/workers/us_worker.py
- backend/tests/test_us_worker.py

---

#### TASK-009: Implement crypto data collection worker (Upbit WebSocket)
- **Layer**: Application
- **Priority**: P0
- **Estimated Hours**: 14h
- **Dependencies**: TASK-006

**Acceptance Criteria:**
- [ ] WebSocket connection to Upbit (KRW market)
- [ ] Real-time orderbook + trade updates (< 100ms latency)
- [ ] Top 50 cryptocurrencies covered (BTC, ETH, etc.)
- [ ] 24/7 continuous streaming
- [ ] Reconnection logic with heartbeat

**TDD Workflow:**
- RED: Write streaming test (should receive BTC tick in < 500ms)
- GREEN: Implement CryptoWorker with Upbit WebSocket client
- REFACTOR: Add connection health monitoring

**Files:**
- backend/src/workers/crypto_worker.py
- backend/tests/test_crypto_worker.py

---

#### TASK-010: Implement technical indicator calculation service
- **Layer**: Application
- **Priority**: P0
- **Estimated Hours**: 12h
- **Dependencies**: TASK-007, TASK-008, TASK-009

**Acceptance Criteria:**
- [ ] Moving Averages (3, 5, 20, 60, 120 days)
- [ ] RSI (14 days)
- [ ] MACD (12, 26, 9)
- [ ] Bollinger Bands (20 days, 2σ)
- [ ] ATR (14 days) for volatility

**TDD Workflow:**
- RED: Write indicator tests (MA crossover, RSI overbought/oversold)
- GREEN: Implement IndicatorService using TA-Lib
- REFACTOR: Cache indicator results in Redis (15min TTL)

**Files:**
- backend/src/services/indicator_service.py
- backend/tests/test_indicator_service.py

---

### Week 5-6: Strategy Engine & Trading

#### TASK-011: Implement 3MA/5MA signal generation strategy
- **Layer**: Domain/ML
- **Priority**: P0
- **Estimated Hours**: 20h
- **Dependencies**: TASK-010

**Acceptance Criteria:**
- [ ] 3MA/5MA golden cross detection (BUY signal)
- [ ] Death cross detection (SELL signal)
- [ ] Volatility weighting using ATR
- [ ] Confidence score calculation (0.0-1.0)
- [ ] Signal storage in TimescaleDB

**TDD Workflow:**
- RED: Write signal generation test (should generate BUY on golden cross)
- GREEN: Implement SignalService with 3MA/5MA logic
- REFACTOR: Extract strategy parameters to config

**Files:**
- backend/src/services/signal_service.py
- backend/src/ml/strategies/smart_balance.py
- backend/tests/test_signal_service.py

---

#### TASK-012: Implement portfolio management service
- **Layer**: Domain
- **Priority**: P0
- **Estimated Hours**: 16h
- **Dependencies**: TASK-004

**Acceptance Criteria:**
- [ ] Portfolio creation endpoint
- [ ] Position tracking (OPEN/CLOSED status)
- [ ] 20-position limit validation (trigger-based)
- [ ] Real-time portfolio value calculation
- [ ] Multi-currency support (KRW/USD conversion)

**TDD Workflow:**
- RED: Write portfolio tests (should reject 21st position)
- GREEN: Implement PortfolioManager service
- REFACTOR: Extract position validation logic

**Files:**
- backend/src/services/portfolio_manager.py
- backend/src/api/v1/portfolio.py
- backend/tests/test_portfolio_manager.py

---

#### TASK-013: Implement risk management service (TP/SL)
- **Layer**: Domain
- **Priority**: P0
- **Estimated Hours**: 18h
- **Dependencies**: TASK-012

**Acceptance Criteria:**
- [ ] Auto TP/SL calculation on position entry (TP: 13%, SL: 5%)
- [ ] Real-time price monitoring (1-second intervals)
- [ ] Auto order execution on TP/SL trigger (< 3s execution)
- [ ] Daily loss limit enforcement (3%)
- [ ] Monthly loss limit enforcement (8%)

**TDD Workflow:**
- RED: Write TP/SL test (should sell when price hits TP)
- GREEN: Implement RiskManager with real-time monitoring
- REFACTOR: Extract TP/SL logic to strategy pattern

**Files:**
- backend/src/services/risk_manager.py
- backend/tests/test_risk_manager.py

---

#### TASK-014: Implement Paper Trading order execution service
- **Layer**: Application
- **Priority**: P0
- **Estimated Hours**: 16h
- **Dependencies**: TASK-012, TASK-013

**Acceptance Criteria:**
- [ ] Market order execution (BUY/SELL)
- [ ] Slippage simulation (KRX: 0.10%, NYSE: 0.15%, CRYPTO: 0.30%)
- [ ] Fee calculation (KRX: 0.015%, NYSE: $0, CRYPTO: 0.05%)
- [ ] Order status tracking (PENDING → EXECUTED)
- [ ] Transaction history recording

**TDD Workflow:**
- RED: Write order execution test (should apply slippage and fees)
- GREEN: Implement TradingService with Paper Trading logic
- REFACTOR: Extract fee calculator

**Files:**
- backend/src/services/trading_service.py
- backend/src/api/v1/orders.py
- backend/tests/test_trading_service.py

---

#### TASK-015: Implement backtesting engine
- **Layer**: Application/ML
- **Priority**: P0
- **Estimated Hours**: 20h
- **Dependencies**: TASK-011, TASK-014

**Acceptance Criteria:**
- [ ] Historical data loading (1-5 years)
- [ ] Strategy simulation (3MA/5MA)
- [ ] Performance metrics (Total Return, Sharpe Ratio, MDD, Win Rate)
- [ ] Slippage and fee simulation
- [ ] Results stored in backtests table

**TDD Workflow:**
- RED: Write backtest test (should match expected Sharpe Ratio 1.45)
- GREEN: Implement BacktestService
- REFACTOR: Optimize data loading with TimescaleDB continuous aggregates

**Files:**
- backend/src/services/backtest_service.py
- backend/src/api/v1/backtests.py
- backend/tests/test_backtest_service.py

---

### Week 7-8: Frontend & Integration

#### TASK-016: Setup Next.js 15 frontend project with shadcn/ui
- **Layer**: Presentation
- **Priority**: P0
- **Estimated Hours**: 10h
- **Dependencies**: None

**Acceptance Criteria:**
- [ ] Next.js 15 project scaffolded (App Router)
- [ ] shadcn/ui installed with Tailwind CSS 4
- [ ] Dark mode theme configured (default)
- [ ] TanStack Query for server state management
- [ ] Zustand for client state management

**TDD Workflow:**
- RED: Write component tests (should render without errors)
- GREEN: Setup project structure
- REFACTOR: Configure ESLint + Prettier

**Files:**
- frontend/app/layout.tsx
- frontend/components/ui/ (shadcn components)
- frontend/lib/theme-provider.tsx
- frontend/tests/setup.ts

---

#### TASK-017: Implement Dashboard page (Portfolio Summary)
- **Layer**: Presentation
- **Priority**: P0
- **Estimated Hours**: 14h
- **Dependencies**: TASK-016

**Acceptance Criteria:**
- [ ] Total asset value display (large font, centered)
- [ ] Daily P&L with color coding (green/red)
- [ ] Asset allocation pie chart (shadcn Chart component)
- [ ] Holdings table (Data Table component)
- [ ] TOP 3 signals display (Card + Badge)

**TDD Workflow:**
- RED: Write dashboard test (should display portfolio value)
- GREEN: Implement DashboardPage with shadcn components
- REFACTOR: Extract PortfolioSummaryCard component

**Files:**
- frontend/app/(dashboard)/page.tsx
- frontend/components/features/PortfolioSummaryCard.tsx
- frontend/tests/dashboard.test.tsx

---

#### TASK-018: Implement Market Explorer page
- **Layer**: Presentation
- **Priority**: P0
- **Estimated Hours**: 16h
- **Dependencies**: TASK-016

**Acceptance Criteria:**
- [ ] Search bar with autocomplete (Command component)
- [ ] Market tabs (KRX/NYSE/CRYPTO) using Tabs component
- [ ] Stock list table with real-time price updates
- [ ] Sorting by price change, volume, AI signal
- [ ] Watchlist add/remove functionality

**TDD Workflow:**
- RED: Write search test (should filter by symbol/name)
- GREEN: Implement MarketPage with shadcn components
- REFACTOR: Extract SearchBar component

**Files:**
- frontend/app/(dashboard)/market/page.tsx
- frontend/components/features/SearchBar.tsx
- frontend/tests/market.test.tsx

---

#### TASK-019: Implement Chart page with TradingView Lightweight Charts
- **Layer**: Presentation
- **Priority**: P0
- **Estimated Hours**: 20h
- **Dependencies**: TASK-016

**Acceptance Criteria:**
- [ ] Candlestick chart with TradingView Lightweight Charts
- [ ] Timeframe selection (1min, 5min, 1h, 1d, 1w, 1m)
- [ ] Technical indicators (MA, MACD, RSI, Bollinger Bands)
- [ ] Real-time price updates (1-second intervals)
- [ ] Mobile touch gestures (pinch zoom)

**TDD Workflow:**
- RED: Write chart test (should render with OHLCV data)
- GREEN: Implement ChartPage with TradingView Charts
- REFACTOR: Extract IndicatorSelector component

**Files:**
- frontend/app/(dashboard)/chart/[symbol]/page.tsx
- frontend/components/charts/TradingViewChart.tsx
- frontend/tests/chart.test.tsx

---

#### TASK-020: Implement Order Execution UI
- **Layer**: Presentation
- **Priority**: P0
- **Estimated Hours**: 14h
- **Dependencies**: TASK-019

**Acceptance Criteria:**
- [ ] Order form (quantity, order type) using Sheet component
- [ ] Confirmation modal with estimated amount and fees
- [ ] Order execution with optimistic UI updates
- [ ] Error handling (insufficient balance, market closed)
- [ ] Order status toast notifications

**TDD Workflow:**
- RED: Write order test (should show confirmation modal)
- GREEN: Implement OrderPanel component
- REFACTOR: Extract order validation logic

**Files:**
- frontend/components/features/OrderPanel.tsx
- frontend/tests/order.test.tsx

---

#### TASK-021: Implement Transactions page
- **Layer**: Presentation
- **Priority**: P0
- **Estimated Hours**: 12h
- **Dependencies**: TASK-016

**Acceptance Criteria:**
- [ ] Transaction table (Data Table component)
- [ ] Period filter (DatePicker component)
- [ ] Asset filter (Select component)
- [ ] CSV export button
- [ ] Pagination (100 items per page)

**TDD Workflow:**
- RED: Write transactions test (should filter by date range)
- GREEN: Implement TransactionsPage
- REFACTOR: Extract FilterPanel component

**Files:**
- frontend/app/(dashboard)/transactions/page.tsx
- frontend/components/features/FilterPanel.tsx
- frontend/tests/transactions.test.tsx

---

#### TASK-022: Implement mobile responsive layout
- **Layer**: Presentation
- **Priority**: P0
- **Estimated Hours**: 14h
- **Dependencies**: TASK-017, TASK-018, TASK-019, TASK-020, TASK-021

**Acceptance Criteria:**
- [ ] Breakpoints configured (xs/sm/md/lg/xl)
- [ ] Mobile navigation bar (bottom fixed)
- [ ] Touch-friendly button sizes (44x44px minimum)
- [ ] Collapsible sections for information density
- [ ] Tested on iPhone 12 Mini and iPad Pro

**TDD Workflow:**
- RED: Write responsive tests (should render mobile layout on small screens)
- GREEN: Implement responsive utilities
- REFACTOR: Extract mobile-specific components

**Files:**
- frontend/components/layout/MobileNav.tsx
- frontend/lib/responsive-utils.ts
- frontend/tests/responsive.test.tsx

---

#### TASK-023: Setup FastAPI REST API endpoints (26 endpoints)
- **Layer**: Application
- **Priority**: P0
- **Estimated Hours**: 24h
- **Dependencies**: TASK-005, TASK-011, TASK-012, TASK-014

**Acceptance Criteria:**
- [ ] All 26 endpoints implemented with Pydantic schemas
- [ ] JWT authentication middleware
- [ ] API documentation auto-generated (Swagger/ReDoc)
- [ ] CORS configured with whitelist
- [ ] Rate limiting (100 req/min per user)

**TDD Workflow:**
- RED: Write API endpoint tests (should return expected JSON)
- GREEN: Implement all API routers
- REFACTOR: Extract common dependencies

**Files:**
- backend/src/api/v1/*.py (auth, market, signals, orders, portfolio, etc.)
- backend/tests/api/test_*.py

---

#### TASK-024: Setup monitoring stack (Prometheus + Grafana + Sentry)
- **Layer**: Infrastructure
- **Priority**: P1
- **Estimated Hours**: 12h
- **Dependencies**: TASK-001

**Acceptance Criteria:**
- [ ] Prometheus deployed with K8s service discovery
- [ ] Grafana dashboards (API Performance, DB Health, Worker Status)
- [ ] Sentry error tracking configured (Python + JS)
- [ ] Alerting rules (CPU > 80%, API P95 > 200ms)
- [ ] Slack webhook integration for alerts

**TDD Workflow:**
- RED: Write monitoring test (should expose /metrics endpoint)
- GREEN: Deploy Prometheus + Grafana on K8s
- REFACTOR: Optimize scraping intervals

**Files:**
- k8s/monitoring/prometheus.yaml
- k8s/monitoring/grafana.yaml
- backend/src/core/monitoring.py

---

#### TASK-025: Setup CI/CD pipeline (GitHub Actions)
- **Layer**: Infrastructure
- **Priority**: P1
- **Estimated Hours**: 10h
- **Dependencies**: TASK-001

**Acceptance Criteria:**
- [ ] GitHub Actions workflow configured (test → build → deploy)
- [ ] Unit tests run on every PR (pytest, Jest)
- [ ] Docker image build and push to registry
- [ ] Automated K8s deployment on main branch merge
- [ ] Rollback capability configured

**TDD Workflow:**
- RED: Write deployment test (should deploy successfully)
- GREEN: Implement .github/workflows/deploy.yml
- REFACTOR: Extract deployment scripts

**Files:**
- .github/workflows/deploy.yml
- scripts/deploy.sh

---

#### TASK-026: Run Phase 1 validation and QA
- **Layer**: QA
- **Priority**: P0
- **Estimated Hours**: 16h
- **Dependencies**: ALL PREVIOUS TASKS

**Acceptance Criteria:**
- [ ] All unit tests passing (>80% coverage)
- [ ] API response time P95 < 100ms (load test)
- [ ] 3 markets data collection verified (1 week continuous)
- [ ] Paper Trading order execution tested (10+ orders)
- [ ] Mobile responsive layout tested (3 devices)
- [ ] validator agent verification (90%+ confidence)

**Validation Steps:**
1. Run pytest (backend) - should pass all tests
2. Run Jest (frontend) - should pass all tests
3. K6 load test (10,000 concurrent users)
4. Manual QA (test all user flows)
5. validator agent review

---

## Phase 1 Completion Criteria (Week 8)

- [ ] 3개 시장 데이터 수집 완료 (1주일 연속)
- [ ] API 응답 시간 P95 < 100ms 달성
- [ ] TimescaleDB 쿼리 성능 10,000 TPS 검증
- [ ] validator 에이전트 검증 신뢰도 90%+
- [ ] 8개 화면 모바일 반응형 테스트 완료
- [ ] 스마트 벨런스 전략 백테스팅 Sharpe 1.45 검증
- [ ] Paper Trading 주문 실행 가능 (10+ 거래 완료)

---

## Estimated Hours Summary

| Domain | Tasks | Hours |
|--------|-------|-------|
| **Infrastructure/DevOps** | 6 | 72h |
| **Backend** | 13 | 212h |
| **Frontend** | 6 | 90h |
| **QA** | 1 | 16h |
| **Total** | 26 | 390h |

**Team Estimate (3 developers)**: 130h per developer over 8 weeks = 16h per week per developer

---

## TDD Best Practices

### Test Structure

```python
# backend/tests/test_signal_service.py
def test_3ma_5ma_golden_cross():
    """3MA가 5MA를 상향 돌파하면 BUY 신호 생성"""
    # RED: 테스트 먼저 작성 (실패 확인)
    # Arrange
    price_data = load_test_data('samsung_electronics_golden_cross.csv')

    # Act
    signal = signal_service.generate_signal(price_data)

    # Assert
    assert signal.signal_type == 'BUY'
    assert signal.confidence >= 0.70
    assert '3MA/5MA 골든크로스' in signal.metadata['reasons']
```

```typescript
// frontend/tests/dashboard.test.tsx
describe('DashboardPage', () => {
  it('should display portfolio value', async () => {
    // RED: 테스트 먼저 작성 (실패 확인)
    // Arrange
    const mockData = { total_value: 10000000, daily_pnl: 500000 };

    // Act
    render(<DashboardPage data={mockData} />);

    // Assert
    expect(screen.getByText('₩10,000,000')).toBeInTheDocument();
    expect(screen.getByText('+₩500,000')).toHaveClass('text-green-500');
  });
});
```

---

**문서 끝**

*작성일: 2026-02-01*
*버전: 1.0*
*기반 문서: 01-PRD.md, 02-architecture.md, 03-ERD.md*
