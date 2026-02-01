"use client";

/**
 * MarketTabs 컴포넌트
 *
 * KRX/NYSE/CRYPTO 시장 탭 선택 UI
 */

import { Tabs, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { cn } from "@/lib/utils";
import type { MarketType } from "@/types/market";

/**
 * MarketTabs Props
 */
interface MarketTabsProps {
  /** 현재 선택된 시장 */
  value: MarketType;
  /** 시장 변경 핸들러 */
  onChange: (market: MarketType) => void;
  /** 추가 CSS 클래스 */
  className?: string;
}

/**
 * 시장 탭 정보
 */
const MARKET_TABS: Array<{ value: MarketType; label: string; description: string }> = [
  { value: "KRX", label: "국내주식", description: "한국거래소" },
  { value: "NYSE", label: "미국주식", description: "NYSE/NASDAQ" },
  { value: "CRYPTO", label: "암호화폐", description: "Bitcoin/Altcoin" },
];

/**
 * 시장 탭 컴포넌트
 *
 * @param props - 컴포넌트 props
 * @returns JSX.Element
 *
 * @example
 * ```tsx
 * <MarketTabs
 *   value="KRX"
 *   onChange={(market) => console.log(market)}
 * />
 * ```
 */
export function MarketTabs({ value, onChange, className }: MarketTabsProps) {
  return (
    <Tabs
      value={value}
      onValueChange={(v) => onChange(v as MarketType)}
      className={cn("w-full", className)}
    >
      <TabsList className="grid w-full grid-cols-3" data-testid="market-tabs">
        {MARKET_TABS.map((tab) => (
          <TabsTrigger
            key={tab.value}
            value={tab.value}
            className="flex flex-col gap-0.5"
            data-testid={`market-tab-${tab.value}`}
          >
            <span className="font-medium">{tab.label}</span>
            <span className="text-xs text-muted-foreground hidden sm:inline">
              {tab.description}
            </span>
          </TabsTrigger>
        ))}
      </TabsList>
    </Tabs>
  );
}

export default MarketTabs;
