-- Ultimate Trading System - Initial Schema Migration
-- Version: 001
-- Date: 2026-02-01
-- Description: 핵심 테이블 생성 (ERD 기반)

-- TimescaleDB extension 확인
CREATE EXTENSION IF NOT EXISTS timescaledb CASCADE;

-- =====================================================
-- USER DOMAIN
-- =====================================================

-- Users table
CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    email VARCHAR(255) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    name VARCHAR(100) NOT NULL,
    is_active BOOLEAN DEFAULT TRUE,
    is_2fa_enabled BOOLEAN DEFAULT FALSE,
    totp_secret VARCHAR(32),
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    last_login TIMESTAMPTZ
);

CREATE INDEX idx_users_email ON users(email);

-- Risk profiles table
CREATE TABLE IF NOT EXISTS risk_profiles (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL UNIQUE REFERENCES users(id) ON DELETE CASCADE,
    risk_level INTEGER DEFAULT 3 CHECK (risk_level >= 1 AND risk_level <= 5),
    investment_goal VARCHAR(50) DEFAULT 'balanced',
    loss_tolerance INTEGER DEFAULT 10,
    recommended_strategy VARCHAR(50) DEFAULT 'smart_balance',
    answers JSONB DEFAULT '{}',
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- =====================================================
-- MARKET DOMAIN
-- =====================================================

-- Markets table
CREATE TABLE IF NOT EXISTS markets (
    id SERIAL PRIMARY KEY,
    code VARCHAR(10) NOT NULL UNIQUE,
    name VARCHAR(100) NOT NULL,
    timezone VARCHAR(50) DEFAULT 'UTC',
    trading_hours JSONB DEFAULT '{}',
    settlement_days INTEGER DEFAULT 2,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Assets table
CREATE TABLE IF NOT EXISTS assets (
    id SERIAL PRIMARY KEY,
    symbol VARCHAR(20) NOT NULL,
    name VARCHAR(200) NOT NULL,
    market_id INTEGER REFERENCES markets(id) ON DELETE CASCADE,
    asset_type VARCHAR(20) DEFAULT 'STOCK',
    currency VARCHAR(10) DEFAULT 'KRW',
    market_cap NUMERIC(20, 2),
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE(market_id, symbol)
);

CREATE INDEX idx_assets_symbol ON assets(symbol);
CREATE INDEX idx_assets_market ON assets(market_id);

-- Prices table (TimescaleDB Hypertable)
CREATE TABLE IF NOT EXISTS prices (
    asset_id INTEGER NOT NULL REFERENCES assets(id) ON DELETE CASCADE,
    timestamp TIMESTAMPTZ NOT NULL,
    open NUMERIC(20, 8) NOT NULL,
    high NUMERIC(20, 8) NOT NULL,
    low NUMERIC(20, 8) NOT NULL,
    close NUMERIC(20, 8) NOT NULL,
    volume BIGINT DEFAULT 0,
    timeframe VARCHAR(10) DEFAULT '1m',
    source VARCHAR(20) DEFAULT 'pykrx',
    PRIMARY KEY (asset_id, timestamp)
);

-- Convert to hypertable (월별 파티셔닝)
SELECT create_hypertable('prices', 'timestamp', 
    chunk_time_interval => INTERVAL '1 month',
    if_not_exists => TRUE
);

CREATE INDEX idx_prices_asset_time ON prices(asset_id, timeframe, timestamp DESC);

-- =====================================================
-- TRADING DOMAIN
-- =====================================================

-- Portfolios table
CREATE TABLE IF NOT EXISTS portfolios (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    name VARCHAR(100) DEFAULT 'Default Portfolio',
    initial_balance NUMERIC(20, 2) DEFAULT 10000000,
    current_balance NUMERIC(20, 2) DEFAULT 10000000,
    is_paper BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_portfolios_user ON portfolios(user_id);

-- Positions table
CREATE TABLE IF NOT EXISTS positions (
    id SERIAL PRIMARY KEY,
    portfolio_id INTEGER NOT NULL REFERENCES portfolios(id) ON DELETE CASCADE,
    asset_id INTEGER NOT NULL REFERENCES assets(id) ON DELETE CASCADE,
    quantity NUMERIC(20, 8) DEFAULT 0,
    avg_price NUMERIC(20, 8) DEFAULT 0,
    current_price NUMERIC(20, 8) DEFAULT 0,
    unrealized_pnl NUMERIC(20, 2) DEFAULT 0,
    take_profit NUMERIC(20, 8),
    stop_loss NUMERIC(20, 8),
    opened_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE(portfolio_id, asset_id)
);

-- Orders table
CREATE TABLE IF NOT EXISTS orders (
    id SERIAL PRIMARY KEY,
    portfolio_id INTEGER NOT NULL REFERENCES portfolios(id) ON DELETE CASCADE,
    asset_id INTEGER NOT NULL REFERENCES assets(id) ON DELETE CASCADE,
    order_type VARCHAR(20) DEFAULT 'market',
    side VARCHAR(10) NOT NULL,
    quantity NUMERIC(20, 8) NOT NULL,
    price NUMERIC(20, 8),
    filled_price NUMERIC(20, 8),
    status VARCHAR(20) DEFAULT 'pending',
    created_at TIMESTAMPTZ DEFAULT NOW(),
    filled_at TIMESTAMPTZ
);

CREATE INDEX idx_orders_portfolio ON orders(portfolio_id);
CREATE INDEX idx_orders_status ON orders(status);

-- Transactions table
CREATE TABLE IF NOT EXISTS transactions (
    id SERIAL PRIMARY KEY,
    order_id INTEGER NOT NULL REFERENCES orders(id) ON DELETE CASCADE,
    quantity NUMERIC(20, 8) NOT NULL,
    price NUMERIC(20, 8) NOT NULL,
    fee NUMERIC(20, 8) DEFAULT 0,
    slippage NUMERIC(20, 8) DEFAULT 0,
    executed_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_transactions_executed ON transactions(executed_at DESC);

-- =====================================================
-- SIGNAL DOMAIN
-- =====================================================

-- Strategies table
CREATE TABLE IF NOT EXISTS strategies (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL UNIQUE,
    description VARCHAR(500),
    parameters JSONB DEFAULT '{}',
    expected_return NUMERIC(5, 2) DEFAULT 15,
    risk_level INTEGER DEFAULT 3 CHECK (risk_level >= 1 AND risk_level <= 5),
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Signals table (TimescaleDB Hypertable)
CREATE TABLE IF NOT EXISTS signals (
    id SERIAL,
    asset_id INTEGER NOT NULL REFERENCES assets(id) ON DELETE CASCADE,
    strategy_id INTEGER NOT NULL REFERENCES strategies(id) ON DELETE CASCADE,
    signal_type VARCHAR(20) NOT NULL,
    confidence NUMERIC(5, 4) NOT NULL,
    reasons JSONB DEFAULT '[]',
    metadata JSONB DEFAULT '{}',
    generated_at TIMESTAMPTZ DEFAULT NOW(),
    expires_at TIMESTAMPTZ,
    PRIMARY KEY (id, generated_at)
);

-- Convert to hypertable
SELECT create_hypertable('signals', 'generated_at',
    chunk_time_interval => INTERVAL '1 month',
    if_not_exists => TRUE
);

CREATE INDEX idx_signals_asset ON signals(asset_id, generated_at DESC);

-- =====================================================
-- NOTIFICATION DOMAIN
-- =====================================================

-- Alerts table
CREATE TABLE IF NOT EXISTS alerts (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    alert_type VARCHAR(20) NOT NULL,
    title VARCHAR(200) NOT NULL,
    message VARCHAR(1000),
    data JSONB DEFAULT '{}',
    is_read BOOLEAN DEFAULT FALSE,
    is_sent BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    read_at TIMESTAMPTZ
);

CREATE INDEX idx_alerts_user ON alerts(user_id);
CREATE INDEX idx_alerts_created ON alerts(created_at DESC);

-- =====================================================
-- SEED DATA
-- =====================================================

-- Insert markets
INSERT INTO markets (code, name, timezone, trading_hours, settlement_days) VALUES
('KRX', '한국거래소', 'Asia/Seoul', '{"open": "09:00", "close": "15:30"}', 2),
('NYSE', '뉴욕증권거래소', 'America/New_York', '{"open": "09:30", "close": "16:00"}', 2),
('CRYPTO', '암호화폐', 'UTC', '{"open": "00:00", "close": "23:59"}', 0)
ON CONFLICT (code) DO NOTHING;

-- Insert strategies
INSERT INTO strategies (name, description, parameters, expected_return, risk_level) VALUES
('smart_balance', '스마트 벨런스 전략 (3MA/5MA 크로스오버)', 
 '{"ma_short": 3, "ma_long": 5, "rsi_period": 14, "tp": 0.13, "sl": 0.05}', 15, 3),
('hybrid_leverage', '하이브리드 레버리지 전략 (VIX 기반)',
 '{"vix_threshold": 20, "leverage_max": 2, "tp": 0.20, "sl": 0.08}', 30, 4),
('crypto_alpha', '크립토 알파헌터 전략 (온체인 + 감성 분석)',
 '{"sentiment_weight": 0.3, "onchain_weight": 0.3, "tp": 0.25, "sl": 0.10}', 50, 5)
ON CONFLICT (name) DO NOTHING;

-- Migration complete
SELECT 'Migration 001_initial_schema completed successfully' AS status;
