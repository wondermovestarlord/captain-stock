# ERD: Ultimate Trading System

> **Production-Ready Database Schema Design**
>
> 작성일: 2026-02-01
> 버전: 1.0
> 기반 문서: 01-PRD.md, 02-architecture.md

---

## 1. Overview

### 1.1 Database Technology

**Primary Database:**
- PostgreSQL 15 + TimescaleDB 2.0
- 시계열 데이터 최적화 (10-100배 빠른 조회)
- Master-Slave 복제 (읽기 부하 분산)

**Caching Layer:**
- Redis 7.0 (캐싱, 세션, 메시지 큐)

### 1.2 Design Principles

- **정규화**: 3NF 준수 (중복 최소화)
- **시계열 최적화**: TimescaleDB Hypertable (월별 파티셔닝)
- **UTC 시간대**: 모든 timestamp는 UTC 저장
- **외래 키**: CASCADE 삭제 정책
- **인덱스**: 복합 인덱스 전략 (조회 성능 최적화)

---

## 2. ERD Diagram

### 2.1 Core Entity Relationship

```mermaid
erDiagram
    users ||--o{ portfolios : "owns"
    users ||--o{ risk_profiles : "has"
    users ||--o{ alerts : "creates"
    users ||--o{ watchlists : "maintains"

    markets ||--o{ assets : "contains"
    assets ||--o{ prices : "has"
    assets ||--o{ signals : "generates"

    portfolios ||--o{ positions : "contains"
    positions ||--o{ orders : "generates"
    orders ||--o{ transactions : "results_in"

    strategies ||--o{ signals : "produces"
    strategies ||--o{ backtests : "evaluated_by"

    users {
        int id PK
        string email UK
        string password_hash
        string name
        boolean is_2fa_enabled
        string totp_secret
        timestamp created_at
        timestamp last_login
    }

    markets {
        int id PK
        string code UK "KRX/NYSE/CRYPTO"
        string name
        string timezone
        jsonb trading_hours
        int settlement_days
        timestamp created_at
    }

    assets {
        int id PK
        string symbol
        string name
        int market_id FK
        string asset_type "STOCK/ETF/CRYPTO"
        string currency "KRW/USD"
        numeric market_cap
        timestamp created_at
    }

    prices {
        int asset_id FK
        timestamptz timestamp PK
        numeric open
        numeric high
        numeric low
        numeric close
        bigint volume
        string source "pykrx/polygon/upbit"
    }

    portfolios {
        int id PK
        int user_id FK
        string name
        numeric initial_capital
        string currency
        timestamp created_at
    }

    positions {
        int id PK
        int portfolio_id FK
        int asset_id FK
        timestamptz entry_date
        numeric entry_price
        numeric quantity
        numeric tp_price
        numeric sl_price
        timestamptz exit_date
        numeric exit_price
        numeric pnl
        numeric pnl_pct
        string status "OPEN/CLOSED"
        string currency
        timestamptz created_at
    }

    signals {
        int id PK
        int asset_id FK
        int strategy_id FK
        timestamptz signal_time
        string signal_type "WATCHLIST/BUY/SELL"
        numeric confidence
        jsonb params
        jsonb metadata
        timestamptz created_at
    }

    orders {
        int id PK
        int position_id FK
        string order_type "MARKET/LIMIT"
        string side "BUY/SELL"
        numeric quantity
        numeric price
        string status "PENDING/EXECUTED/CANCELLED"
        timestamptz executed_at
        numeric executed_price
        numeric fee
        timestamptz created_at
    }

    transactions {
        int id PK
        int order_id FK
        int asset_id FK
        string transaction_type "BUY/SELL"
        numeric quantity
        numeric price
        numeric fee
        numeric total_amount
        timestamptz executed_at
        string currency
    }

    alerts {
        int id PK
        int user_id FK
        int asset_id FK
        string alert_type "PRICE/PNL/NEWS"
        jsonb conditions
        boolean is_active
        timestamptz last_triggered
        timestamptz created_at
    }

    strategies {
        int id PK
        string name UK "3MA_5MA/HYBRID"
        string description
        jsonb params
        timestamptz created_at
    }

    backtests {
        int id PK
        int strategy_id FK
        int market_id FK
        date start_date
        date end_date
        numeric initial_capital
        numeric final_capital
        numeric total_return
        numeric sharpe_ratio
        numeric max_drawdown
        numeric win_rate
        int total_trades
        timestamptz created_at
    }
```

---

## 3. Table Definitions

### 3.1 User Domain

#### users
사용자 계정 정보

```sql
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    name VARCHAR(100),
    is_2fa_enabled BOOLEAN DEFAULT FALSE,
    totp_secret VARCHAR(32),
    created_at TIMESTAMPTZ DEFAULT NOW(),
    last_login TIMESTAMPTZ,
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_users_email ON users(email);
```

#### risk_profiles
사용자 리스크 프로파일 (FR-13)

```sql
CREATE TABLE risk_profiles (
    id SERIAL PRIMARY KEY,
    user_id INT REFERENCES users(id) ON DELETE CASCADE,
    risk_level INT CHECK (risk_level BETWEEN 1 AND 5),
    max_position_size NUMERIC(10, 2),
    daily_loss_limit NUMERIC(5, 2),
    monthly_loss_limit NUMERIC(5, 2),
    recommended_strategy VARCHAR(50),
    assessment_date TIMESTAMPTZ DEFAULT NOW(),

    UNIQUE(user_id, assessment_date)
);

CREATE INDEX idx_risk_profiles_user ON risk_profiles(user_id);
```

#### sessions
사용자 세션 (JWT Refresh Token 관리)

```sql
CREATE TABLE sessions (
    id SERIAL PRIMARY KEY,
    user_id INT REFERENCES users(id) ON DELETE CASCADE,
    refresh_token VARCHAR(500) UNIQUE NOT NULL,
    ip_address INET,
    user_agent VARCHAR(255),
    expires_at TIMESTAMPTZ NOT NULL,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_sessions_user ON sessions(user_id);
CREATE INDEX idx_sessions_token ON sessions(refresh_token);
CREATE INDEX idx_sessions_expires ON sessions(expires_at);
```

---

### 3.2 Market Data Domain

#### markets
시장 정의 (한국/미국/가상화폐)

```sql
CREATE TABLE markets (
    id SERIAL PRIMARY KEY,
    code VARCHAR(10) UNIQUE NOT NULL, -- KRX, NYSE, NASDAQ, CRYPTO
    name VARCHAR(100),
    timezone VARCHAR(50),
    trading_hours JSONB,
    settlement_days INT,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- 초기 데이터
INSERT INTO markets (code, name, timezone, trading_hours, settlement_days) VALUES
('KRX', '한국거래소', 'Asia/Seoul', '{"regular": {"start": "09:00", "end": "15:30"}}', 2),
('NYSE', 'New York Stock Exchange', 'America/New_York', '{"regular": {"start": "09:30", "end": "16:00"}}', 1),
('NASDAQ', 'NASDAQ', 'America/New_York', '{"regular": {"start": "09:30", "end": "16:00"}}', 1),
('CRYPTO', '암호화폐', 'UTC', '{"regular": {"start": "00:00", "end": "23:59"}}', 0);
```

#### assets
자산 (종목) 통합 관리

```sql
CREATE TABLE assets (
    id SERIAL PRIMARY KEY,
    symbol VARCHAR(20) NOT NULL,
    name VARCHAR(100),
    market_id INT REFERENCES markets(id) ON DELETE CASCADE,
    asset_type VARCHAR(20) NOT NULL, -- STOCK, ETF, CRYPTO
    currency VARCHAR(3) NOT NULL, -- KRW, USD
    market_cap NUMERIC(20, 2),
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),

    UNIQUE(symbol, market_id)
);

CREATE INDEX idx_assets_symbol ON assets(symbol);
CREATE INDEX idx_assets_market ON assets(market_id);
CREATE INDEX idx_assets_market_cap ON assets(market_cap DESC);
```

#### prices (Hypertable)
시계열 가격 데이터

```sql
CREATE TABLE prices (
    asset_id INT REFERENCES assets(id) ON DELETE CASCADE,
    timestamp TIMESTAMPTZ NOT NULL,
    open NUMERIC(20, 4),
    high NUMERIC(20, 4),
    low NUMERIC(20, 4),
    close NUMERIC(20, 4),
    volume BIGINT,
    source VARCHAR(20) -- pykrx, polygon, upbit
);

-- TimescaleDB Hypertable 전환 (월별 파티셔닝)
SELECT create_hypertable('prices', 'timestamp', chunk_time_interval => INTERVAL '1 month');

-- 인덱스
CREATE INDEX idx_prices_asset_time ON prices(asset_id, timestamp DESC);

-- 데이터 보관 정책 (1분봉: 30일, 5분봉: 90일, 일봉: 5년)
-- 1분봉 데이터는 30일 후 자동 삭제
SELECT add_retention_policy('prices', INTERVAL '30 days');
```

#### exchange_rates (Hypertable)
환율 데이터 (USD/KRW)

```sql
CREATE TABLE exchange_rates (
    id SERIAL,
    from_currency VARCHAR(3) NOT NULL,
    to_currency VARCHAR(3) NOT NULL,
    rate NUMERIC(15, 6) NOT NULL,
    timestamp TIMESTAMPTZ NOT NULL,
    source VARCHAR(50),
    PRIMARY KEY (id, timestamp)
);

SELECT create_hypertable('exchange_rates', 'timestamp', chunk_time_interval => INTERVAL '1 day');

CREATE INDEX idx_exchange_rates_pair_time ON exchange_rates(from_currency, to_currency, timestamp DESC);
```

---

### 3.3 Trading Domain

#### portfolios
포트폴리오 (최대 20종목 제한 - FR-5)

```sql
CREATE TABLE portfolios (
    id SERIAL PRIMARY KEY,
    user_id INT REFERENCES users(id) ON DELETE CASCADE,
    name VARCHAR(100) NOT NULL,
    initial_capital NUMERIC(20, 2) NOT NULL,
    current_value NUMERIC(20, 2),
    currency VARCHAR(3) DEFAULT 'KRW',
    is_paper_trading BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),

    UNIQUE(user_id, name)
);

CREATE INDEX idx_portfolios_user ON portfolios(user_id);
```

#### positions (Hypertable)
포지션 (보유 종목)

```sql
CREATE TABLE positions (
    id SERIAL,
    portfolio_id INT REFERENCES portfolios(id) ON DELETE CASCADE,
    asset_id INT REFERENCES assets(id) ON DELETE CASCADE,
    entry_date TIMESTAMPTZ NOT NULL,
    entry_price NUMERIC(20, 4) NOT NULL,
    quantity NUMERIC(20, 8) NOT NULL, -- 가상화폐 소수점 지원
    tp_price NUMERIC(20, 4), -- Take Profit
    sl_price NUMERIC(20, 4), -- Stop Loss
    exit_date TIMESTAMPTZ,
    exit_price NUMERIC(20, 4),
    pnl NUMERIC(20, 4),
    pnl_pct NUMERIC(10, 4),
    status VARCHAR(20) DEFAULT 'OPEN', -- OPEN, CLOSED
    currency VARCHAR(3) NOT NULL,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    PRIMARY KEY (id, entry_date)
);

SELECT create_hypertable('positions', 'entry_date', chunk_time_interval => INTERVAL '1 month');

CREATE INDEX idx_positions_portfolio ON positions(portfolio_id, status);
CREATE INDEX idx_positions_asset ON positions(asset_id);
```

#### orders
주문 내역 (Paper Trading - FR-9)

```sql
CREATE TABLE orders (
    id SERIAL PRIMARY KEY,
    position_id INT,
    user_id INT REFERENCES users(id) ON DELETE CASCADE,
    asset_id INT REFERENCES assets(id) ON DELETE CASCADE,
    order_type VARCHAR(20) NOT NULL, -- MARKET, LIMIT, TP, SL
    side VARCHAR(10) NOT NULL, -- BUY, SELL
    quantity NUMERIC(20, 8) NOT NULL,
    price NUMERIC(20, 4),
    status VARCHAR(20) DEFAULT 'PENDING', -- PENDING, EXECUTED, CANCELLED
    executed_at TIMESTAMPTZ,
    executed_price NUMERIC(20, 4),
    fee NUMERIC(10, 4),
    currency VARCHAR(3) NOT NULL,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_orders_user ON orders(user_id, created_at DESC);
CREATE INDEX idx_orders_asset ON orders(asset_id);
CREATE INDEX idx_orders_status ON orders(status);
```

#### transactions (Hypertable)
거래 내역 (FR-10)

```sql
CREATE TABLE transactions (
    id SERIAL,
    order_id INT REFERENCES orders(id) ON DELETE CASCADE,
    user_id INT REFERENCES users(id) ON DELETE CASCADE,
    asset_id INT REFERENCES assets(id) ON DELETE CASCADE,
    transaction_type VARCHAR(10) NOT NULL, -- BUY, SELL
    quantity NUMERIC(20, 8) NOT NULL,
    price NUMERIC(20, 4) NOT NULL,
    fee NUMERIC(10, 4),
    total_amount NUMERIC(20, 4),
    executed_at TIMESTAMPTZ NOT NULL,
    currency VARCHAR(3) NOT NULL,
    PRIMARY KEY (id, executed_at)
);

SELECT create_hypertable('transactions', 'executed_at', chunk_time_interval => INTERVAL '1 month');

CREATE INDEX idx_transactions_user ON transactions(user_id, executed_at DESC);
CREATE INDEX idx_transactions_asset ON transactions(asset_id);
```

---

### 3.4 AI/ML Domain

#### strategies
전략 정의 (3MA/5MA, Hybrid, Crypto Alpha)

```sql
CREATE TABLE strategies (
    id SERIAL PRIMARY KEY,
    name VARCHAR(50) UNIQUE NOT NULL,
    description TEXT,
    params JSONB, -- {"fast_ma": 5, "slow_ma": 20, "tp_pct": 0.13}
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- 초기 전략 데이터
INSERT INTO strategies (name, description, params) VALUES
('3MA_5MA', '스마트 벨런스 전략', '{"fast_ma": 5, "slow_ma": 20, "lookback_days": 120, "tp_pct": 0.13, "sl_pct": 0.05}'),
('HYBRID_LEVERAGE', '하이브리드 레버리지 전략', '{"vix_threshold": 20, "dynamic_leverage": true, "tp_pct": 0.15, "sl_pct": 0.06}'),
('CRYPTO_ALPHA', '크립토 알파헌터 전략', '{"fast_ma": 3, "slow_ma": 10, "tp_pct": 0.20, "sl_pct": 0.08}');
```

#### signals (Hypertable)
AI 신호 생성 결과 (FR-3)

```sql
CREATE TABLE signals (
    id SERIAL,
    asset_id INT REFERENCES assets(id) ON DELETE CASCADE,
    strategy_id INT REFERENCES strategies(id) ON DELETE CASCADE,
    signal_time TIMESTAMPTZ NOT NULL,
    signal_type VARCHAR(20) NOT NULL, -- WATCHLIST, BUY, SELL, HOLD
    confidence NUMERIC(5, 4), -- 0.0000 ~ 1.0000
    params JSONB,
    metadata JSONB, -- {"sources": ["TA", "LSTM", "GPT4"], "reasons": [...]}
    created_at TIMESTAMPTZ DEFAULT NOW(),
    PRIMARY KEY (id, signal_time)
);

SELECT create_hypertable('signals', 'signal_time', chunk_time_interval => INTERVAL '1 month');

CREATE INDEX idx_signals_asset ON signals(asset_id, signal_time DESC);
CREATE INDEX idx_signals_strategy ON signals(strategy_id);
CREATE INDEX idx_signals_confidence ON signals(confidence DESC);

-- 데이터 보관 정책 (1년)
SELECT add_retention_policy('signals', INTERVAL '1 year');
```

#### backtests
백테스팅 결과 (FR-16)

```sql
CREATE TABLE backtests (
    id SERIAL PRIMARY KEY,
    user_id INT REFERENCES users(id) ON DELETE CASCADE,
    strategy_id INT REFERENCES strategies(id) ON DELETE CASCADE,
    market_id INT REFERENCES markets(id) ON DELETE CASCADE,
    start_date DATE NOT NULL,
    end_date DATE NOT NULL,
    initial_capital NUMERIC(20, 2) NOT NULL,
    final_capital NUMERIC(20, 2),
    total_return NUMERIC(10, 4), -- 총 수익률
    sharpe_ratio NUMERIC(10, 4),
    max_drawdown NUMERIC(10, 4),
    win_rate NUMERIC(5, 4),
    total_trades INT,
    results JSONB, -- 상세 결과 (월별 수익률, 거래 내역)
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_backtests_user ON backtests(user_id, created_at DESC);
CREATE INDEX idx_backtests_strategy ON backtests(strategy_id);
```

---

### 3.5 Notification Domain

#### alerts
알림 설정 (FR-11)

```sql
CREATE TABLE alerts (
    id SERIAL PRIMARY KEY,
    user_id INT REFERENCES users(id) ON DELETE CASCADE,
    asset_id INT REFERENCES assets(id) ON DELETE CASCADE,
    alert_type VARCHAR(20) NOT NULL, -- PRICE, PNL, NEWS
    conditions JSONB NOT NULL, -- {"target_price": 160000, "operator": ">="}
    is_active BOOLEAN DEFAULT TRUE,
    last_triggered TIMESTAMPTZ,
    notification_channels JSONB DEFAULT '["web_push"]', -- ["web_push", "email", "kakao"]
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_alerts_user ON alerts(user_id);
CREATE INDEX idx_alerts_asset ON alerts(asset_id);
CREATE INDEX idx_alerts_active ON alerts(is_active);
```

#### notifications
알림 전송 이력

```sql
CREATE TABLE notifications (
    id SERIAL PRIMARY KEY,
    user_id INT REFERENCES users(id) ON DELETE CASCADE,
    alert_id INT REFERENCES alerts(id) ON DELETE CASCADE,
    notification_type VARCHAR(20) NOT NULL,
    title VARCHAR(255),
    message TEXT,
    channel VARCHAR(20), -- web_push, email, kakao
    status VARCHAR(20) DEFAULT 'SENT', -- SENT, FAILED, READ
    sent_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_notifications_user ON notifications(user_id, sent_at DESC);
CREATE INDEX idx_notifications_alert ON notifications(alert_id);
```

---

### 3.6 Community Domain

#### watchlists
관심 종목 (FR-7)

```sql
CREATE TABLE watchlists (
    id SERIAL PRIMARY KEY,
    user_id INT REFERENCES users(id) ON DELETE CASCADE,
    asset_id INT REFERENCES assets(id) ON DELETE CASCADE,
    note TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW(),

    UNIQUE(user_id, asset_id)
);

CREATE INDEX idx_watchlists_user ON watchlists(user_id);
```

#### community_posts
커뮤니티 전략 공유 (FR-17)

```sql
CREATE TABLE community_posts (
    id SERIAL PRIMARY KEY,
    user_id INT REFERENCES users(id) ON DELETE CASCADE,
    strategy_id INT REFERENCES strategies(id) ON DELETE CASCADE,
    title VARCHAR(255) NOT NULL,
    content TEXT,
    portfolio_config JSONB, -- 공유 전략 설정
    likes_count INT DEFAULT 0,
    comments_count INT DEFAULT 0,
    is_public BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_community_posts_user ON community_posts(user_id);
CREATE INDEX idx_community_posts_likes ON community_posts(likes_count DESC);
```

#### leaderboard
수익률 랭킹 (FR-18)

```sql
CREATE TABLE leaderboard (
    id SERIAL PRIMARY KEY,
    user_id INT REFERENCES users(id) ON DELETE CASCADE,
    portfolio_id INT REFERENCES portfolios(id) ON DELETE CASCADE,
    period VARCHAR(20) NOT NULL, -- WEEKLY, MONTHLY, ALL_TIME
    return_pct NUMERIC(10, 4),
    rank INT,
    period_start DATE,
    period_end DATE,
    updated_at TIMESTAMPTZ DEFAULT NOW(),

    UNIQUE(user_id, portfolio_id, period, period_start)
);

CREATE INDEX idx_leaderboard_period ON leaderboard(period, rank);
CREATE INDEX idx_leaderboard_user ON leaderboard(user_id);
```

---

## 4. Index Strategy

### 4.1 시계열 데이터 인덱스

**prices 테이블:**
```sql
-- 복합 인덱스 (자주 사용되는 쿼리 패턴)
CREATE INDEX idx_prices_asset_time ON prices(asset_id, timestamp DESC);

-- 특정 날짜 범위 조회 최적화
CREATE INDEX idx_prices_timestamp_btree ON prices(timestamp) USING BRIN;
```

**signals 테이블:**
```sql
-- 신뢰도 높은 신호 조회
CREATE INDEX idx_signals_confidence ON signals(confidence DESC) WHERE confidence >= 0.70;

-- 자산별 최신 신호 조회
CREATE INDEX idx_signals_asset_latest ON signals(asset_id, signal_time DESC);
```

### 4.2 복합 인덱스

**positions 테이블:**
```sql
-- 포트폴리오별 오픈 포지션 조회
CREATE INDEX idx_positions_portfolio_status ON positions(portfolio_id, status) WHERE status = 'OPEN';

-- 자산별 과거 포지션 조회
CREATE INDEX idx_positions_asset_date ON positions(asset_id, entry_date DESC);
```

**transactions 테이블:**
```sql
-- 사용자별 최근 거래 조회
CREATE INDEX idx_transactions_user_time ON transactions(user_id, executed_at DESC);

-- 자산별 거래량 집계
CREATE INDEX idx_transactions_asset_type ON transactions(asset_id, transaction_type);
```

---

## 5. Partitioning Strategy

### 5.1 TimescaleDB 하이퍼테이블

**월별 자동 파티셔닝:**
```sql
-- prices: 1개월 청크
SELECT create_hypertable('prices', 'timestamp', chunk_time_interval => INTERVAL '1 month');

-- signals: 1개월 청크
SELECT create_hypertable('signals', 'signal_time', chunk_time_interval => INTERVAL '1 month');

-- positions: 1개월 청크
SELECT create_hypertable('positions', 'entry_date', chunk_time_interval => INTERVAL '1 month');

-- transactions: 1개월 청크
SELECT create_hypertable('transactions', 'executed_at', chunk_time_interval => INTERVAL '1 month');

-- exchange_rates: 1일 청크 (작은 데이터)
SELECT create_hypertable('exchange_rates', 'timestamp', chunk_time_interval => INTERVAL '1 day');
```

### 5.2 데이터 보관 정책 (TTL)

**자동 삭제 정책:**
```sql
-- 1분봉 데이터: 30일 후 삭제
SELECT add_retention_policy('prices', INTERVAL '30 days', if_not_exists => TRUE);

-- 신호 데이터: 1년 후 삭제
SELECT add_retention_policy('signals', INTERVAL '1 year', if_not_exists => TRUE);

-- 환율 데이터: 5년 후 삭제
SELECT add_retention_policy('exchange_rates', INTERVAL '5 years', if_not_exists => TRUE);
```

---

## 6. Materialized Views (성능 최적화)

### 6.1 포트폴리오 성과 뷰

```sql
-- 실시간 포트폴리오 가치 계산 (KRW 환산)
CREATE MATERIALIZED VIEW portfolio_summary AS
SELECT
    p.id AS portfolio_id,
    p.user_id,
    p.initial_capital,
    SUM(
        CASE
            WHEN a.currency = 'KRW' THEN pos.quantity * latest_price.close
            WHEN a.currency = 'USD' THEN pos.quantity * latest_price.close * get_latest_fx_rate('USD', 'KRW')
        END
    ) AS current_value,
    SUM(
        CASE
            WHEN a.currency = 'KRW' THEN pos.quantity * latest_price.close
            WHEN a.currency = 'USD' THEN pos.quantity * latest_price.close * get_latest_fx_rate('USD', 'KRW')
        END
    ) - p.initial_capital AS total_pnl,
    ((SUM(
        CASE
            WHEN a.currency = 'KRW' THEN pos.quantity * latest_price.close
            WHEN a.currency = 'USD' THEN pos.quantity * latest_price.close * get_latest_fx_rate('USD', 'KRW')
        END
    ) - p.initial_capital) / p.initial_capital) * 100 AS total_return_pct
FROM portfolios p
JOIN positions pos ON p.id = pos.portfolio_id AND pos.status = 'OPEN'
JOIN assets a ON pos.asset_id = a.id
JOIN LATERAL (
    SELECT close
    FROM prices
    WHERE asset_id = a.id
    ORDER BY timestamp DESC
    LIMIT 1
) latest_price ON TRUE
GROUP BY p.id, p.user_id, p.initial_capital;

-- 자동 갱신 (10초마다)
CREATE OR REPLACE FUNCTION refresh_portfolio_summary()
RETURNS TRIGGER AS $$
BEGIN
    REFRESH MATERIALIZED VIEW CONCURRENTLY portfolio_summary;
    RETURN NULL;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trigger_refresh_portfolio
AFTER INSERT OR UPDATE ON positions
FOR EACH STATEMENT
EXECUTE FUNCTION refresh_portfolio_summary();
```

### 6.2 일일 성과 집계

```sql
-- Continuous Aggregate (TimescaleDB)
CREATE MATERIALIZED VIEW daily_portfolio_performance
WITH (timescaledb.continuous) AS
SELECT
    time_bucket('1 day', entry_date) AS day,
    portfolio_id,

    -- 시장별 성과
    SUM(CASE WHEN m.code = 'KRX' THEN pnl ELSE 0 END) AS krx_pnl,
    SUM(CASE WHEN m.code = 'NYSE' THEN pnl * get_latest_fx_rate('USD', 'KRW') ELSE 0 END) AS nyse_pnl_krw,
    SUM(CASE WHEN m.code = 'CRYPTO' THEN pnl ELSE 0 END) AS crypto_pnl,

    -- 총 PnL (KRW 환산)
    SUM(
        CASE
            WHEN m.code IN ('KRX', 'CRYPTO') THEN pnl
            WHEN m.code = 'NYSE' THEN pnl * get_latest_fx_rate('USD', 'KRW')
        END
    ) AS total_pnl_krw,

    -- 승률
    AVG(CASE WHEN pnl > 0 THEN 1.0 ELSE 0.0 END) AS win_rate,

    -- 거래 수
    COUNT(*) AS total_trades
FROM positions
JOIN assets a ON positions.asset_id = a.id
JOIN markets m ON a.market_id = m.id
WHERE status = 'CLOSED'
GROUP BY day, portfolio_id;

-- 자동 갱신 정책 (1시간마다)
SELECT add_continuous_aggregate_policy('daily_portfolio_performance',
    start_offset => INTERVAL '1 month',
    end_offset => INTERVAL '1 hour',
    schedule_interval => INTERVAL '1 hour');
```

---

## 7. Helper Functions

### 7.1 환율 조회

```sql
CREATE OR REPLACE FUNCTION get_latest_fx_rate(
    p_from VARCHAR(3),
    p_to VARCHAR(3)
) RETURNS NUMERIC AS $$
DECLARE
    v_rate NUMERIC;
BEGIN
    SELECT rate INTO v_rate
    FROM exchange_rates
    WHERE from_currency = p_from
      AND to_currency = p_to
    ORDER BY timestamp DESC
    LIMIT 1;

    RETURN COALESCE(v_rate, 1.0);
END;
$$ LANGUAGE plpgsql STABLE;
```

### 7.2 거래일 확인

```sql
CREATE OR REPLACE FUNCTION is_trading_day(
    p_market_code VARCHAR(10),
    p_date DATE
) RETURNS BOOLEAN AS $$
DECLARE
    v_is_weekend BOOLEAN;
    v_is_holiday BOOLEAN;
BEGIN
    -- 주말 체크
    v_is_weekend := EXTRACT(DOW FROM p_date) IN (0, 6); -- 일요일=0, 토요일=6

    -- 공휴일 체크 (trading_calendar 테이블 필요)
    -- SELECT EXISTS (
    --     SELECT 1 FROM trading_holidays
    --     WHERE market_code = p_market_code
    --       AND holiday_date = p_date
    -- ) INTO v_is_holiday;

    -- 가상화폐는 24/7
    IF p_market_code = 'CRYPTO' THEN
        RETURN TRUE;
    END IF;

    RETURN NOT v_is_weekend; -- AND NOT v_is_holiday;
END;
$$ LANGUAGE plpgsql STABLE;
```

### 7.3 포지션 크기 검증

```sql
CREATE OR REPLACE FUNCTION validate_position_count()
RETURNS TRIGGER AS $$
DECLARE
    v_count INT;
BEGIN
    -- 최대 20종목 제한 (FR-5)
    SELECT COUNT(*)
    INTO v_count
    FROM positions
    WHERE portfolio_id = NEW.portfolio_id
      AND status = 'OPEN';

    IF v_count >= 20 THEN
        RAISE EXCEPTION '포트폴리오당 최대 20종목까지만 보유 가능합니다.';
    END IF;

    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trigger_validate_position_count
BEFORE INSERT ON positions
FOR EACH ROW
EXECUTE FUNCTION validate_position_count();
```

---

## 8. Sample Queries

### 8.1 실시간 가격 조회 (최신 1건)

```sql
SELECT
    a.symbol,
    a.name,
    p.close AS current_price,
    p.timestamp,
    ((p.close - prev.close) / prev.close) * 100 AS change_pct
FROM assets a
JOIN prices p ON a.id = p.asset_id
JOIN LATERAL (
    SELECT close
    FROM prices
    WHERE asset_id = a.id
      AND timestamp < p.timestamp
    ORDER BY timestamp DESC
    LIMIT 1
) prev ON TRUE
WHERE p.timestamp = (
    SELECT MAX(timestamp)
    FROM prices
    WHERE asset_id = a.id
);
```

### 8.2 오늘의 TOP 신호 조회

```sql
SELECT
    a.symbol,
    a.name,
    s.signal_type,
    s.confidence,
    s.metadata->>'reasons' AS reasons,
    s.signal_time
FROM signals s
JOIN assets a ON s.asset_id = a.id
WHERE s.signal_time >= DATE_TRUNC('day', NOW())
  AND s.confidence >= 0.70
ORDER BY s.confidence DESC
LIMIT 10;
```

### 8.3 포트폴리오 보유 종목 조회 (실시간 손익)

```sql
SELECT
    a.symbol,
    a.name,
    pos.quantity,
    pos.entry_price,
    latest_price.close AS current_price,
    pos.tp_price,
    pos.sl_price,
    ((latest_price.close - pos.entry_price) / pos.entry_price) * 100 AS unrealized_pnl_pct,
    (latest_price.close - pos.entry_price) * pos.quantity AS unrealized_pnl
FROM positions pos
JOIN assets a ON pos.asset_id = a.id
JOIN LATERAL (
    SELECT close
    FROM prices
    WHERE asset_id = a.id
    ORDER BY timestamp DESC
    LIMIT 1
) latest_price ON TRUE
WHERE pos.portfolio_id = 1
  AND pos.status = 'OPEN'
ORDER BY unrealized_pnl_pct DESC;
```

### 8.4 거래 내역 조회 (필터링 + 페이지네이션)

```sql
SELECT
    t.executed_at,
    a.symbol,
    t.transaction_type,
    t.quantity,
    t.price,
    t.fee,
    t.total_amount,
    t.currency
FROM transactions t
JOIN assets a ON t.asset_id = a.id
WHERE t.user_id = 1
  AND t.executed_at BETWEEN '2026-01-01' AND '2026-01-31'
  AND (a.symbol = 'AAPL' OR 'AAPL' IS NULL) -- 종목 필터 (선택)
ORDER BY t.executed_at DESC
LIMIT 100 OFFSET 0;
```

---

## 9. Data Migration

### 9.1 초기 데이터 (Seed Data)

```sql
-- 시장 데이터
INSERT INTO markets (code, name, timezone, trading_hours, settlement_days) VALUES
('KRX', '한국거래소', 'Asia/Seoul', '{"regular": {"start": "09:00", "end": "15:30"}}', 2),
('NYSE', 'New York Stock Exchange', 'America/New_York', '{"regular": {"start": "09:30", "end": "16:00"}}', 1),
('CRYPTO', '암호화폐', 'UTC', '{"regular": {"start": "00:00", "end": "23:59"}}', 0);

-- 전략 데이터
INSERT INTO strategies (name, description, params) VALUES
('3MA_5MA', '스마트 벨런스 전략', '{"fast_ma": 5, "slow_ma": 20, "lookback_days": 120, "tp_pct": 0.13, "sl_pct": 0.05}'),
('HYBRID_LEVERAGE', '하이브리드 레버리지 전략', '{"vix_threshold": 20, "dynamic_leverage": true, "tp_pct": 0.15, "sl_pct": 0.06}'),
('CRYPTO_ALPHA', '크립토 알파헌터 전략', '{"fast_ma": 3, "slow_ma": 10, "tp_pct": 0.20, "sl_pct": 0.08}');

-- 샘플 자산 (한국 증시)
INSERT INTO assets (symbol, name, market_id, asset_type, currency, market_cap) VALUES
('005930', '삼성전자', (SELECT id FROM markets WHERE code = 'KRX'), 'STOCK', 'KRW', 500000000000000),
('000660', 'SK하이닉스', (SELECT id FROM markets WHERE code = 'KRX'), 'STOCK', 'KRW', 100000000000000);

-- 샘플 자산 (미국 증시)
INSERT INTO assets (symbol, name, market_id, asset_type, currency, market_cap) VALUES
('AAPL', 'Apple Inc.', (SELECT id FROM markets WHERE code = 'NYSE'), 'STOCK', 'USD', 3000000000000),
('TSLA', 'Tesla Inc.', (SELECT id FROM markets WHERE code = 'NYSE'), 'STOCK', 'USD', 800000000000);

-- 샘플 자산 (가상화폐)
INSERT INTO assets (symbol, name, market_id, asset_type, currency, market_cap) VALUES
('KRW-BTC', 'Bitcoin', (SELECT id FROM markets WHERE code = 'CRYPTO'), 'CRYPTO', 'KRW', 100000000000000),
('KRW-ETH', 'Ethereum', (SELECT id FROM markets WHERE code = 'CRYPTO'), 'CRYPTO', 'KRW', 50000000000000);
```

---

## 10. Backup & Restore

### 10.1 백업 전략

**전체 백업 (일 1회):**
```bash
#!/bin/bash
# scripts/backup.sh

BACKUP_DIR="/backups"
DATE=$(date +%Y%m%d)

# PostgreSQL 전체 백업
pg_dump -Fc -f "$BACKUP_DIR/ultimate_trading_$DATE.dump" ultimate_trading

# TimescaleDB 전용 백업 (하이퍼테이블 포함)
pg_dump -Fc -f "$BACKUP_DIR/timescale_$DATE.dump" \
    --table=prices \
    --table=signals \
    --table=positions \
    --table=transactions \
    ultimate_trading

# 7일 이상 된 백업 삭제
find "$BACKUP_DIR" -name "*.dump" -mtime +7 -delete
```

**증분 백업 (15분마다):**
```bash
# WAL 아카이빙 설정 (postgresql.conf)
wal_level = replica
archive_mode = on
archive_command = 'cp %p /mnt/wal_archive/%f'
```

### 10.2 복원

```bash
# 전체 복원
pg_restore -d ultimate_trading /backups/ultimate_trading_20260201.dump

# 특정 테이블만 복원
pg_restore -d ultimate_trading -t prices /backups/timescale_20260201.dump
```

---

## 11. 검증 기준

### 11.1 데이터 정합성

- [ ] 외래 키 제약 조건 100% 준수
- [ ] 포트폴리오당 최대 20종목 제한 (트리거 검증)
- [ ] 환율 데이터 1시간마다 업데이트 (최신 데이터 < 1시간)
- [ ] UTC 시간대 통일 (timestamp 타입 검증)
- [ ] 시계열 데이터 결측치 0건 (30일 이내 데이터)

### 11.2 성능 검증

- [ ] prices 테이블 쿼리 < 50ms (최근 1년 데이터 조회)
- [ ] portfolio_summary 뷰 갱신 < 5초
- [ ] signals 테이블 인덱스 히트율 > 95%
- [ ] Continuous Aggregate 자동 갱신 정상 동작 (1시간마다)

---

**문서 끝**

*작성일: 2026-02-01*
*버전: 1.0*
*기반 문서: 01-PRD.md, 02-architecture.md*
