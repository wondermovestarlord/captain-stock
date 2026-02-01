"use client";

/**
 * SearchBar 컴포넌트
 *
 * 자동완성 기능이 있는 종목 검색 바
 */

import { useState, useCallback, useEffect, useRef } from "react";
import {
  Command,
  CommandEmpty,
  CommandGroup,
  CommandInput,
  CommandItem,
  CommandList,
} from "@/components/ui/command";
import { cn } from "@/lib/utils";
import type { SearchResult, MarketType } from "@/types/market";
import { Search } from "lucide-react";

/**
 * SearchBar Props
 */
interface SearchBarProps {
  /** 검색어 변경 핸들러 */
  onSearch: (query: string) => void;
  /** 종목 선택 핸들러 */
  onSelect?: (result: SearchResult) => void;
  /** 자동완성 결과 */
  suggestions?: SearchResult[];
  /** 플레이스홀더 텍스트 */
  placeholder?: string;
  /** 추가 CSS 클래스 */
  className?: string;
  /** 로딩 상태 */
  isLoading?: boolean;
}

/**
 * 시장 배지 색상
 */
const MARKET_COLORS: Record<MarketType, string> = {
  KRX: "bg-blue-500/10 text-blue-500",
  NYSE: "bg-green-500/10 text-green-500",
  CRYPTO: "bg-orange-500/10 text-orange-500",
};

/**
 * 종목 검색 바 컴포넌트
 *
 * @param props - 컴포넌트 props
 * @returns JSX.Element
 *
 * @example
 * ```tsx
 * <SearchBar
 *   onSearch={(query) => console.log(query)}
 *   onSelect={(result) => console.log(result)}
 *   suggestions={[{ symbol: "005930", name: "삼성전자", market: "KRX", matchType: "symbol" }]}
 * />
 * ```
 */
export function SearchBar({
  onSearch,
  onSelect,
  suggestions = [],
  placeholder = "종목 코드 또는 종목명 검색...",
  className,
  isLoading = false,
}: SearchBarProps) {
  const [open, setOpen] = useState(false);
  const [value, setValue] = useState("");
  const inputRef = useRef<HTMLInputElement>(null);

  /**
   * 검색어 변경 핸들러
   */
  const handleValueChange = useCallback(
    (newValue: string) => {
      setValue(newValue);
      onSearch(newValue);
      setOpen(newValue.length > 0);
    },
    [onSearch]
  );

  /**
   * 종목 선택 핸들러
   */
  const handleSelect = useCallback(
    (result: SearchResult) => {
      setValue(result.symbol);
      setOpen(false);
      onSelect?.(result);
    },
    [onSelect]
  );

  /**
   * 외부 클릭 시 닫기
   */
  useEffect(() => {
    const handleClickOutside = (e: MouseEvent) => {
      if (inputRef.current && !inputRef.current.contains(e.target as Node)) {
        setOpen(false);
      }
    };

    document.addEventListener("mousedown", handleClickOutside);
    return () => document.removeEventListener("mousedown", handleClickOutside);
  }, []);

  return (
    <div className={cn("relative w-full max-w-md", className)} ref={inputRef}>
      <Command className="rounded-lg border shadow-sm" shouldFilter={false}>
        <div className="flex items-center border-b px-3">
          <Search className="mr-2 h-4 w-4 shrink-0 opacity-50" />
          <CommandInput
            placeholder={placeholder}
            value={value}
            onValueChange={handleValueChange}
            className="flex h-10 w-full bg-transparent py-3 text-sm outline-none placeholder:text-muted-foreground disabled:cursor-not-allowed disabled:opacity-50"
            data-testid="search-input"
          />
        </div>

        {open && (
          <CommandList className="absolute top-full left-0 right-0 z-50 mt-1 max-h-64 overflow-auto rounded-md border bg-popover shadow-lg">
            {isLoading ? (
              <div className="py-6 text-center text-sm text-muted-foreground">
                검색 중...
              </div>
            ) : suggestions.length === 0 ? (
              <CommandEmpty>검색 결과가 없습니다</CommandEmpty>
            ) : (
              <CommandGroup>
                {suggestions.map((result) => (
                  <CommandItem
                    key={`${result.market}-${result.symbol}`}
                    value={result.symbol}
                    onSelect={() => handleSelect(result)}
                    className="flex items-center justify-between cursor-pointer"
                    data-testid={`search-result-${result.symbol}`}
                  >
                    <div className="flex items-center gap-2">
                      {/* 시장 배지 */}
                      <span
                        className={cn(
                          "px-1.5 py-0.5 text-xs font-medium rounded",
                          MARKET_COLORS[result.market]
                        )}
                      >
                        {result.market}
                      </span>
                      {/* 종목 코드 */}
                      <span className="font-medium">{result.symbol}</span>
                    </div>
                    {/* 종목명 */}
                    <span className="text-sm text-muted-foreground truncate max-w-[150px]">
                      {result.name}
                    </span>
                  </CommandItem>
                ))}
              </CommandGroup>
            )}
          </CommandList>
        )}
      </Command>
    </div>
  );
}

export default SearchBar;
