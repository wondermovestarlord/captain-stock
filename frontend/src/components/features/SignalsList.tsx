"use client";

/**
 * SignalsList 컴포넌트
 *
 * TOP 트레이딩 시그널 목록 표시
 */

import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { formatRelativeTime } from "@/lib/format";
import { cn } from "@/lib/utils";
import type { Signal, SignalType } from "@/types/dashboard";
import { TrendingDown, TrendingUp, Minus } from "lucide-react";

/**
 * SignalsList Props
 */
interface SignalsListProps {
  /** 시그널 목록 */
  signals: Signal[];
  /** 최대 표시 개수 */
  maxItems?: number;
  /** 추가 CSS 클래스 */
  className?: string;
}

/**
 * 시그널 타입별 뱃지 변형
 */
const SIGNAL_BADGE_VARIANTS: Record<SignalType, "default" | "destructive" | "secondary"> = {
  BUY: "default",
  SELL: "destructive",
  HOLD: "secondary",
};

/**
 * 시그널 타입별 텍스트
 */
const SIGNAL_TYPE_TEXT: Record<SignalType, string> = {
  BUY: "매수",
  SELL: "매도",
  HOLD: "관망",
};

/**
 * 시그널 타입별 아이콘
 *
 * @param type - 시그널 타입
 * @returns 아이콘 컴포넌트
 */
function SignalIcon({ type }: { type: SignalType }) {
  switch (type) {
    case "BUY":
      return <TrendingUp className="h-4 w-4 text-green-500" />;
    case "SELL":
      return <TrendingDown className="h-4 w-4 text-red-500" />;
    case "HOLD":
      return <Minus className="h-4 w-4 text-muted-foreground" />;
  }
}

/**
 * 시그널 강도 색상 클래스
 *
 * @param strength - 시그널 강도 (0-100)
 * @returns Tailwind CSS 클래스
 */
function getStrengthColorClass(strength: number): string {
  if (strength >= 80) return "text-green-500";
  if (strength >= 60) return "text-yellow-500";
  return "text-muted-foreground";
}

/**
 * 시그널 강도 바 너비
 *
 * @param strength - 시그널 강도 (0-100)
 * @returns 너비 퍼센트
 */
function getStrengthWidth(strength: number): string {
  return `${Math.min(Math.max(strength, 0), 100)}%`;
}

/**
 * 시그널 강도 바 색상
 *
 * @param strength - 시그널 강도 (0-100)
 * @returns Tailwind CSS 배경색 클래스
 */
function getStrengthBarColor(strength: number): string {
  if (strength >= 80) return "bg-green-500";
  if (strength >= 60) return "bg-yellow-500";
  return "bg-muted-foreground";
}

/**
 * TOP 시그널 목록 컴포넌트
 *
 * @param props - 컴포넌트 props
 * @returns JSX.Element
 *
 * @example
 * ```tsx
 * <SignalsList
 *   signals={[
 *     {
 *       id: "s1",
 *       symbol: "005930",
 *       name: "삼성전자",
 *       type: "BUY",
 *       strength: 85,
 *       reason: "3MA/5MA 골든크로스",
 *       createdAt: "2026-02-01T09:00:00Z",
 *     },
 *   ]}
 *   maxItems={3}
 * />
 * ```
 */
export function SignalsList({
  signals,
  maxItems = 3,
  className,
}: SignalsListProps) {
  /**
   * 강도 순으로 정렬 후 상위 N개 선택
   */
  const topSignals = [...signals]
    .sort((a, b) => b.strength - a.strength)
    .slice(0, maxItems);

  /**
   * 빈 상태 렌더링
   */
  if (topSignals.length === 0) {
    return (
      <Card className={cn("w-full", className)}>
        <CardHeader>
          <CardTitle className="text-sm font-medium">TOP 시그널</CardTitle>
        </CardHeader>
        <CardContent>
          <div
            className="flex items-center justify-center h-32 text-muted-foreground"
            data-testid="empty-signals"
          >
            활성 시그널이 없습니다
          </div>
        </CardContent>
      </Card>
    );
  }

  return (
    <Card className={cn("w-full", className)}>
      <CardHeader>
        <CardTitle className="text-sm font-medium">
          TOP {topSignals.length} 시그널
        </CardTitle>
      </CardHeader>
      <CardContent className="space-y-4">
        {topSignals.map((signal) => (
          <div
            key={signal.id}
            className="flex items-start gap-3 p-3 rounded-lg bg-muted/50"
            data-testid={`signal-${signal.id}`}
          >
            {/* 시그널 아이콘 */}
            <div className="flex-shrink-0 mt-1">
              <SignalIcon type={signal.type} />
            </div>

            {/* 시그널 정보 */}
            <div className="flex-1 min-w-0">
              {/* 종목명 및 타입 뱃지 */}
              <div className="flex items-center gap-2 flex-wrap">
                <span className="font-medium truncate">{signal.name}</span>
                <Badge
                  variant={SIGNAL_BADGE_VARIANTS[signal.type]}
                  className="text-xs"
                  data-testid={`signal-badge-${signal.id}`}
                >
                  {SIGNAL_TYPE_TEXT[signal.type]}
                </Badge>
              </div>

              {/* 종목 코드 */}
              <p className="text-xs text-muted-foreground mt-0.5">
                {signal.symbol}
              </p>

              {/* 시그널 이유 */}
              <p
                className="text-sm mt-1"
                data-testid={`signal-reason-${signal.id}`}
              >
                {signal.reason}
              </p>

              {/* 강도 바 */}
              <div className="flex items-center gap-2 mt-2">
                <div className="flex-1 h-1.5 bg-muted rounded-full overflow-hidden">
                  <div
                    className={cn("h-full rounded-full", getStrengthBarColor(signal.strength))}
                    style={{ width: getStrengthWidth(signal.strength) }}
                  />
                </div>
                <span
                  className={cn("text-xs font-medium", getStrengthColorClass(signal.strength))}
                  data-testid={`signal-strength-${signal.id}`}
                >
                  {signal.strength}%
                </span>
              </div>

              {/* 생성 시간 */}
              <p
                className="text-xs text-muted-foreground mt-1"
                data-testid={`signal-time-${signal.id}`}
              >
                {formatRelativeTime(signal.createdAt)}
              </p>
            </div>
          </div>
        ))}
      </CardContent>
    </Card>
  );
}

export default SignalsList;
