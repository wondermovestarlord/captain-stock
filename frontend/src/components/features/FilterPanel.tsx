"use client";

/**
 * FilterPanel 컴포넌트
 *
 * 거래 내역 필터링 패널
 */

import { useCallback } from "react";
import { Card, CardContent } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Label } from "@/components/ui/label";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import { DateRangePicker } from "@/components/ui/date-picker";
import { cn } from "@/lib/utils";
import {
  type TransactionFilter,
  type TransactionType,
  type AssetType,
  type TransactionStatus,
  TRANSACTION_TYPE_LABELS,
  TRANSACTION_STATUS_LABELS,
  ASSET_TYPE_LABELS,
} from "@/types/transaction";
import { X, RotateCcw } from "lucide-react";

/**
 * FilterPanel Props
 */
interface FilterPanelProps {
  /** 현재 필터 */
  filter: TransactionFilter;
  /** 필터 변경 핸들러 */
  onFilterChange: (filter: TransactionFilter) => void;
  /** 추가 클래스 */
  className?: string;
}

/**
 * FilterPanel 컴포넌트
 *
 * @param props - 컴포넌트 props
 * @returns JSX.Element
 */
export function FilterPanel({
  filter,
  onFilterChange,
  className,
}: FilterPanelProps) {
  /**
   * 필터 초기화
   */
  const handleReset = useCallback(() => {
    onFilterChange({});
  }, [onFilterChange]);

  /**
   * 시작일 변경
   */
  const handleStartDateChange = useCallback(
    (date: Date | undefined) => {
      onFilterChange({ ...filter, startDate: date });
    },
    [filter, onFilterChange]
  );

  /**
   * 종료일 변경
   */
  const handleEndDateChange = useCallback(
    (date: Date | undefined) => {
      onFilterChange({ ...filter, endDate: date });
    },
    [filter, onFilterChange]
  );

  /**
   * 거래 유형 변경
   */
  const handleTypeChange = useCallback(
    (value: string) => {
      const type = value === "ALL" ? undefined : (value as TransactionType);
      onFilterChange({ ...filter, type });
    },
    [filter, onFilterChange]
  );

  /**
   * 자산 유형 변경
   */
  const handleAssetTypeChange = useCallback(
    (value: string) => {
      const assetType = value === "ALL" ? undefined : (value as AssetType);
      onFilterChange({ ...filter, assetType });
    },
    [filter, onFilterChange]
  );

  /**
   * 상태 변경
   */
  const handleStatusChange = useCallback(
    (value: string) => {
      const status = value === "ALL" ? undefined : (value as TransactionStatus);
      onFilterChange({ ...filter, status });
    },
    [filter, onFilterChange]
  );

  /**
   * 활성 필터 개수
   */
  const activeFilterCount = [
    filter.startDate,
    filter.endDate,
    filter.type,
    filter.assetType,
    filter.status,
  ].filter(Boolean).length;

  return (
    <Card className={cn("", className)} data-testid="filter-panel">
      <CardContent className="py-4">
        <div className="flex flex-wrap items-end gap-4">
          {/* 날짜 범위 */}
          <div className="space-y-1.5">
            <Label className="text-xs text-muted-foreground">기간</Label>
            <DateRangePicker
              startDate={filter.startDate}
              endDate={filter.endDate}
              onStartDateChange={handleStartDateChange}
              onEndDateChange={handleEndDateChange}
            />
          </div>

          {/* 거래 유형 */}
          <div className="space-y-1.5">
            <Label className="text-xs text-muted-foreground">거래유형</Label>
            <Select
              value={filter.type || "ALL"}
              onValueChange={handleTypeChange}
            >
              <SelectTrigger className="w-[120px]" data-testid="type-select">
                <SelectValue placeholder="전체" />
              </SelectTrigger>
              <SelectContent>
                <SelectItem value="ALL">전체</SelectItem>
                {Object.entries(TRANSACTION_TYPE_LABELS).map(([value, label]) => (
                  <SelectItem key={value} value={value}>
                    {label}
                  </SelectItem>
                ))}
              </SelectContent>
            </Select>
          </div>

          {/* 자산 유형 */}
          <div className="space-y-1.5">
            <Label className="text-xs text-muted-foreground">자산유형</Label>
            <Select
              value={filter.assetType || "ALL"}
              onValueChange={handleAssetTypeChange}
            >
              <SelectTrigger className="w-[120px]" data-testid="asset-type-select">
                <SelectValue placeholder="전체" />
              </SelectTrigger>
              <SelectContent>
                <SelectItem value="ALL">전체</SelectItem>
                {Object.entries(ASSET_TYPE_LABELS).map(([value, label]) => (
                  <SelectItem key={value} value={value}>
                    {label}
                  </SelectItem>
                ))}
              </SelectContent>
            </Select>
          </div>

          {/* 상태 */}
          <div className="space-y-1.5">
            <Label className="text-xs text-muted-foreground">상태</Label>
            <Select
              value={filter.status || "ALL"}
              onValueChange={handleStatusChange}
            >
              <SelectTrigger className="w-[100px]" data-testid="status-select">
                <SelectValue placeholder="전체" />
              </SelectTrigger>
              <SelectContent>
                <SelectItem value="ALL">전체</SelectItem>
                {Object.entries(TRANSACTION_STATUS_LABELS).map(([value, label]) => (
                  <SelectItem key={value} value={value}>
                    {label}
                  </SelectItem>
                ))}
              </SelectContent>
            </Select>
          </div>

          {/* 초기화 버튼 */}
          {activeFilterCount > 0 && (
            <Button
              variant="ghost"
              size="sm"
              onClick={handleReset}
              className="h-9"
              data-testid="reset-filter-btn"
            >
              <RotateCcw className="mr-1 h-4 w-4" />
              초기화
              {activeFilterCount > 0 && (
                <span className="ml-1 rounded-full bg-primary px-1.5 py-0.5 text-xs text-primary-foreground">
                  {activeFilterCount}
                </span>
              )}
            </Button>
          )}
        </div>
      </CardContent>
    </Card>
  );
}

export default FilterPanel;
