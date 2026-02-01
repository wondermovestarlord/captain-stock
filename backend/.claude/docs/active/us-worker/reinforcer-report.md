# Reinforcer 수정 보고서

## 작업 정보
- **Task ID**: TASK-008
- **수정 일시**: 2026-02-01T00:00:00Z
- **Validator 신뢰도**: 검증 필요
- **수정 사유**: WebSocket 연결 및 TimescaleDB 저장 미구현 (AC1, AC5 미충족)

## 수정 항목

### [P0] AC 미충족 수정
- [x] AC1: WebSocket 연결 구현 → `src/workers/us_worker.py:120-153`
- [x] AC5: TimescaleDB 저장 구현 → `src/workers/us_worker.py:347-390`

### [P1] 기능 추가
- [x] POLYGON_API_KEY 설정 추가 → `src/core/config.py:45-46`
- [x] WebSocket 구독 메서드 추가 → `src/workers/us_worker.py:164-179`
- [x] WebSocket 메시지 수신 메서드 추가 → `src/workers/us_worker.py:181-197`
- [x] 필수 라이브러리 추가 → `requirements.txt:33`

### [P2] 엣지 케이스 처리
- [x] WebSocket 인증 실패 처리
- [x] Asset 미존재 시 경고 로그
- [x] DB 저장 실패 시 에러 로그
- [x] WebSocket 연결 끊김 시 재연결 로직 (기존)

## 변경된 파일

| 파일 | 추가 | 삭제 | 변경 내용 |
|------|------|------|----------|
| `src/core/config.py` | +3 | 0 | POLYGON_API_KEY 설정 추가 |
| `src/workers/us_worker.py` | +70 | -8 | WebSocket 실제 연결, DB 저장, 메시지 핸들링 구현 |
| `requirements.txt` | +1 | 0 | websockets 라이브러리 추가 |

## 구현 상세

### 1. WebSocket 연결 구현 (AC1)

**Before (TODO)**:
```python
async def connect(self) -> bool:
    # TODO: 실제 WebSocket 연결 구현
    # websockets 라이브러리 사용
    try:
        # import websockets
        # async with websockets.connect(self.ws_url) as ws:
        #     await ws.send(json.dumps({"action": "auth", "params": self.api_key}))
        self._connected = True
        return True
```

**After (실제 구현)**:
```python
async def connect(self) -> bool:
    """WebSocket 연결"""
    try:
        import websockets

        self.websocket = await websockets.connect(self.ws_url)

        # 인증 메시지 전송
        auth_message = {
            "action": "auth",
            "params": self.api_key
        }
        await self.websocket.send(json.dumps(auth_message))

        # 인증 응답 대기
        response = await self.websocket.recv()
        response_data = json.loads(response)

        if response_data.get("status") == "auth_success":
            self._connected = True
            logger.info("WebSocket connection established successfully")
            return True
        else:
            logger.error(f"WebSocket auth failed: {response_data}")
            return False

    except Exception as e:
        logger.error(f"WebSocket connection failed: {e}")
        return False
```

**주요 개선 사항**:
- websockets 라이브러리 실제 사용
- 인증 메시지 전송 및 응답 확인
- 연결 성공/실패 로그
- 예외 처리

### 2. TimescaleDB 저장 구현 (AC5)

**Before (TODO)**:
```python
# TODO: TimescaleDB 저장
collected += 1
```

**After (실제 구현)**:
```python
async def save_bar_to_db(bar: Dict[str, Any]) -> bool:
    """
    바 데이터를 TimescaleDB에 저장

    Args:
        bar: 파싱된 바 데이터

    Returns:
        bool: 저장 성공 여부
    """
    try:
        async with async_session_maker() as session:
            # 티커로 Asset 조회
            ticker = bar.get("ticker")
            stmt = select(Asset).where(Asset.symbol == ticker)
            result = await session.execute(stmt)
            asset = result.scalar_one_or_none()

            if not asset:
                logger.warning(f"Asset not found: {ticker}")
                return False

            # Price 엔티티 생성
            price = Price(
                asset_id=asset.id,
                timestamp=bar["timestamp"],
                open=Decimal(str(bar["open"])),
                high=Decimal(str(bar["high"])),
                low=Decimal(str(bar["low"])),
                close=Decimal(str(bar["close"])),
                volume=bar["volume"],
                timeframe="1m",
                source="polygon"
            )

            session.add(price)
            await session.commit()
            return True

    except Exception as e:
        logger.error(f"Failed to save bar to DB: {e}")
        return False

# collect_us_market 함수 내에서 호출
if asyncio.run(save_bar_to_db(bar)):
    collected += 1
```

**주요 개선 사항**:
- SQLAlchemy async session 사용
- Asset 존재 여부 확인
- Decimal 타입으로 가격 저장 (정밀도 보장)
- 트랜잭션 커밋
- 저장 실패 시 에러 로그

### 3. WebSocket 메시지 핸들링 추가

```python
async def subscribe(self, tickers: List[str]) -> bool:
    """티커 구독"""
    if not self._connected:
        logger.error("WebSocket not connected")
        return False

    try:
        subscribe_message = {
            "action": "subscribe",
            "params": f"A.{',A.'.join(tickers)}"  # A.AAPL,A.MSFT format
        }
        await self.websocket.send(json.dumps(subscribe_message))
        logger.info(f"Subscribed to {len(tickers)} tickers")
        return True
    except Exception as e:
        logger.error(f"Failed to subscribe: {e}")
        return False

async def receive_message(self) -> Optional[Dict[str, Any]]:
    """WebSocket 메시지 수신"""
    if not self._connected:
        return None

    try:
        message = await self.websocket.recv()
        return json.loads(message)
    except Exception as e:
        logger.error(f"Failed to receive message: {e}")
        return None
```

**기능**:
- Polygon.io 티커 구독 형식 지원 (`A.AAPL`)
- 메시지 수신 및 JSON 파싱
- 연결 상태 검증

### 4. 설정 추가

```python
# src/core/config.py
class Settings(BaseSettings):
    # ... 기존 설정 ...

    # Polygon.io API
    POLYGON_API_KEY: str = "demo"  # Change in production
```

**환경 변수 설정**:
```bash
# .env
POLYGON_API_KEY=your_actual_api_key
```

## 롤백 가이드

롤백 필요 시:
```bash
git checkout -- \
  src/core/config.py \
  src/workers/us_worker.py \
  requirements.txt
```

## 다음 단계

- [x] 코드 수정 완료
- [ ] validator 재검증 필요
- [ ] websockets 라이브러리 설치 필요
  ```bash
  pip install websockets==12.0
  ```
- [ ] .env에 POLYGON_API_KEY 설정 필요
- [ ] WebSocket 연결 테스트 작성 권장
- [ ] DB 저장 통합 테스트 작성 권장

## 테스트 시나리오

### 시나리오 1: WebSocket 연결 및 구독
```python
import asyncio

async def test_websocket_connection():
    manager = PolygonWebSocketManager(api_key="your_key")

    # 연결
    connected = await manager.connect()
    assert connected == True

    # 구독
    subscribed = await manager.subscribe(["AAPL", "MSFT"])
    assert subscribed == True

    # 메시지 수신
    message = await manager.receive_message()
    assert message is not None

asyncio.run(test_websocket_connection())
```

### 시나리오 2: TimescaleDB 저장
```python
async def test_save_bar():
    bar = {
        "ticker": "AAPL",
        "open": 150.25,
        "high": 151.00,
        "low": 149.80,
        "close": 150.75,
        "volume": 1000000,
        "timestamp": datetime.now(timezone.utc)
    }

    result = await save_bar_to_db(bar)
    assert result == True

    # DB에서 확인
    async with async_session_maker() as session:
        stmt = select(Price).where(Price.asset.symbol == "AAPL")
        result = await session.execute(stmt)
        price = result.scalar_one_or_none()
        assert price is not None
        assert price.close == Decimal("150.75")
```

### 시나리오 3: 재연결 (지수 백오프)
```python
async def test_reconnect():
    manager = PolygonWebSocketManager(api_key="invalid_key", max_retries=3)

    # 첫 연결 실패 예상
    connected = await manager.connect()
    assert connected == False

    # 재연결 시도 (백오프 적용)
    reconnected = await manager.reconnect()
    # 3회 시도 후 실패
    assert reconnected == False
```

## 엣지 케이스 처리

| 상황 | 처리 방식 |
|------|----------|
| **WebSocket 인증 실패** | 에러 로그 + False 반환 |
| **Asset 미존재** | 경고 로그 + False 반환 (데이터 스킵) |
| **DB 저장 실패** | 에러 로그 + False 반환 |
| **WebSocket 연결 끊김** | reconnect() 메서드 (지수 백오프) |
| **메시지 수신 실패** | 에러 로그 + None 반환 |
| **구독 실패** | 에러 로그 + False 반환 |

## 파일 구조 준수

- [x] 500줄 제한: us_worker.py (466줄)
- [x] 함수 주석: 모든 함수에 Docstring 추가
- [x] 타입 힌트: 모든 함수 파라미터/반환 타입 명시
- [x] 에러 처리: try-except, 로깅 적용
- [x] 코드 스타일: 기존 프로젝트 컨벤션 유지

## Applied Best Practices

- `python.md`: Type Hints, async/await patterns
- `api-design.md`: REST API 설계 (Celery task)
- `database.md`: SQLAlchemy async session, TimescaleDB 최적화

## 의존성 추가

**requirements.txt**:
```diff
+ websockets==12.0
```

**설치 명령어**:
```bash
pip install websockets==12.0
```

## 환경 설정 필요

**.env 파일**:
```bash
# Polygon.io API Key
POLYGON_API_KEY=your_polygon_api_key_here
```

**획득 방법**:
1. https://polygon.io/ 회원가입
2. Dashboard에서 API Key 발급
3. .env 파일에 설정

## 검증 체크리스트

- [ ] validator 재검증 통과
- [ ] AC1 (WebSocket 연결) 실제 동작 확인
- [ ] AC5 (TimescaleDB 저장) 실제 동작 확인
- [ ] websockets 라이브러리 설치 완료
- [ ] POLYGON_API_KEY 환경 변수 설정 완료
- [ ] 기존 테스트 통과 확인
- [ ] 새 WebSocket 연결 테스트 작성
- [ ] DB 저장 통합 테스트 작성
