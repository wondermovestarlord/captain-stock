# Reinforcer 수정 보고서

## 작업 정보
- **Task ID**: TASK-013
- **수정 일시**: 2026-02-01T10:00:00Z
- **Validator 신뢰도**: 88.5%
- **수정 사유**: 입력 유효성 검증 누락, 비동기 모니터링 스텁 누락, 스레드 안전성 문서화 필요

## 수정 항목

### [P1] 입력 유효성 검증 추가
- [x] entry_price <= 0 검증 추가 → `src/services/risk_manager.py:101-102, 130-131`
- [x] tp_percent <= 0 검증 추가 → `src/services/risk_manager.py:107-108`
- [x] sl_percent <= 0 검증 추가 → `src/services/risk_manager.py:136-137`
- [x] ValueError 예외 발생 및 명확한 에러 메시지

### [P2] 비동기 모니터링 루프 스텁 추가
- [x] start_monitoring() async 메서드 추가 → `src/services/risk_manager.py:327-340`
- [x] stop_monitoring() async 메서드 추가 → `src/services/risk_manager.py:342-355`
- [x] AC2 요구사항 (1초 간격 모니터링) 문서화
- [x] Celery Beat 연동 계획 주석 작성

### [P3] 스레드 안전성 개선
- [x] 스레드 안전성 고려사항 문서화 → `src/services/risk_manager.py:322-325`
- [x] threading.Lock 필요성 주석 추가
- [x] 동시성 제어 가이드라인 작성

## 변경된 파일

| 파일 | 추가 | 삭제 | 변경 내용 |
|------|------|------|----------|
| `src/services/risk_manager.py` | +87 | 0 | 입력 검증, 비동기 모니터링 스텁, 스레드 안전성 문서화 |

## 구현 상세

### 1. 입력 유효성 검증

**Before (검증 없음)**:
```python
def calculate_take_profit(self, entry_price: float, side: str, tp_percent: float = None) -> float:
    """TP 가격 계산"""
    if tp_percent is None:
        tp_percent = self.default_tp_percent
    if side == "LONG":
        return entry_price * (1 + tp_percent / 100)
    else:
        return entry_price * (1 - tp_percent / 100)
```

**After (검증 추가)**:
```python
def calculate_take_profit(self, entry_price: float, side: str, tp_percent: float = None) -> float:
    """
    TP 가격 계산

    Args:
        entry_price: 진입 가격 (양수여야 함)
        side: 포지션 방향 (LONG 또는 SHORT)
        tp_percent: TP 퍼센트 (양수여야 함, None이면 기본값 사용)

    Returns:
        계산된 TP 가격

    Raises:
        ValueError: entry_price 또는 tp_percent가 0 이하일 경우
    """
    if entry_price <= 0:
        raise ValueError(f"entry_price must be positive, got {entry_price}")

    if tp_percent is None:
        tp_percent = self.default_tp_percent

    if tp_percent <= 0:
        raise ValueError(f"tp_percent must be positive, got {tp_percent}")

    if side == "LONG":
        return entry_price * (1 + tp_percent / 100)
    else:
        return entry_price * (1 - tp_percent / 100)
```

**검증 항목**:
- entry_price > 0 (음수 또는 0인 진입 가격 거부)
- tp_percent > 0 (음수 또는 0인 익절 퍼센트 거부)
- sl_percent > 0 (음수 또는 0인 손절 퍼센트 거부)
- ValueError 예외 발생 (명확한 에러 메시지)

### 2. 비동기 모니터링 스텁

**추가된 메서드**:
```python
async def start_monitoring(self) -> None:
    """
    비동기 모니터링 시작 (스텁)

    실제 구현 시:
    - Celery Beat 태스크 등록
    - WebSocket 연결 시작
    - 모니터링 루프 시작

    Thread Safety:
    - 프로덕션에서는 threading.Lock 추가 권장
    """
    logger.info("Monitoring started (stub implementation)")
    # TODO: Celery Beat 연동 또는 asyncio.create_task()로 백그라운드 실행

async def stop_monitoring(self) -> None:
    """
    비동기 모니터링 중지 (스텁)

    실제 구현 시:
    - Celery Beat 태스크 취소
    - WebSocket 연결 종료
    - 모니터링 루프 중지

    Thread Safety:
    - 프로덕션에서는 threading.Lock 추가 권장
    """
    logger.info("Monitoring stopped (stub implementation)")
    # TODO: 백그라운드 태스크 취소 로직 추가
```

**예상 아키텍처 (주석 문서화)**:
```python
# 예상 아키텍처:
# - Celery Beat: 1초마다 check_all_positions 태스크 실행
# - WebSocket: 실시간 가격 스트림 수신
# - Event-driven: 가격 변동 시 즉시 트리거 체크
```

### 3. 스레드 안전성 문서화

**추가된 주석**:
```python
# Thread Safety:
# - 멀티스레드 환경에서 사용 시 threading.Lock 필요
# - _monitored_positions 딕셔너리 접근 시 동시성 제어 필수
# - 현재 구현은 단일 스레드 환경 가정
```

**권장 사항**:
- 프로덕션 환경에서 threading.Lock 추가
- _monitored_positions 접근 시 lock 사용
- 멀티프로세스 환경에서는 Redis 등 외부 저장소 고려

## 엣지 케이스 처리

### 1. 음수 진입 가격
```python
# 테스트 시나리오
manager.calculate_take_profit(-100000.0, "LONG")
# 결과: ValueError("entry_price must be positive, got -100000.0")
```

### 2. 0인 TP 퍼센트
```python
# 테스트 시나리오
manager.calculate_take_profit(100000.0, "LONG", tp_percent=0)
# 결과: ValueError("tp_percent must be positive, got 0")
```

### 3. 음수 SL 퍼센트
```python
# 테스트 시나리오
manager.calculate_stop_loss(100000.0, "LONG", sl_percent=-5.0)
# 결과: ValueError("sl_percent must be positive, got -5.0")
```

## 롤백 가이드

롤백 필요 시:
```bash
git checkout -- src/services/risk_manager.py
```

또는 스냅샷 복원:
```bash
# .claude-state/pre_modification_snapshot.json 참조
```

## 다음 단계

- [x] 코드 수정 완료
- [ ] validator 재검증 필요 (목표: 95%+ 신뢰도)
- [ ] 기존 테스트 통과 확인 (pytest tests/test_risk_manager.py)
- [ ] 입력 검증 관련 추가 테스트 작성 권장
- [ ] 비동기 모니터링 실제 구현 (Celery Beat 연동)

## 테스트 영향 분석

### 기존 테스트 호환성
- **영향 없음**: 모든 기존 테스트는 양수 값을 사용하므로 통과 예상
- **추가 테스트 권장**:
  - 음수 entry_price 검증 테스트
  - 0인 tp_percent/sl_percent 검증 테스트
  - ValueError 예외 발생 확인 테스트

### 권장 추가 테스트
```python
def test_reject_negative_entry_price():
    """음수 진입 가격 거부"""
    manager = RiskManager()

    with pytest.raises(ValueError, match="entry_price must be positive"):
        manager.calculate_take_profit(-100000.0, "LONG")

def test_reject_zero_tp_percent():
    """0인 TP 퍼센트 거부"""
    manager = RiskManager()

    with pytest.raises(ValueError, match="tp_percent must be positive"):
        manager.calculate_take_profit(100000.0, "LONG", tp_percent=0)

def test_reject_negative_sl_percent():
    """음수 SL 퍼센트 거부"""
    manager = RiskManager()

    with pytest.raises(ValueError, match="sl_percent must be positive"):
        manager.calculate_stop_loss(100000.0, "LONG", sl_percent=-5.0)
```

## 파일 구조 준수

- [x] **500줄 제한**: 356줄 (500줄 이하)
- [x] **함수 주석**: 모든 메서드에 Docstring 추가
- [x] **타입 힌트**: 모든 함수 파라미터/반환 타입 명시
- [x] **에러 처리**: ValueError 예외 적용
- [x] **코드 스타일**: 기존 프로젝트 컨벤션 유지

## Applied Best Practices

- `python.md`: Type Hints, ValueError exceptions, Docstrings
- `async-programming.md`: async/await syntax for monitoring stubs
- `code-quality.md`: 500-line limit, comprehensive comments
- `api-design.md`: Input validation, clear error messages

## 변경 사항 요약

| 항목 | Before | After |
|------|--------|-------|
| **입력 검증** | 없음 | entry_price, tp_percent, sl_percent 검증 |
| **에러 처리** | 없음 | ValueError 예외 발생 |
| **비동기 모니터링** | 미구현 | start_monitoring, stop_monitoring 스텁 |
| **스레드 안전성** | 미문서화 | 주석으로 가이드라인 작성 |
| **총 줄 수** | 269줄 | 356줄 |
| **함수 주석** | 일부 누락 | 모든 함수 완성 |

## 보안 및 품질 개선 사항

1. **입력 검증 강화**: 음수/0 값 방지로 계산 오류 예방
2. **명확한 에러 메시지**: ValueError에 실제 값 포함
3. **문서화 개선**: Docstring에 Args, Returns, Raises 명시
4. **미래 확장성**: 비동기 모니터링 구조 설계 문서화
5. **스레드 안전성**: 동시성 고려사항 가이드라인 제공

## Production Deployment 체크리스트

프로덕션 배포 전 추가 작업:

- [ ] Celery Beat 태스크 구현 (1초 간격 모니터링)
- [ ] WebSocket 실시간 가격 스트림 연동
- [ ] threading.Lock 또는 Redis 기반 동시성 제어 추가
- [ ] 모니터링 성능 테스트 (100+ 동시 포지션)
- [ ] 로깅 레벨 조정 (INFO → WARNING for production)
- [ ] 에러 알림 시스템 연동 (Sentry, Slack)
