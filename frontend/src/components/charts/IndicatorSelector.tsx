"use client";

/**
 * IndicatorSelector 컴포넌트
 *
 * 기술적 지표 선택 UI
 */

import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import {
  Popover,
  PopoverContent,
  PopoverTrigger,
} from "@/components/ui/popover";
import { cn } from "@/lib/utils";
import type { IndicatorType } from "@/types/chart";
import { INDICATOR_OPTIONS } from "@/types/chart";
import { Settings2, Check } from "lucide-react";

/**
 * IndicatorSelector Props
 */
interface IndicatorSelectorProps {
  /** 활성화된 지표 목록 */
  value: IndicatorType[];
  /** 지표 변경 핸들러 */
  onChange: (indicators: IndicatorType[]) => void;
  /** 추가 CSS 클래스 */
  className?: string;
}

/**
 * 지표 색상 맵
 */
const INDICATOR_COLORS: Record<IndicatorType, string> = {
  MA: "bg-blue-500",
  EMA: "bg-cyan-500",
  MACD: "bg-purple-500",
  RSI: "bg-yellow-500",
  BB: "bg-pink-500",
};

/**
 * 지표 선택 컴포넌트
 *
 * @param props - 컴포넌트 props
 * @returns JSX.Element
 *
 * @example
 * ```tsx
 * <IndicatorSelector
 *   value={["MA", "RSI"]}
 *   onChange={(indicators) => setIndicators(indicators)}
 * />
 * ```
 */
export function IndicatorSelector({
  value,
  onChange,
  className,
}: IndicatorSelectorProps) {
  /**
   * 지표 토글 핸들러
   */
  const toggleIndicator = (indicator: IndicatorType) => {
    if (value.includes(indicator)) {
      onChange(value.filter((i) => i !== indicator));
    } else {
      onChange([...value, indicator]);
    }
  };

  return (
    <div className={cn("flex items-center gap-2", className)}>
      {/* 활성화된 지표 뱃지 */}
      <div className="flex flex-wrap gap-1">
        {value.map((indicator) => (
          <Badge
            key={indicator}
            variant="secondary"
            className={cn(
              "text-xs cursor-pointer hover:bg-destructive/20",
              INDICATOR_COLORS[indicator]
            )}
            onClick={() => toggleIndicator(indicator)}
            data-testid={`active-indicator-${indicator}`}
          >
            {indicator}
            <span className="ml-1 text-[10px]">×</span>
          </Badge>
        ))}
      </div>

      {/* 지표 선택 팝오버 */}
      <Popover>
        <PopoverTrigger asChild>
          <Button
            variant="outline"
            size="sm"
            className="h-7 px-2"
            data-testid="indicator-selector-trigger"
          >
            <Settings2 className="h-4 w-4 mr-1" />
            지표
          </Button>
        </PopoverTrigger>
        <PopoverContent className="w-64 p-2" align="end">
          <div className="space-y-1">
            {INDICATOR_OPTIONS.map((option) => {
              const isActive = value.includes(option.value);
              return (
                <button
                  key={option.value}
                  onClick={() => toggleIndicator(option.value)}
                  className={cn(
                    "flex items-center justify-between w-full px-3 py-2 rounded-md text-sm transition-colors",
                    isActive
                      ? "bg-primary/10 text-primary"
                      : "hover:bg-muted"
                  )}
                  data-testid={`indicator-option-${option.value}`}
                >
                  <div className="flex items-center gap-2">
                    <div
                      className={cn(
                        "w-2 h-2 rounded-full",
                        INDICATOR_COLORS[option.value]
                      )}
                    />
                    <div className="text-left">
                      <p className="font-medium">{option.label}</p>
                      <p className="text-xs text-muted-foreground">
                        {option.description}
                      </p>
                    </div>
                  </div>
                  {isActive && <Check className="h-4 w-4" />}
                </button>
              );
            })}
          </div>
        </PopoverContent>
      </Popover>
    </div>
  );
}

export default IndicatorSelector;
