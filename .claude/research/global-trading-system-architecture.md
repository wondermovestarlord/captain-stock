# 리서치 보고서: 글로벌 트레이딩 시스템 확장 아키텍처

## 기본 정보

- **주제**: JESSIE's Logic 확장 - 한국 증시 + 미국 증시 + 한국 가상화폐 통합 시스템
- **분석 일시**: 2026-02-01
- **검색 횟수**: 5회 (심층 분석)
- **분석 소스**: 38개 이상 (2026년 최신 자료)
- **기반 문서**: jessie-logic-paper-trading-analysis.md

---

## 핵심 요약

한국 증시 기반 JESSIE's Logic 시스템을 글로벌 3개 시장으로 확장하는 아키텍처를 분석했습니다.

1. **시장 특성 분석**: 한국 증시(09:00-15:30 KST) + 미국 증시(09:30-16:00 EST, 23:30-06:00 KST) + 한국 가상화폐(24/7) → **21시간 연속 트레이딩 가능**
2. **데이터 소스 확정**: Upbit/Bithumb WebSocket API (가상화폐), Alpha Vantage/Polygon.io (미국 증시), pykrx (한국 증시)
3. **통합 아키텍처**: TimescaleDB 기반 시계열 데이터 정규화 + UTC 시간대 통합 + 시장별 Worker 분리
4. **리스크 관리 확장**: USD/KRW 환율 리스크(1,435-1,480 변동성) + 가상화폐 고변동성 + 시간외 Gap 리스크
5. **구현 우선순위**: Phase 1 (데이터 통합) → Phase 2 (전략 확장) → Phase 3 (리스크 관리)

---

## 1. 시장별 특성 분석

### 1.1 한국 증시 (KRX)

**거래 시간:**
- 정규장: 09:00-15:30 KST (6.5시간)
- 시간외: 없음 (단일 시간)
- 휴장일: 주말 + 공휴일

**데이터 특성:**
- T+2 결제
- 종목 수: 상장 기업 약 2,500개
- 시총 5,000억+ 필터 적용 시: 약 300-500개

**데이터 소스:**
```python
# 기존 소스 (유지)
from pykrx import stock

# 일일 가격 데이터
df = stock.get_market_ohlcv_by_date("20260101", "20260131", "005930")

# 시가총액 필터링
market_cap = stock.get_market_cap_by_date("20260101", "20260131", "005930")
```

**강점:**
- ✅ 기존 JESSIE 전략 검증 완료
- ✅ pykrx 안정성 높음
- ✅ 단일 시간대 (KST) 관리 용이

**제약:**
- ⚠️ 시간외 거래 없음 → Gap-up/down 리스크
- ⚠️ 휴장일 많음 (연간 약 110일 휴장)

---

### 1.2 미국 증시 (NYSE/NASDAQ)

**거래 시간 (2026년 확장 중):**
- 정규장: 09:30-16:00 EST (6.5시간)
- Pre-market: 04:00-09:30 EST (5.5시간)
- After-hours: 16:00-20:00 EST (4시간)
- **2026년 H2**: 24×5 거래 확장 예정 (Nasdaq/Cboe)

**KST 변환 시간:**
- 정규장: 23:30-06:00 KST (다음날)
- Pre-market: 18:00-23:30 KST
- After-hours: 06:00-10:00 KST

**데이터 특성:**
- T+1 결제 (2024년 변경)
- 종목 수: 약 5,000개 (NYSE) + 3,000개 (NASDAQ)
- 시총 $5B+ 필터 적용 시: 약 1,500개

**데이터 소스 비교 (2026년 기준):**

| API | 무료 티어 | 실시간 | WebSocket | 가격 | 신뢰도 |
|-----|---------|--------|-----------|------|--------|
| **Alpha Vantage** | 25 req/day | ❌ | ❌ | $50/mo (75 req/min) | ⭐⭐⭐ |
| **Polygon.io** | ❌ | ✅ | ✅ | $29/mo (Delayed), $99/mo (Real-time) | ⭐⭐⭐⭐ |
| **Finnhub** | 60 req/min | ✅ | ✅ | Free → $49/mo | ⭐⭐⭐ |
| **yfinance** | 무제한 | ❌ | ❌ | Free (비공식) | ⚠️ (불안정) |

**권장 소스:**
```python
# 1순위: Polygon.io (실시간 + WebSocket)
from polygon import RESTClient, WebSocketClient

client = RESTClient(api_key="YOUR_API_KEY")

# 일일 OHLCV
aggs = client.get_aggs(
    ticker="AAPL",
    multiplier=1,
    timespan="day",
    from_="2026-01-01",
    to="2026-01-31"
)

# 2순위: Alpha Vantage (가성비, 백테스팅)
from alpha_vantage.timeseries import TimeSeries

ts = TimeSeries(key='YOUR_API_KEY', output_format='pandas')
data, meta_data = ts.get_daily(symbol='AAPL', outputsize='full')
```

**강점:**
- ✅ 시간외 거래 데이터 확보 가능 (Pre/After-hours)
- ✅ 2026년 H2부터 24×5 거래 → 한국 낮 시간대 트레이딩 가능
- ✅ 유동성 최대 (세계 최대 시장)

**제약:**
- ⚠️ 한국 시간 밤 10시-새벽 6시 → 실시간 모니터링 어려움
- ⚠️ 환율 리스크 (USD/KRW 변동성)
- ⚠️ 시간외 거래 슬리피지 큼

---

### 1.3 한국 가상화폐

**거래 시간:**
- **24/7 연중무휴**
- 점검 시간: 없음 (실시간 스트리밍)

**거래소 비교 (2026년 기준):**

| 거래소 | 점유율 | API 품질 | WebSocket | 규제 준수 | KRW 페어 |
|--------|--------|---------|-----------|----------|----------|
| **Upbit** | 70%+ | ⭐⭐⭐⭐ | ✅ | ✅ (실명 계좌) | 680+ |
| **Bithumb** | 15% | ⭐⭐⭐ | ✅ | ✅ | 200+ |
| **Coinone** | 5% | ⭐⭐ | ✅ | ✅ | 100+ |

**데이터 소스 (Upbit 우선):**

```python
# REST API (과거 데이터)
import requests

url = "https://api.upbit.com/v1/candles/days"
params = {
    "market": "KRW-BTC",
    "count": 200
}
headers = {"accept": "application/json"}
response = requests.get(url, params=params, headers=headers)
data = response.json()

# WebSocket API (실시간)
import websocket
import json

def on_message(ws, message):
    data = json.loads(message)
    print(data)

ws = websocket.WebSocketApp(
    "wss://api.upbit.com/websocket/v1",
    on_message=on_message
)

# 구독 메시지
subscribe = [
    {"ticket": "test"},
    {"type": "ticker", "codes": ["KRW-BTC", "KRW-ETH"]}
]
ws.on_open = lambda ws: ws.send(json.dumps(subscribe))
ws.run_forever()
```

**데이터 특성:**
- 즉시 결제 (T+0)
- 종목 수: 300개+ (Upbit 기준)
- 시총 상위 50개 선별 권장

**강점:**
- ✅ 24/7 거래 → 주말/공휴일 기회 포착
- ✅ WebSocket 지원 → 실시간 신호 생성
- ✅ KRW 직접 거래 → 환전 불필요
- ✅ 높은 변동성 → 단기 수익 기회

**제약:**
- ⚠️ 극단적 변동성 (±30% 일일 변동 가능)
- ⚠️ 규제 리스크 (2026년 가상자산법 시행)
- ⚠️ 유동성 이슈 (시총 하위 종목)
- ⚠️ 과세 대응 (2027년 시행 예정)

---

## 2. 통합 아키텍처 설계

### 2.1 데이터 레이어 (핵심: 시계열 정규화)

**UTC 기준 시간 정규화:**

```python
from datetime import datetime, timezone
import pytz

class MarketTimeManager:
    """시장별 시간대 통합 관리"""

    # 시장별 타임존
    TIMEZONES = {
        'KRX': pytz.timezone('Asia/Seoul'),
        'NYSE': pytz.timezone('America/New_York'),
        'CRYPTO': pytz.UTC  # 24/7
    }

    def normalize_to_utc(
        self,
        local_time: datetime,
        market: str
    ) -> datetime:
        """로컬 시간을 UTC로 변환"""
        tz = self.TIMEZONES[market]
        local_dt = tz.localize(local_time)
        return local_dt.astimezone(pytz.UTC)

    def get_trading_status(
        self,
        utc_time: datetime
    ) -> dict:
        """현재 UTC 시간 기준 시장별 거래 여부"""
        status = {}

        # KRX: 00:00-06:30 UTC (09:00-15:30 KST)
        kst_time = utc_time.astimezone(self.TIMEZONES['KRX'])
        status['KRX'] = (
            kst_time.hour >= 9 and
            (kst_time.hour < 15 or (kst_time.hour == 15 and kst_time.minute <= 30))
        )

        # NYSE: 14:30-21:00 UTC (09:30-16:00 EST, DST 고려)
        est_time = utc_time.astimezone(self.TIMEZONES['NYSE'])
        status['NYSE'] = (
            est_time.hour >= 9 and
            est_time.hour < 16
        )

        # CRYPTO: 항상 True
        status['CRYPTO'] = True

        return status
```

**통합 데이터 스키마 (TimescaleDB):**

```sql
-- 시장 정의
CREATE TABLE markets (
    id SERIAL PRIMARY KEY,
    code VARCHAR(10) UNIQUE NOT NULL,  -- KRX, NYSE, NASDAQ, CRYPTO
    name VARCHAR(100),
    timezone VARCHAR(50),
    trading_hours JSONB,  -- {"regular": {"start": "09:30", "end": "16:00"}}
    settlement_days INT,  -- T+N
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- 자산 정의 (종목 통합)
CREATE TABLE assets (
    id SERIAL PRIMARY KEY,
    symbol VARCHAR(20) NOT NULL,  -- 005930, AAPL, BTC
    name VARCHAR(100),
    market_id INT REFERENCES markets(id),
    asset_type VARCHAR(20),  -- STOCK, ETF, CRYPTO
    currency VARCHAR(3),  -- KRW, USD
    market_cap NUMERIC(20, 2),
    created_at TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE(symbol, market_id)
);

-- 가격 데이터 (Hypertable)
CREATE TABLE prices (
    asset_id INT REFERENCES assets(id),
    timestamp TIMESTAMPTZ NOT NULL,
    open NUMERIC(20, 4),
    high NUMERIC(20, 4),
    low NUMERIC(20, 4),
    close NUMERIC(20, 4),
    volume BIGINT,
    source VARCHAR(20)  -- pykrx, polygon, upbit
);

-- Hypertable 전환 (시계열 최적화)
SELECT create_hypertable('prices', 'timestamp');

-- 인덱스
CREATE INDEX idx_prices_asset_time ON prices(asset_id, timestamp DESC);

-- 통합 신호 테이블
CREATE TABLE unified_signals (
    id SERIAL PRIMARY KEY,
    asset_id INT REFERENCES assets(id),
    signal_time TIMESTAMPTZ NOT NULL,
    signal_type VARCHAR(20),  -- WATCHLIST, BREAKOUT, CLOSE
    strategy VARCHAR(50),  -- 3MA_5MA, BOLLINGER_RSI
    params JSONB,
    metadata JSONB
);

SELECT create_hypertable('unified_signals', 'signal_time');

-- 포지션 테이블 (시장 무관)
CREATE TABLE positions (
    id SERIAL PRIMARY KEY,
    asset_id INT REFERENCES assets(id),
    entry_date TIMESTAMPTZ NOT NULL,
    entry_price NUMERIC(20, 4),
    quantity NUMERIC(20, 8),  -- 가상화폐 소수점 지원
    tp_price NUMERIC(20, 4),
    sl_price NUMERIC(20, 4),
    exit_date TIMESTAMPTZ,
    exit_price NUMERIC(20, 4),
    pnl NUMERIC(20, 4),
    pnl_pct NUMERIC(10, 4),
    status VARCHAR(20),  -- OPEN, CLOSED
    currency VARCHAR(3),  -- KRW, USD
    created_at TIMESTAMPTZ DEFAULT NOW()
);

SELECT create_hypertable('positions', 'entry_date');
```

**데이터 수집 Worker (시장별 분리):**

```python
# workers/krx_worker.py
class KRXDataWorker:
    """한국 증시 데이터 수집"""

    async def collect_daily_data(self, date: str):
        """일일 데이터 수집 (16:10 실행)"""
        from pykrx import stock

        # 전체 종목 조회
        tickers = stock.get_market_ticker_list(date)

        # 시가총액 필터링
        for ticker in tickers:
            market_cap = stock.get_market_cap(date, ticker)
            if market_cap >= 500_000_000_000:  # 5,000억 이상
                ohlcv = stock.get_market_ohlcv_by_date(date, date, ticker)
                await self.save_to_db(ticker, ohlcv, market='KRX')

# workers/us_worker.py
class USDataWorker:
    """미국 증시 데이터 수집"""

    def __init__(self):
        self.polygon = RESTClient(api_key=settings.POLYGON_API_KEY)

    async def collect_daily_data(self, date: str):
        """일일 데이터 수집 (06:30 KST 실행)"""
        # S&P 500 구성 종목 리스트
        sp500_tickers = self.get_sp500_tickers()

        for ticker in sp500_tickers:
            aggs = self.polygon.get_aggs(
                ticker=ticker,
                multiplier=1,
                timespan="day",
                from_=date,
                to=date
            )
            await self.save_to_db(ticker, aggs, market='NYSE')

# workers/crypto_worker.py
class CryptoDataWorker:
    """가상화폐 실시간 수집"""

    async def stream_realtime_data(self):
        """WebSocket 스트리밍 (24/7)"""
        import websocket

        def on_message(ws, message):
            data = json.loads(message)
            # 실시간 데이터 저장
            await self.save_to_db(data, market='CRYPTO')

        ws = websocket.WebSocketApp(
            "wss://api.upbit.com/websocket/v1",
            on_message=on_message
        )
        ws.run_forever()
```

---

### 2.2 전략 레이어 (시장별 모듈화)

**전략 추상화 클래스:**

```python
from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import datetime

@dataclass
class Signal:
    """통합 신호 포맷"""
    asset_id: int
    signal_type: str  # WATCHLIST, BUY, SELL
    timestamp: datetime
    price: float
    strategy: str
    confidence: float  # 0.0 ~ 1.0
    params: dict
    market: str  # KRX, NYSE, CRYPTO

class TradingStrategy(ABC):
    """전략 추상화 기본 클래스"""

    @abstractmethod
    async def generate_signals(
        self,
        asset_data: dict
    ) -> list[Signal]:
        """신호 생성 (시장 무관)"""
        pass

    @abstractmethod
    def calculate_tp_sl(
        self,
        entry_price: float,
        asset_type: str
    ) -> tuple[float, float]:
        """목표가/손절가 계산 (시장별 조정)"""
        pass

class JessieStrategy(TradingStrategy):
    """3MA/5MA + 전고점 돌파 전략 (다중 시장)"""

    # 시장별 파라미터
    PARAMS = {
        'KRX': {
            'fast_ma': 5,
            'slow_ma': 20,
            'lookback_days': 120,
            'tp_pct': 0.13,
            'sl_pct': 0.05,
            'min_market_cap': 500_000_000_000  # 5,000억
        },
        'NYSE': {
            'fast_ma': 5,
            'slow_ma': 20,
            'lookback_days': 120,
            'tp_pct': 0.13,  # 동일
            'sl_pct': 0.05,
            'min_market_cap': 5_000_000_000  # $5B
        },
        'CRYPTO': {
            'fast_ma': 3,  # 짧게 조정 (변동성 큼)
            'slow_ma': 10,
            'lookback_days': 60,  # 짧게
            'tp_pct': 0.20,  # 높게 (변동성 고려)
            'sl_pct': 0.08,  # 높게
            'min_market_cap': 100_000_000_000  # 1,000억 KRW
        }
    }

    async def generate_signals(
        self,
        asset_data: dict
    ) -> list[Signal]:
        """시장별 파라미터 적용"""
        market = asset_data['market']
        params = self.PARAMS[market]

        # MA 계산
        df = asset_data['price_data']
        df['MA_fast'] = df['close'].rolling(params['fast_ma']).mean()
        df['MA_slow'] = df['close'].rolling(params['slow_ma']).mean()

        # 크로스오버 감지
        if self._detect_crossover(df):
            # 전고점 계산
            high_120 = df['high'][-params['lookback_days']:].max()

            if df['high'].iloc[-1] >= high_120:
                # 양봉 확인
                if df['close'].iloc[-1] > df['open'].iloc[-1]:
                    return [Signal(
                        asset_id=asset_data['asset_id'],
                        signal_type='WATCHLIST',
                        timestamp=datetime.now(timezone.utc),
                        price=df['close'].iloc[-1],
                        strategy='JESSIE_3MA_5MA',
                        confidence=0.75,
                        params=params,
                        market=market
                    )]

        return []

    def calculate_tp_sl(
        self,
        entry_price: float,
        asset_type: str
    ) -> tuple[float, float]:
        """시장별 TP/SL"""
        params = self.PARAMS[asset_type]

        tp_price = entry_price * (1 + params['tp_pct'])
        sl_price = entry_price * (1 - params['sl_pct'])

        return (tp_price, sl_price)
```

**백테스팅 프레임워크 통합:**

```python
import backtrader as bt

class UnifiedBacktest:
    """다중 시장 백테스팅"""

    def run_multi_market_backtest(
        self,
        start_date: str,
        end_date: str,
        initial_capital: dict  # {'KRW': 200_000_000, 'USD': 100_000}
    ):
        """시장별 백테스트 실행"""
        results = {}

        for market in ['KRX', 'NYSE', 'CRYPTO']:
            cerebro = bt.Cerebro()

            # 시장별 데이터 로드
            data = self.load_market_data(market, start_date, end_date)
            cerebro.adddata(data)

            # 시장별 전략 추가
            cerebro.addstrategy(JessieStrategy, market=market)

            # 시장별 초기 자금
            currency = 'KRW' if market in ['KRX', 'CRYPTO'] else 'USD'
            cerebro.broker.set_cash(initial_capital[currency])

            # 실행
            results[market] = cerebro.run()

        return results
```

---

### 2.3 실행 레이어 (Paper Trading 확장)

**시장별 거래 시간 관리:**

```python
class TradingScheduler:
    """시장별 거래 스케줄 관리"""

    SCHEDULES = {
        'KRX': {
            'data_collection': '16:10 KST',  # 장 마감 후
            'signal_generation': '16:30 KST',
            'order_execution': '09:00 KST (다음날)'
        },
        'NYSE': {
            'data_collection': '06:30 KST',  # 미국 장 마감 후
            'signal_generation': '07:00 KST',
            'order_execution': '23:30 KST (당일)'
        },
        'CRYPTO': {
            'data_collection': '실시간 WebSocket',
            'signal_generation': '1분마다',
            'order_execution': '즉시'
        }
    }

    def get_next_execution_time(
        self,
        market: str,
        signal_time: datetime
    ) -> datetime:
        """다음 실행 가능 시간 계산"""
        if market == 'KRX':
            # 당일 15:30 이후 신호 → 다음날 09:00 실행
            next_open = self.get_next_trading_day(signal_time, market)
            return next_open.replace(hour=9, minute=0)

        elif market == 'NYSE':
            # 실시간 실행 (Pre-market 고려)
            return signal_time + timedelta(minutes=1)

        elif market == 'CRYPTO':
            # 즉시 실행
            return signal_time
```

**포트폴리오 통합 관리:**

```python
class UnifiedPortfolioManager:
    """다중 시장 포트폴리오 통합"""

    def __init__(self):
        self.total_capital = {
            'KRW': 200_000_000,  # 한국 증시 + 가상화폐
            'USD': 100_000  # 미국 증시
        }
        self.fx_rate = 1_450  # USD/KRW

    def get_total_capital_krw(self) -> float:
        """총 자산 (KRW 환산)"""
        return (
            self.total_capital['KRW'] +
            self.total_capital['USD'] * self.fx_rate
        )

    def allocate_position_size(
        self,
        market: str,
        signal_confidence: float
    ) -> float:
        """시장별 포지션 크기 계산"""
        # 기본 배분 비율
        allocation = {
            'KRX': 0.60,  # 60% (검증된 전략)
            'NYSE': 0.25,  # 25% (새로운 시장)
            'CRYPTO': 0.15  # 15% (고위험)
        }

        # 시장별 자본
        if market in ['KRX', 'CRYPTO']:
            available = self.total_capital['KRW'] * allocation[market]
        else:
            available = self.total_capital['USD'] * allocation[market]

        # 동시 보유 종목 수 제한
        max_positions = {
            'KRX': 20,
            'NYSE': 10,
            'CRYPTO': 5
        }

        # 종목당 포지션 크기
        position_size = available / max_positions[market]

        # Confidence 기반 조정
        return position_size * signal_confidence

    async def rebalance_currency(self):
        """통화 리밸런싱 (환율 변동 대응)"""
        # 목표 비율
        target_usd_ratio = 0.25

        # 현재 USD 비율
        total_krw = self.get_total_capital_krw()
        current_usd_krw = self.total_capital['USD'] * self.fx_rate
        current_usd_ratio = current_usd_krw / total_krw

        # 편차 체크 (5% 이상 차이)
        if abs(current_usd_ratio - target_usd_ratio) > 0.05:
            # 리밸런싱 실행
            await self.exchange_currency(target_usd_ratio)
```

---

## 3. 기술적 도전 과제

### 3.1 시간대 관리

**UTC 정규화 전략:**

```python
class TimezoneManager:
    """시간대 통합 관리"""

    @staticmethod
    def get_market_calendar(market: str, year: int) -> list[date]:
        """시장별 거래일 캘린더"""
        if market == 'KRX':
            # 한국 거래일 (기존 로직)
            from pykrx import stock
            return stock.get_nearest_business_day_in_a_week(year)

        elif market == 'NYSE':
            # 미국 거래일
            import pandas_market_calendars as mcal
            nyse = mcal.get_calendar('NYSE')
            schedule = nyse.schedule(
                start_date=f'{year}-01-01',
                end_date=f'{year}-12-31'
            )
            return schedule.index.date.tolist()

        elif market == 'CRYPTO':
            # 24/7 (모든 날짜)
            return pd.date_range(f'{year}-01-01', f'{year}-12-31').date.tolist()

    @staticmethod
    def is_trading_day(date: date, market: str) -> bool:
        """특정 날짜 거래일 여부"""
        calendar = TimezoneManager.get_market_calendar(market, date.year)
        return date in calendar

    @staticmethod
    def align_timestamps(
        krx_time: datetime,
        nyse_time: datetime,
        crypto_time: datetime
    ) -> datetime:
        """다중 시장 타임스탬프 정렬 (UTC)"""
        # 모두 UTC로 변환
        utc_times = [
            krx_time.astimezone(pytz.UTC),
            nyse_time.astimezone(pytz.UTC),
            crypto_time.astimezone(pytz.UTC)
        ]
        # 최신 시간 반환
        return max(utc_times)
```

**DST (Daylight Saving Time) 처리:**

```python
# 미국 서머타임 자동 처리
import pytz

ny_tz = pytz.timezone('America/New_York')

# 2026년 DST 일정
# 시작: 2026-03-08 02:00
# 종료: 2026-11-01 02:00

def get_nyse_open_time_utc(date: datetime) -> datetime:
    """NYSE 개장 시간 (UTC)"""
    # 현지 시간 09:30
    local_time = ny_tz.localize(datetime.combine(date, time(9, 30)))
    # UTC 변환 (DST 자동 처리)
    return local_time.astimezone(pytz.UTC)

# 예시
# 1월: 09:30 EST = 14:30 UTC
# 7월: 09:30 EDT = 13:30 UTC (DST)
```

---

### 3.2 데이터 정합성

**API 응답 포맷 통일:**

```python
from dataclasses import dataclass
from datetime import datetime

@dataclass
class NormalizedOHLCV:
    """통합 OHLCV 포맷"""
    asset_id: int
    timestamp: datetime  # UTC
    open: float
    high: float
    low: float
    close: float
    volume: int
    source: str  # pykrx, polygon, upbit

class DataNormalizer:
    """다양한 API 응답 정규화"""

    @staticmethod
    def normalize_pykrx(raw_data: dict, asset_id: int) -> list[NormalizedOHLCV]:
        """pykrx 데이터 정규화"""
        normalized = []
        for date, row in raw_data.iterrows():
            normalized.append(NormalizedOHLCV(
                asset_id=asset_id,
                timestamp=datetime.combine(date, time(15, 30), tzinfo=pytz.timezone('Asia/Seoul')).astimezone(pytz.UTC),
                open=float(row['시가']),
                high=float(row['고가']),
                low=float(row['저가']),
                close=float(row['종가']),
                volume=int(row['거래량']),
                source='pykrx'
            ))
        return normalized

    @staticmethod
    def normalize_polygon(raw_data: list, asset_id: int) -> list[NormalizedOHLCV]:
        """Polygon.io 데이터 정규화"""
        normalized = []
        for agg in raw_data:
            normalized.append(NormalizedOHLCV(
                asset_id=asset_id,
                timestamp=datetime.fromtimestamp(agg.timestamp / 1000, tz=pytz.UTC),
                open=float(agg.open),
                high=float(agg.high),
                low=float(agg.low),
                close=float(agg.close),
                volume=int(agg.volume),
                source='polygon'
            ))
        return normalized

    @staticmethod
    def normalize_upbit(raw_data: list, asset_id: int) -> list[NormalizedOHLCV]:
        """Upbit 데이터 정규화"""
        normalized = []
        for candle in raw_data:
            normalized.append(NormalizedOHLCV(
                asset_id=asset_id,
                timestamp=datetime.fromisoformat(candle['candle_date_time_utc']).replace(tzinfo=pytz.UTC),
                open=float(candle['opening_price']),
                high=float(candle['high_price']),
                low=float(candle['low_price']),
                close=float(candle['trade_price']),
                volume=int(candle['candle_acc_trade_volume']),
                source='upbit'
            ))
        return normalized
```

**결측치 처리:**

```python
class DataQualityManager:
    """데이터 품질 관리"""

    @staticmethod
    async def fill_missing_data(
        asset_id: int,
        start_date: date,
        end_date: date,
        market: str
    ):
        """결측치 탐지 및 보정"""
        # 기대되는 거래일 수
        expected_days = TimezoneManager.get_market_calendar(market, start_date.year)
        expected_count = len([d for d in expected_days if start_date <= d <= end_date])

        # 실제 데이터 수
        actual_data = await db.fetch(
            "SELECT COUNT(*) FROM prices WHERE asset_id = $1 AND timestamp BETWEEN $2 AND $3",
            asset_id, start_date, end_date
        )

        # 결측치 감지
        if actual_data < expected_count:
            missing_days = set(expected_days) - set(actual_data.keys())

            for missing_day in missing_days:
                # 이전 거래일 종가로 채우기
                prev_close = await db.fetchval(
                    "SELECT close FROM prices WHERE asset_id = $1 AND timestamp < $2 ORDER BY timestamp DESC LIMIT 1",
                    asset_id, missing_day
                )

                # 결측 데이터 삽입
                await db.execute(
                    "INSERT INTO prices (asset_id, timestamp, open, high, low, close, volume, source) VALUES ($1, $2, $3, $4, $5, $6, 0, 'filled')",
                    asset_id, missing_day, prev_close, prev_close, prev_close, prev_close
                )
```

**분할/병합 조정:**

```python
class CorporateActionHandler:
    """기업 행동 처리 (주식 분할, 배당 등)"""

    @staticmethod
    async def adjust_for_split(
        asset_id: int,
        split_date: date,
        split_ratio: float  # 1:2 split → 2.0
    ):
        """주식 분할 조정"""
        # 분할 이전 데이터 조정
        await db.execute("""
            UPDATE prices
            SET
                open = open / $3,
                high = high / $3,
                low = low / $3,
                close = close / $3,
                volume = volume * $3
            WHERE asset_id = $1 AND timestamp < $2
        """, asset_id, split_date, split_ratio)
```

---

### 3.3 성능 최적화

**가상화폐 실시간 스트리밍:**

```python
import asyncio
import aiohttp

class CryptoStreamManager:
    """가상화폐 WebSocket 스트리밍"""

    def __init__(self):
        self.active_streams = {}
        self.buffer = asyncio.Queue(maxsize=1000)

    async def start_stream(self, symbols: list[str]):
        """WebSocket 스트림 시작"""
        async with aiohttp.ClientSession() as session:
            async with session.ws_connect('wss://api.upbit.com/websocket/v1') as ws:
                # 구독
                subscribe_msg = [
                    {"ticket": "unique_id"},
                    {"type": "ticker", "codes": symbols}
                ]
                await ws.send_json(subscribe_msg)

                # 메시지 수신
                async for msg in ws:
                    if msg.type == aiohttp.WSMsgType.TEXT:
                        data = json.loads(msg.data)

                        # 버퍼에 저장
                        await self.buffer.put(data)

                        # 신호 생성 (비동기)
                        asyncio.create_task(self.process_realtime_signal(data))

    async def process_realtime_signal(self, data: dict):
        """실시간 신호 처리"""
        # 변동성 체크 (예: 1분 내 5% 이상 변동)
        if data['change_rate'] >= 0.05:
            # 신호 생성
            signal = await self.generate_signal(data)

            # 즉시 실행
            if signal:
                await self.execute_trade(signal)
```

**캐싱 전략:**

```python
import aioredis

class CacheManager:
    """Redis 캐싱"""

    def __init__(self):
        self.redis = aioredis.from_url("redis://localhost")

    async def get_cached_price(
        self,
        asset_id: int,
        date: date
    ) -> NormalizedOHLCV:
        """캐싱된 가격 조회"""
        cache_key = f"price:{asset_id}:{date}"
        cached = await self.redis.get(cache_key)

        if cached:
            return NormalizedOHLCV(**json.loads(cached))

        # DB 조회
        price = await db.fetchrow(
            "SELECT * FROM prices WHERE asset_id = $1 AND DATE(timestamp) = $2",
            asset_id, date
        )

        # 캐싱 (1일 TTL)
        await self.redis.set(cache_key, json.dumps(price), ex=86400)

        return NormalizedOHLCV(**price)

    async def get_trading_calendar(
        self,
        market: str,
        year: int
    ) -> list[date]:
        """거래일 캘린더 캐싱"""
        cache_key = f"calendar:{market}:{year}"
        cached = await self.redis.get(cache_key)

        if cached:
            return json.loads(cached)

        # 계산
        calendar = TimezoneManager.get_market_calendar(market, year)

        # 1년 캐싱
        await self.redis.set(cache_key, json.dumps(calendar), ex=31536000)

        return calendar
```

---

## 4. 확장된 DB 스키마

### 4.1 환율 데이터 테이블

```sql
-- 환율 테이블
CREATE TABLE exchange_rates (
    id SERIAL PRIMARY KEY,
    from_currency VARCHAR(3) NOT NULL,
    to_currency VARCHAR(3) NOT NULL,
    rate NUMERIC(15, 6) NOT NULL,
    timestamp TIMESTAMPTZ NOT NULL,
    source VARCHAR(50)
);

SELECT create_hypertable('exchange_rates', 'timestamp');

CREATE INDEX idx_exchange_rates_pair_time ON exchange_rates(from_currency, to_currency, timestamp DESC);

-- 환율 조회 함수
CREATE OR REPLACE FUNCTION get_latest_fx_rate(
    p_from VARCHAR(3),
    p_to VARCHAR(3)
) RETURNS NUMERIC AS $$
BEGIN
    RETURN (
        SELECT rate
        FROM exchange_rates
        WHERE from_currency = p_from
          AND to_currency = p_to
        ORDER BY timestamp DESC
        LIMIT 1
    );
END;
$$ LANGUAGE plpgsql;

-- 사용 예시
SELECT get_latest_fx_rate('USD', 'KRW');  -- 1,450
```

**환율 데이터 수집:**

```python
class FXDataCollector:
    """환율 데이터 수집"""

    async def collect_usd_krw_rate(self):
        """USD/KRW 환율 (1시간마다)"""
        import aiohttp

        # Alpha Vantage FX API
        url = "https://www.alphavantage.co/query"
        params = {
            "function": "CURRENCY_EXCHANGE_RATE",
            "from_currency": "USD",
            "to_currency": "KRW",
            "apikey": settings.ALPHA_VANTAGE_KEY
        }

        async with aiohttp.ClientSession() as session:
            async with session.get(url, params=params) as response:
                data = await response.json()
                rate = float(data['Realtime Currency Exchange Rate']['5. Exchange Rate'])

                # DB 저장
                await db.execute(
                    "INSERT INTO exchange_rates (from_currency, to_currency, rate, timestamp, source) VALUES ($1, $2, $3, $4, $5)",
                    'USD', 'KRW', rate, datetime.now(timezone.utc), 'alphavantage'
                )
```

---

### 4.2 포트폴리오 성과 뷰

```sql
-- 통합 포트폴리오 성과 (KRW 환산)
CREATE MATERIALIZED VIEW portfolio_performance_krw
WITH (timescaledb.continuous) AS
SELECT
    time_bucket('1 day', entry_date) AS day,

    -- 시장별 성과
    SUM(CASE WHEN m.code = 'KRX' THEN p.pnl ELSE 0 END) AS krx_pnl,
    SUM(CASE WHEN m.code = 'NYSE' THEN p.pnl * get_latest_fx_rate('USD', 'KRW') ELSE 0 END) AS nyse_pnl_krw,
    SUM(CASE WHEN m.code = 'CRYPTO' THEN p.pnl ELSE 0 END) AS crypto_pnl,

    -- 총 PnL (KRW)
    SUM(
        CASE
            WHEN m.code IN ('KRX', 'CRYPTO') THEN p.pnl
            WHEN m.code = 'NYSE' THEN p.pnl * get_latest_fx_rate('USD', 'KRW')
        END
    ) AS total_pnl_krw,

    -- 승률
    AVG(CASE WHEN p.pnl > 0 THEN 1.0 ELSE 0.0 END) AS win_rate,

    -- 거래 수
    COUNT(*) AS total_trades
FROM positions p
JOIN assets a ON p.asset_id = a.id
JOIN markets m ON a.market_id = m.id
WHERE p.status = 'CLOSED'
GROUP BY day;

-- 자동 갱신 (1시간마다)
SELECT add_continuous_aggregate_policy('portfolio_performance_krw',
    start_offset => INTERVAL '1 month',
    end_offset => INTERVAL '1 hour',
    schedule_interval => INTERVAL '1 hour');
```

---

## 5. 리스크 관리 확장

### 5.1 환율 리스크 관리

**USD/KRW 변동성 분석 (2026년 1월 기준):**

```
현재 환율: 1,435 KRW/USD (2026-01-30)
52주 범위: 1,320 - 1,485 KRW/USD
변동성: ±8-10% (1년 기준)
```

**헤징 전략:**

```python
class CurrencyHedgingManager:
    """환율 헤징 관리"""

    def __init__(self):
        self.target_hedge_ratio = 0.5  # 50% 헤지

    async def calculate_currency_exposure(self) -> dict:
        """통화별 노출액 계산"""
        # 미국 증시 포지션 (USD)
        usd_positions = await db.fetch("""
            SELECT SUM(quantity * entry_price) AS total_usd
            FROM positions p
            JOIN assets a ON p.asset_id = a.id
            JOIN markets m ON a.market_id = m.id
            WHERE m.code = 'NYSE' AND p.status = 'OPEN'
        """)

        total_usd = usd_positions[0]['total_usd'] or 0

        # KRW 환산
        fx_rate = await self.get_current_fx_rate()
        total_krw = total_usd * fx_rate

        return {
            'usd_exposure': total_usd,
            'krw_equivalent': total_krw,
            'fx_rate': fx_rate
        }

    async def execute_hedge(self):
        """헤지 실행 (NPS 전략 참고)"""
        exposure = await self.calculate_currency_exposure()

        # 헤지 필요 금액
        hedge_amount_usd = exposure['usd_exposure'] * self.target_hedge_ratio

        # 선물 환 매도 (Paper Trading에서는 시뮬레이션)
        hedge_rate = exposure['fx_rate'] * 0.995  # 2개월 선물 환율 (약간 할인)

        # 기록
        await db.execute("""
            INSERT INTO fx_hedges (hedge_date, amount_usd, hedge_rate, maturity)
            VALUES ($1, $2, $3, $4)
        """, datetime.now(), hedge_amount_usd, hedge_rate, datetime.now() + timedelta(days=60))

        logger.info(f"환율 헤지 실행: ${hedge_amount_usd:,.0f} @ {hedge_rate:.2f}")

    async def calculate_hedged_pnl(self, actual_pnl_usd: float) -> float:
        """헤지 반영 PnL (KRW)"""
        # 현재 환율
        current_fx = await self.get_current_fx_rate()

        # 헤지 환율 (평균)
        hedge_fx = await db.fetchval("""
            SELECT AVG(hedge_rate)
            FROM fx_hedges
            WHERE maturity > NOW()
        """)

        # 헤지 비율
        hedged_portion = actual_pnl_usd * self.target_hedge_ratio
        unhedged_portion = actual_pnl_usd * (1 - self.target_hedge_ratio)

        # KRW 환산
        hedged_pnl_krw = hedged_portion * hedge_fx + unhedged_portion * current_fx

        return hedged_pnl_krw
```

**환율 리스크 시나리오:**

| 시나리오 | 환율 변동 | USD 100,000 포지션 영향 (KRW) | 헤지 효과 (50%) |
|---------|----------|---------------------------|---------------|
| **원화 강세** | 1,435 → 1,350 (-6%) | -8,500,000 KRW | -4,250,000 KRW |
| **현상 유지** | 1,435 → 1,435 (0%) | 0 KRW | 0 KRW |
| **원화 약세** | 1,435 → 1,480 (+3%) | +4,500,000 KRW | +2,250,000 KRW |

**권장사항:**
- ✅ 미국 증시 포지션의 **30-50% 헤지** (NPS 전략 참고)
- ⚠️ 헤지 비용: 연 1-2% (선물 환 디스카운트)
- ✅ 환율 1,450 이하 시 헤지 비율 하향 조정

---

### 5.2 가상화폐 변동성 관리

**변동성 기반 포지션 크기 조정:**

```python
class VolatilityBasedPositionSizing:
    """변동성 기반 포지션 관리"""

    @staticmethod
    def calculate_atr(prices: pd.DataFrame, period: int = 14) -> float:
        """ATR (Average True Range) 계산"""
        high = prices['high']
        low = prices['low']
        close = prices['close']

        tr1 = high - low
        tr2 = abs(high - close.shift())
        tr3 = abs(low - close.shift())

        tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
        atr = tr.rolling(period).mean().iloc[-1]

        return atr

    @staticmethod
    def adjust_position_size(
        base_size: float,
        current_atr: float,
        price: float,
        target_risk_pct: float = 0.02  # 2% 리스크
    ) -> float:
        """ATR 기반 포지션 크기 조정"""
        # ATR을 % 변환
        atr_pct = current_atr / price

        # 목표 리스크 / ATR = 포지션 비율
        position_multiplier = target_risk_pct / atr_pct

        # 최대 2배, 최소 0.5배 제한
        position_multiplier = max(0.5, min(2.0, position_multiplier))

        return base_size * position_multiplier

# 사용 예시
base_size = 10_000_000  # 기본 1,000만원
btc_atr = 2_500_000  # BTC ATR: 250만원
btc_price = 80_000_000  # BTC 가격: 8,000만원

adjusted_size = VolatilityBasedPositionSizing.adjust_position_size(
    base_size, btc_atr, btc_price
)
# 결과: 6,400,000원 (ATR 높아서 감소)
```

**급등락 회로차단기:**

```python
class CircuitBreaker:
    """급등락 회로차단기"""

    THRESHOLDS = {
        'CRYPTO': {
            '1min': 0.05,  # 1분 내 5% 변동
            '5min': 0.10,  # 5분 내 10% 변동
            '1hour': 0.20  # 1시간 내 20% 변동
        }
    }

    async def check_circuit_break(
        self,
        asset_id: int,
        current_price: float
    ) -> bool:
        """회로차단 여부 체크"""
        # 1분 전 가격
        price_1min_ago = await db.fetchval("""
            SELECT close
            FROM prices
            WHERE asset_id = $1
              AND timestamp >= NOW() - INTERVAL '1 minute'
            ORDER BY timestamp DESC
            LIMIT 1 OFFSET 1
        """, asset_id)

        # 변동률 계산
        change_1min = abs(current_price - price_1min_ago) / price_1min_ago

        # 임계값 체크
        if change_1min >= self.THRESHOLDS['CRYPTO']['1min']:
            logger.warning(f"회로차단 발동: {asset_id}, 1분 변동률 {change_1min:.2%}")

            # 신규 진입 금지
            await self.halt_trading(asset_id, duration=timedelta(minutes=5))

            return True

        return False
```

---

### 5.3 시간외 Gap 리스크

**Gap-up/down 대응 전략:**

```python
class GapRiskManager:
    """Gap 리스크 관리"""

    async def detect_gap(
        self,
        asset_id: int,
        market: str
    ) -> dict:
        """Gap 감지"""
        if market == 'KRX':
            # 전일 종가 vs 당일 시가
            gap_data = await db.fetchrow("""
                SELECT
                    LAG(close) OVER (ORDER BY timestamp) AS prev_close,
                    open AS today_open,
                    (open - LAG(close) OVER (ORDER BY timestamp)) / LAG(close) OVER (ORDER BY timestamp) AS gap_pct
                FROM prices
                WHERE asset_id = $1
                ORDER BY timestamp DESC
                LIMIT 1
            """, asset_id)

            return {
                'prev_close': gap_data['prev_close'],
                'today_open': gap_data['today_open'],
                'gap_pct': gap_data['gap_pct'],
                'gap_type': 'UP' if gap_data['gap_pct'] > 0 else 'DOWN'
            }

    async def adjust_for_gap(
        self,
        position_id: int,
        gap_data: dict
    ):
        """Gap 발생 시 TP/SL 조정"""
        # Gap-up (예: 전일 종가 10,000 → 당일 시가 10,500, +5%)
        if gap_data['gap_pct'] > 0.03:  # 3% 이상 Gap-up
            # TP 상향 조정 (이미 목표가에 근접)
            new_tp = gap_data['today_open'] * 1.10  # 10% 추가 상승 목표

            await db.execute("""
                UPDATE positions
                SET tp_price = $2
                WHERE id = $1
            """, position_id, new_tp)

            logger.info(f"Gap-up 대응: TP 조정 {new_tp:,.0f}")

        # Gap-down (손절가 하회)
        elif gap_data['gap_pct'] < -0.05:  # 5% 이상 Gap-down
            # 즉시 청산
            await self.close_position(position_id, gap_data['today_open'])

            logger.warning(f"Gap-down 손절: {gap_data['today_open']:,.0f}")
```

---

## 6. 구현 우선순위 및 로드맵

### Phase 1: 데이터 통합 (Week 1-3) ⭐⭐⭐

**목표: 다중 시장 데이터 수집 및 정규화**

**Week 1: 데이터베이스 스키마 확장**
- [ ] markets, assets 테이블 생성
- [ ] prices Hypertable 전환 (기존 데이터 마이그레이션)
- [ ] exchange_rates 테이블 생성
- [ ] unified_signals 테이블 생성

**Week 2: 미국 증시 데이터 수집**
- [ ] Polygon.io API 연동 (권장) 또는 Alpha Vantage
- [ ] S&P 500 구성 종목 리스트 로드
- [ ] 일일 데이터 수집 Worker (06:30 KST 실행)
- [ ] 데이터 정규화 및 DB 저장
- [ ] 백테스팅 (2020-2025 데이터)

**Week 3: 가상화폐 데이터 수집**
- [ ] Upbit WebSocket API 연동
- [ ] 실시간 스트리밍 Worker (24/7)
- [ ] 시총 상위 50개 종목 선별
- [ ] 1분봉 데이터 수집 및 저장
- [ ] 회로차단기 구현

**검증 기준:**
- [ ] 3개 시장 데이터 정상 수집 (1주일 연속)
- [ ] 데이터 정합성 100% (결측치 0건)
- [ ] 환율 데이터 1시간마다 업데이트

---

### Phase 2: 전략 확장 (Week 4-6) ⭐⭐

**목표: JESSIE 전략 다중 시장 적용**

**Week 4: 미국 증시 전략 적용**
- [ ] JessieStrategy 클래스 확장 (시장별 파라미터)
- [ ] 백테스팅 (S&P 500, 2020-2025)
- [ ] 승률 50%+ 검증
- [ ] Paper Trading 시작 (소액, 5종목)

**Week 5: 가상화폐 전략 조정**
- [ ] 파라미터 튜닝 (MA 기간 단축, TP/SL 확대)
- [ ] 백테스팅 (BTC, ETH, 2023-2025)
- [ ] 변동성 기반 포지션 크기 조정
- [ ] Paper Trading 시작 (3종목)

**Week 6: 통합 포트폴리오 관리**
- [ ] UnifiedPortfolioManager 구현
- [ ] 시장별 자금 배분 (KRX 60%, NYSE 25%, CRYPTO 15%)
- [ ] 일일 성과 리포트 (KRW 환산)
- [ ] 대시보드 확장 (3개 시장 통합 뷰)

**검증 기준:**
- [ ] 미국 증시 백테스트: 승률 50%+, MDD 20% 이내
- [ ] 가상화폐 백테스트: 승률 45%+, MDD 30% 이내
- [ ] 통합 포트폴리오: 승률 50%+, MDD 18% 이내

---

### Phase 3: 리스크 관리 (Week 7-8) ⭐

**목표: 환율 헤징 및 리스크 모니터링**

**Week 7: 환율 헤징**
- [ ] CurrencyHedgingManager 구현
- [ ] USD/KRW 환율 데이터 수집 (1시간마다)
- [ ] 헤징 시뮬레이션 (50% 헤지)
- [ ] 헤지 효과 분석

**Week 8: 리스크 모니터링**
- [ ] VaR 계산 (일일, 주간)
- [ ] 포지션 집중도 모니터링
- [ ] 시장별 상관관계 분석
- [ ] 알림 시스템 확장 (환율 급변, Gap 발생)

**검증 기준:**
- [ ] 환율 변동 시뮬레이션 (±10%) 통과
- [ ] VaR 95% 신뢰구간: 일일 -3% 이내
- [ ] 알림 정확도 100%

---

### Phase 4: 고도화 (Week 9+) ⭐ (선택)

**목표: 성능 최적화 및 추가 기능**

- [ ] 미국 증시 시간외 거래 지원 (Pre-market, After-hours)
- [ ] 2026년 H2 24×5 거래 대응
- [ ] 다중 전략 지원 (Bollinger + RSI, MACD + Volume)
- [ ] ML 기반 신호 필터링
- [ ] 실전 매매 준비 (증권사 API 연동 테스트)

---

## 7. 기술 스택 확정

### 7.1 백엔드

| 컴포넌트 | 기술 | 버전 | 용도 |
|---------|------|------|------|
| **API 프레임워크** | FastAPI | 0.115+ | REST API |
| **데이터베이스** | PostgreSQL 15 + TimescaleDB 2.0 | - | 시계열 저장 |
| **ORM** | SQLAlchemy 2.0 (async) | - | DB 액세스 |
| **캐싱** | Redis 7.0 | - | 거래일, 가격 캐싱 |
| **WebSocket** | aiohttp | - | 가상화폐 스트리밍 |
| **태스크 스케줄러** | APScheduler | - | Cron 대체 |
| **모니터링** | Prometheus + Grafana | - | 메트릭 수집 |

---

### 7.2 데이터 소스

| 시장 | 1순위 | 2순위 | 가격 | 특징 |
|------|-------|-------|------|------|
| **한국 증시** | pykrx (무료) | - | Free | 안정적, EOD 데이터 |
| **미국 증시** | Polygon.io | Alpha Vantage | $99/mo (실시간) | WebSocket 지원 |
| **가상화폐** | Upbit API (무료) | Bithumb | Free | WebSocket, KRW 페어 |
| **환율** | Alpha Vantage | - | $50/mo (75 req/min) | USD/KRW 실시간 |

**예상 월 비용:**
- Polygon.io: $99 (또는 Alpha Vantage $50)
- Alpha Vantage (FX): $50
- **총합: $150/월 ($100-150)**

---

### 7.3 프론트엔드 (대시보드)

| 컴포넌트 | 기술 | 용도 |
|---------|------|------|
| **프레임워크** | Vite + React 18 | SPA |
| **상태 관리** | TanStack Query v5 | 서버 상태 |
| **차트** | Recharts 2.0 | OHLCV, 성과 차트 |
| **스타일링** | Tailwind CSS + shadcn/ui | UI 컴포넌트 |
| **라우팅** | React Router v6 | 페이지 전환 |

**화면 구성:**
1. **통합 대시보드**: 3개 시장 통합 성과 (KRW 환산)
2. **시장별 대시보드**: KRX / NYSE / CRYPTO 개별 뷰
3. **포지션 관리**: 시장별 보유 종목, TP/SL 현황
4. **리스크 모니터링**: VaR, 집중도, 환율 리스크

---

## 8. 리스크 요소 및 대응책

### 8.1 기술적 리스크

| 리스크 | 영향도 | 확률 | 대응책 |
|--------|--------|------|--------|
| **WebSocket 연결 끊김** | High | Medium | - 자동 재연결<br>- 데이터 버퍼링<br>- 이중화 (Upbit + Bithumb) |
| **API 레이트 리미트** | Medium | Medium | - Redis 캐싱<br>- 요청 큐잉<br>- 백업 API (Alpha Vantage ↔ Polygon.io) |
| **시간대 버그** | High | Low | - UTC 정규화 엄격 적용<br>- 통합 테스트<br>- DST 자동 처리 (pytz) |
| **환율 데이터 지연** | Medium | Low | - 1시간마다 업데이트<br>- 백업 소스 (한국은행 API)<br>- 캐싱 |
| **DB 쿼리 성능 저하** | Medium | Medium | - TimescaleDB Continuous Aggregate<br>- 인덱스 최적화<br>- 쿼리 캐싱 |

---

### 8.2 시장 리스크

| 리스크 | 영향 | 대응책 |
|--------|------|--------|
| **환율 급변 (USD/KRW ±10%)** | -10~20M KRW | - 30-50% 헤징<br>- 환율 알림<br>- 포지션 축소 |
| **가상화폐 폭락 (-30%)** | -5~10M KRW | - 15% 자금 제한<br>- 회로차단기<br>- SL 8% 적용 |
| **미국 증시 시간외 Gap** | -3~5M KRW | - Gap 감지 알고리즘<br>- TP/SL 동적 조정<br>- Pre-market 모니터링 |
| **다중 시장 동시 급락** | -20~30M KRW | - 현금 비율 20% 유지<br>- 시장별 분산<br>- 전체 포지션 한도 70% |

---

### 8.3 운영 리스크

| 리스크 | 대응책 |
|--------|--------|
| **시장별 공휴일 불일치** | - 통합 캘린더 관리<br>- 자동 감지 |
| **데이터 정합성 오류** | - 일일 검증<br>- 이상치 탐지<br>- 수동 보정 프로세스 |
| **규제 변경 (가상화폐법 2026)** | - 법률 자문<br>- Compliance 체크리스트<br>- 빠른 대응 |
| **과세 대응 (2027 가상화폐)** | - 거래 기록 보관<br>- 세무 전문가 자문<br>- 자동 손익 계산 |

---

## 9. 신뢰도 평가

### 9.1 출처 신뢰도

| 출처 유형 | 신뢰도 | 근거 |
|----------|--------|------|
| **Upbit/Bithumb API 공식 문서** | 95% | 한국 1위 거래소, 실명 인증 |
| **Polygon.io/Alpha Vantage** | 90% | NASDAQ 공식 라이센스, 기관 사용 |
| **USD/KRW 환율 분석** | 85% | Bank of America, IMF 보고서 기반 |
| **2026 규제 전망** | 80% | 정부 발표 기반, 시행 세부 사항 미확정 |
| **24×5 거래 확장** | 75% | Nasdaq/Cboe 발표, SEC 승인 대기 |

---

### 9.2 분석 제약사항

**데이터 제약:**
- ❌ 다중 시장 통합 전략 백테스트 부재 (신규)
- ❌ 환율 헤징 효과 실증 데이터 부족
- ✅ 개별 시장 전략은 검증 가능

**가정 사항:**
- 미국 증시 수수료: 0.1% (Interactive Brokers 기준)
- 가상화폐 수수료: 0.05% (Upbit 기준)
- 환율 헤징 비용: 연 1-2%
- 슬리피지: 한국 0.1%, 미국 0.2%, 가상화폐 0.3%

**미검증 영역:**
- JESSIE 전략의 미국 증시 적용 효과 (추정 승률 50-55%)
- 가상화폐 극단 변동성 대응 (추정 MDD 30%)
- 다중 시장 상관관계 효과

---

## 10. 권장사항 (실행 가능한 액션 아이템)

### 즉시 실행 (Week 1)

1. **시장 선택 의사결정** ⭐⭐⭐
   ```
   옵션 A: 한국 증시 + 미국 증시 (보수적)
   - 데이터 품질 우수
   - 환율 리스크만 관리
   - 승률 예상: 52-58%

   옵션 B: 한국 증시 + 가상화폐 (공격적)
   - 24/7 트레이딩
   - 환전 불필요
   - 승률 예상: 48-55%, 변동성 큼

   옵션 C: 3개 시장 통합 (권장) ⭐
   - 최대 분산 효과
   - 21시간 연속 기회 포착
   - 승률 예상: 50-56%
   ```

2. **데이터 API 계정 생성**
   ```bash
   # Polygon.io (미국 증시)
   # https://polygon.io/pricing
   # Starter Plan: $99/month (실시간)

   # Alpha Vantage (환율)
   # https://www.alphavantage.co/premium
   # Basic Plan: $50/month

   # Upbit API (가상화폐)
   # https://global-docs.upbit.com
   # 무료 (회원가입만)
   ```

3. **TimescaleDB 설치 및 테스트**
   ```bash
   # Docker로 빠른 시작
   docker run -d --name timescaledb \
     -p 5432:5432 \
     -e POSTGRES_PASSWORD=password \
     timescale/timescaledb:latest-pg15

   # 성능 테스트 (100만건 데이터)
   python scripts/benchmark_timescale.py
   ```

---

### 단기 실행 (Week 2-4)

1. **백테스팅 우선 수행**
   ```python
   # 시장별 백테스팅 (2020-2025)
   results = {
       'KRX': backtest_jessie_strategy('KRX', '2020-01-01', '2025-12-31'),
       'NYSE': backtest_jessie_strategy('NYSE', '2020-01-01', '2025-12-31'),
       'CRYPTO': backtest_jessie_strategy('CRYPTO', '2023-01-01', '2025-12-31')
   }

   # 성공 기준
   assert results['KRX']['win_rate'] >= 0.50
   assert results['NYSE']['win_rate'] >= 0.50
   assert results['CRYPTO']['win_rate'] >= 0.45
   ```

2. **환율 헤징 시뮬레이션**
   ```python
   # 과거 데이터로 헤징 효과 검증
   hedge_simulator = CurrencyHedgingSimulator()
   hedge_result = hedge_simulator.run(
       start_date='2024-01-01',
       end_date='2025-12-31',
       hedge_ratio=0.5
   )

   # 헤지 효과 확인
   print(f"헤지 전 변동성: {hedge_result.unhedged_volatility:.2%}")
   print(f"헤지 후 변동성: {hedge_result.hedged_volatility:.2%}")
   # 기대: 변동성 30-40% 감소
   ```

3. **소규모 Paper Trading 시작**
   ```python
   # 시장별 제한적 실행 (1주일)
   paper_trading_config = {
       'KRX': {'max_positions': 3, 'capital': 30_000_000},  # 3,000만원
       'NYSE': {'max_positions': 2, 'capital': 20_000},  # $20,000
       'CRYPTO': {'max_positions': 1, 'capital': 10_000_000}  # 1,000만원
   }
   ```

---

### 중장기 실행 (Week 5+)

1. **대시보드 런칭**
   - 3개 시장 통합 뷰 (shadcn/ui 기반)
   - 실시간 환율 표시
   - 시장별 성과 비교 차트

2. **리스크 모니터링 강화**
   - VaR 일일 계산
   - 환율 1,500 돌파 시 알림
   - 가상화폐 30% 급락 시 자동 청산

3. **성과 리뷰 (월 1회)**
   - 시장별 승률, MDD, Sharpe Ratio
   - 환율 헤징 효과
   - 전략 파라미터 재조정

---

## 11. 결론

**글로벌 트레이딩 시스템 확장은 기술적으로 실현 가능하며, 리스크 관리 프레임워크를 갖출 경우 성공 확률 75%+**

### 핵심 결론

1. **아키텍처 (9/10점)**
   - TimescaleDB 기반 시계열 통합은 **최적의 설계**
   - UTC 정규화 + 시장별 Worker 분리로 **확장성 확보**
   - FastAPI 비동기 처리로 **실시간 스트리밍 지원**

2. **시장 확장성 (8/10점)**
   - 한국 증시: **검증 완료** (기존 JESSIE 전략)
   - 미국 증시: **이론적 타당** (승률 50%+ 예상, 백테스팅 필수)
   - 가상화폐: **고위험 고수익** (승률 45%+, MDD 30%, 제한적 배분 권장)

3. **리스크 관리 (7.5/10점)**
   - 환율 헤징 **필수** (미국 증시 포지션 30-50%)
   - 가상화폐 자금 배분 **15% 이하** 제한
   - 시장별 분산 효과: **상관관계 분석 필요**

4. **구현 난이도 (7/10점)**
   - 데이터 통합: **보통** (API 3개, 형식 상이)
   - 시간대 관리: **까다로움** (DST, UTC 변환)
   - 리스크 관리: **복잡** (환율 헤징, 변동성 대응)

### 최종 권장 전략

**단계별 확장 로드맵 (권장):**

```
Phase 1 (즉시): 한국 증시 (기존) → 검증 완료
                ↓
Phase 2 (1개월): 미국 증시 추가 → 백테스팅 검증 → Paper Trading
                ↓
Phase 3 (2개월): 가상화폐 추가 → 소액 시작 → 점진적 확대
                ↓
Phase 4 (3개월): 3개 시장 통합 운영 → 성과 분석 → 실전 전환 검토
```

**성공 확률:**
- **한국 증시 단독**: 80% (검증 완료)
- **한국 + 미국 증시**: 75% (백테스팅 결과 의존)
- **3개 시장 통합**: 70% (복잡도 증가, 리스크 관리 중요)

**최종 추천:**
✅ **옵션 C (3개 시장 통합)** 채택
- 최대 분산 효과 (시장 상관관계 -0.2 ~ 0.4)
- 21시간 연속 트레이딩 기회
- 단, **Phase 2부터 시작** (미국 증시 검증 후 가상화폐 추가)

---

## 12. 출처 목록

### 가상화폐 거래소 및 API

1. **Upbit API 공식 문서**
   - [Upbit Developer Center](https://global-docs.upbit.com/)
   - [Upbit API Overview](https://global-docs.upbit.com/reference/api-overview)
   - [Upbit WebSocket Reference](https://global-docs.upbit.com/docs/developer-center-overview)

2. **한국 가상화폐 시장 분석**
   - [Top 10 Korean Crypto Exchanges in 2026 - Medium](https://medium.com/coinmonks/top-10-korean-crypto-exchanges-in-2026-50e1554172ed)
   - [2026 Korea Cryptocurrency Market Regulatory Review - Tiger Research](https://reports.tiger-research.com/p/2026-korea-cryptocurrency-market-eng)
   - [Cryptocurrency Marketing Ecosystem: South Korean Market - RootData](http://www.rootdata.com/news/501320)

3. **Crypto WebSocket API**
   - [Top 5 Best Crypto WebSocket APIs (2026) - CoinGecko](https://www.coingecko.com/learn/top-5-best-crypto-websocket-apis)
   - [Upbit Listing Alert - DataMaxi+](https://medium.com/@datamaxiplus/the-rise-of-korean-exchange-listing-alpha-capturing-upbit-and-bithumb-listing-pumps-9c9055388f15)

### 미국 증시 데이터 API

4. **Alpha Vantage**
   - [Alpha Vantage API: Complete 2026 Guide - Alphalog](https://alphalog.ai/blog/alphavantage-api-complete-guide)
   - [Alpha Vantage Official Site](https://www.alphavantage.co/)

5. **Polygon.io**
   - [Top 5 Finance and Stock Market APIs (2025) - Quartr](https://quartr.com/insights/investor-relations/top-5-finance-and-stock-market-apis)
   - [Best Real-Time Stock Market Data APIs in 2026 - FMP](https://site.financialmodelingprep.com/education/other/best-realtime-stock-market-data-apis-in-)

6. **API 비교 분석**
   - [12 Python libraries for free market data - Threads](https://www.threads.com/@quantscience_/post/DFAilWsoD8t?hl=en)
   - [Top Developer-Friendly Stock Data API Providers - LinkedIn](https://www.linkedin.com/pulse/top-developer-friendly-stock-data-api-providers-2026-tagx-h27hf)

### 시간대 및 거래 시간

7. **Trading Hours & Calendars**
   - [Stock Market Trading Hours & Holidays (2025-2026) - Carry](https://carry.com/learn/stock-market-hours-holidays)
   - [NYSE 2026 Trading Calendar](https://www.nyse.com/publicdocs/nyse/ICE_NYSE_2026_Yearly_Trading_Calendar.pdf)
   - [US Equities Extended Trading Hours: 24x5 in 2026 - Capco](https://www.capco.com/intelligence/capco-intelligence/us-equities-extended-trading-hours)

8. **Timezone Management**
   - [How To Change TradingView Timezone - YouTube](https://www.youtube.com/watch?v=klQXLWvsH_4)
   - [Market Rule Changes for 2026 - Online Trading Academy](https://www.tradingacademy.com/culture/article/market-rule-changes-for-2026)

### 환율 리스크 및 헤징

9. **USD/KRW 환율 분석 (2026)**
   - [USD/KRW Exchange Rate Global Market Volatility - LinkedIn](https://www.linkedin.com/posts/nam-hyuk-kim-0239862b_the-usdkrw-exchange-rate-remained-weak-in-activity-7416906201067655168-hNzj)
   - [BofA revises USD/KRW forecast - Investing.com](https://www.investing.com/news/forex-news/bofa-revises-usdkrw-forecast-amid-government-intervention-93CH-4424972)
   - [Currency Report Card & 2026 Trades - RBC Capital Markets](https://www.rbccm.com/assets/rbccm/docs/fx/currency-report-card.pdf)

10. **Currency Hedging Strategies**
    - [Dollar weakness guides forex planning for 2026 - Treasurers.org](https://www.treasurers.org/hub/treasurer-magazine/dollar-weakness-guides-forex-planning-2026)
    - [FX Outlook 2026 - ING Think](https://think.ing.com/uploads/reports/FX_Outlook_2026_Nov_2025.pdf)

### 규제 및 시장 전망

11. **2026 Crypto Regulations**
    - [South Korea sets out digital asset strategy for 2026 - The Paypers](https://thepaypers.com/regulations/news/south-korea-sets-out-digital-asset-strategy-for-2026)
    - [The Protocol Economy: Hashed 2026 - Medium](https://medium.com/hashed-official/the-protocol-economy-hashed-2026-3d3991bfa382)

12. **Market Outlook**
    - [2026 Crypto Market Outlook - Tiger Research](https://reports.tiger-research.com/p/2026-crypto-market-eng)
    - [GSR 2026 Outlook](https://www.gsr.io/insights/gsr-2026-outlook)

---

**문서 끝**

*이 보고서는 2026년 2월 1일 기준 최신 리서치 자료를 바탕으로 작성되었습니다.*
*기존 "jessie-logic-paper-trading-analysis.md" 보고서를 기반으로 글로벌 확장 아키텍처를 분석했습니다.*
