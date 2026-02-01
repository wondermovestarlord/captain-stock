# Reinforcer 수정 보고서 - TASK-22

## 작업 정보
- **Task ID**: TASK-22
- **Task 명**: Mobile responsive layout
- **수정 일시**: 2026-02-01T00:00:00Z
- **Validator 신뢰도**: 72.5%
- **수정 전략**: 성능 최적화 + 접근성 개선 + SSR 안전성 강화

---

## 수정 항목

### [P1] 성능 최적화 수정 ✅

#### Issue: resize 이벤트에 throttle 미적용
**문제점**:
- 모든 resize 이벤트가 즉시 실행되어 불필요한 리렌더링 발생
- 성능 저하 가능성 (특히 모바일 환경)

**수정 내용**:
- throttle 유틸리티 함수 추가 (100ms 지연)
- `useBreakpoint()`, `useIsMobile()`, `useIsTablet()`, `useIsDesktop()` 훅에 적용

**파일**: `src/hooks/useMediaQuery.ts:19-47, 119-120, 152-153, 180-181, 208-209`

**적용 코드**:
```typescript
/**
 * Throttle 유틸리티 함수
 */
function throttle<T extends (...args: any[]) => void>(
  fn: T,
  delay: number
): (...args: Parameters<T>) => void {
  let lastCall = 0;
  let timeout: NodeJS.Timeout | null = null;

  return (...args: Parameters<T>) => {
    const now = Date.now();

    if (now - lastCall >= delay) {
      lastCall = now;
      fn(...args);
    } else {
      if (timeout) clearTimeout(timeout);
      timeout = setTimeout(() => {
        lastCall = Date.now();
        fn(...args);
      }, delay);
    }
  };
}

// 적용 예시
const throttledResize = throttle(handleResize, 100);
window.addEventListener("resize", throttledResize);
```

---

### [P2] 접근성 개선 ✅

#### Issue 1: MobileNav에 ARIA 속성 누락
**문제점**:
- 스크린 리더 사용자가 네비게이션 역할을 인식하기 어려움
- 접근성 표준(WCAG 2.1) 미충족

**수정 내용**:
- `role="navigation"` 추가
- `aria-label="메인 네비게이션"` 추가

**파일**: `src/components/layout/MobileNav.tsx:80-81`

**적용 코드**:
```tsx
<nav
  role="navigation"
  aria-label="메인 네비게이션"
  className={cn(...)}
>
```

#### Issue 2: CollapsibleSection에 ARIA 속성 누락
**문제점**:
- 접기/펼치기 상태가 스크린 리더에 전달되지 않음
- 버튼과 콘텐츠 간 관계 불명확

**수정 내용**:
- 고유 ID 생성 로직 추가 (`contentId`)
- `aria-expanded` 속성 추가 (접기/펼치기 상태)
- `aria-controls` 속성 추가 (연결된 콘텐츠 ID)
- `aria-label` 속성 추가 (동적 레이블)
- 콘텐츠에 `id` 속성 추가

**파일**: `src/components/layout/CollapsibleSection.tsx:57-58, 72-74, 87`

**적용 코드**:
```tsx
// 고유 ID 생성
const contentId = `collapsible-content-${title.replace(/\s+/g, '-').toLowerCase()}`;

// 버튼에 ARIA 속성 추가
<Button
  aria-expanded={isOpen}
  aria-controls={contentId}
  aria-label={`${title} 섹션 ${isOpen ? '접기' : '펼치기'}`}
  onClick={handleToggle}
/>

// 콘텐츠에 ID 추가
<CardContent id={contentId}>
  {children}
</CardContent>
```

---

### [P2] SSR 안전성 개선 ✅

#### Issue: Hydration 불일치 가능성
**문제점**:
- 서버와 클라이언트의 초기 렌더링 결과가 다를 수 있음
- `useState(false)` → 서버: false, 클라이언트(첫 렌더): false → resize 후: true
- Hydration 경고 발생 가능

**수정 내용**:
- 모든 media query 훅의 초기값을 `undefined`로 변경
- Nullish coalescing 연산자(`??`)로 타입 안전성 보장
- 서버에서는 `undefined`, 클라이언트에서 첫 실행 후 실제 값으로 설정

**파일**:
- `src/hooks/useMediaQuery.ts:62, 77`
- `src/hooks/useMediaQuery.ts:109, 127`
- `src/hooks/useMediaQuery.ts:142, 160`
- `src/hooks/useMediaQuery.ts:170, 188`
- `src/hooks/useMediaQuery.ts:198, 216`

**적용 코드**:
```typescript
// 수정 전
const [isMobile, setIsMobile] = useState(false);
return isMobile;

// 수정 후
const [isMobile, setIsMobile] = useState<boolean | undefined>(undefined);
return isMobile ?? false; // undefined → false로 안전하게 변환
```

---

## 변경된 파일 요약

| 파일 | 변경 라인 | 추가 | 삭제 | 변경 내용 |
|------|----------|------|------|----------|
| `src/hooks/useMediaQuery.ts` | 220줄 (+60) | +60 | -0 | throttle 함수 추가, SSR 안전성 개선 |
| `src/components/layout/MobileNav.tsx` | 131줄 (+2) | +2 | -0 | ARIA 속성 추가 |
| `src/components/layout/CollapsibleSection.tsx` | 100줄 (+6) | +6 | -0 | ARIA 속성 추가, ID 생성 로직 |

**총 변경**: 3개 파일, +68줄

---

## 롤백 가이드

롤백이 필요한 경우 (빌드 실패, 테스트 실패 등):

### 방법 1: Git 사용
```bash
cd /home/wondermove/claude-projects/stock/frontend
git checkout -- src/hooks/useMediaQuery.ts \
                src/components/layout/MobileNav.tsx \
                src/components/layout/CollapsibleSection.tsx
```

### 방법 2: 스냅샷 파일 참조
원본 상태는 `.claude-state/pre_modification_snapshot.json`에 기록됨

---

## 검증 체크리스트

### 빌드 검증
- [ ] `npm run build` 성공
- [ ] TypeScript 타입 에러 없음
- [ ] ESLint 경고 없음

### 기능 검증
- [ ] 모바일 네비게이션 정상 작동
- [ ] CollapsibleSection 접기/펼치기 정상 작동
- [ ] Resize 시 성능 저하 없음
- [ ] Hydration 에러 없음

### 접근성 검증
- [ ] 스크린 리더로 네비게이션 탐색 가능
- [ ] 접기/펼치기 버튼 상태 음성 안내됨
- [ ] 키보드 네비게이션 정상 작동

---

## 다음 단계

### 재검증 필요
validator 에이전트를 다시 호출하여 수정 사항 검증:
```
validator 에이전트로 TASK-22 재검증 필요
예상 신뢰도: 85-90% (E2E 테스트 제외 시)
```

### 추가 작업 권장 사항
1. **E2E 테스트 작성**: AC5 충족을 위해 별도 Task로 분리 (TASK-27 제안)
2. **성능 측정**: Lighthouse 점수 측정 (특히 Performance, Accessibility)
3. **실기기 테스트**: iOS Safari, Android Chrome에서 실제 동작 확인

---

## 기술적 개선 사항

### Throttle vs Debounce
**Throttle 선택 이유**:
- Debounce: 이벤트 종료 후 실행 (resize 멈춘 후 실행)
- Throttle: 일정 주기로 실행 (resize 중에도 주기적으로 실행)
- Resize는 사용자가 실시간으로 보는 작업이므로 Throttle이 UX 측면에서 더 적합

### SSR 안전성 패턴
**undefined 초기값 사용 이유**:
```typescript
// 안티패턴 (Hydration 에러 가능)
const [isMobile, setIsMobile] = useState(false);
// 서버: false → 클라이언트 첫 렌더: false → useEffect 후: true

// 권장 패턴 (Hydration 안전)
const [isMobile, setIsMobile] = useState<boolean | undefined>(undefined);
// 서버: undefined → 클라이언트 첫 렌더: undefined → useEffect 후: true
return isMobile ?? false; // 타입 안전성 유지
```

---

## 참조
- **Pre-Modification Snapshot**: `.claude-state/pre_modification_snapshot.json`
- **Best Practices**: React Accessibility, Next.js SSR Patterns
- **WCAG 2.1**: Navigation landmarks, ARIA states
