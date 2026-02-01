"use client";

/**
 * TimeframeSelector 컴포넌트
 *
 * 차트 시간프레임 선택 UI
 */

import { Button } from "@/components/ui/button";
import { cn } from "@/lib/utils";
import type { Timeframe } from "@/types/chart";
import { TIMEFRAME_OPTIONS } from "@/types/chart";

/**
 * TimeframeSelector Props
 */
interface TimeframeSelectorProps {
  /** 현재 선택된 시간프레임 */
  value: Timeframe;
  /** 시간프레임 변경 핸들러 */
  onChange: (timeframe: Timeframe) => void;
  /** 추가 CSS 클래스 */
  className?: string;
}

/**
 * 시간프레임 선택 컴포넌트
 *
 * @param props - 컴포넌트 props
 * @returns JSX.Element
 *
 * @example
 * ```tsx
 * <TimeframeSelector
 *   value="1h"
 *   onChange={(tf) => setTimeframe(tf)}
 * />
 * ```
 */
export function TimeframeSelector({
  value,
  onChange,
  className,
}: TimeframeSelectorProps) {
  return (
    <div
      className={cn("flex flex-wrap gap-1", className)}
      data-testid="timeframe-selector"
    >
      {TIMEFRAME_OPTIONS.map((option) => (
        <Button
          key={option.value}
          variant={value === option.value ? "default" : "ghost"}
          size="sm"
          onClick={() => onChange(option.value)}
          className={cn(
            "h-7 px-2 text-xs",
            value === option.value && "pointer-events-none"
          )}
          data-testid={`timeframe-${option.value}`}
        >
          {option.label}
        </Button>
      ))}
    </div>
  );
}

export default TimeframeSelector;
