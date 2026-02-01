"use client";

/**
 * DatePicker 컴포넌트
 *
 * Popover + Calendar 기반 날짜 선택기
 */

import * as React from "react";
import { format } from "date-fns";
import { ko } from "date-fns/locale";
import { CalendarIcon } from "lucide-react";
import { cn } from "@/lib/utils";
import { Button } from "@/components/ui/button";
import { Calendar } from "@/components/ui/calendar";
import {
  Popover,
  PopoverContent,
  PopoverTrigger,
} from "@/components/ui/popover";

/**
 * DatePicker Props
 */
interface DatePickerProps {
  /** 선택된 날짜 */
  date?: Date;
  /** 날짜 변경 핸들러 */
  onDateChange?: (date: Date | undefined) => void;
  /** 플레이스홀더 */
  placeholder?: string;
  /** 비활성화 여부 */
  disabled?: boolean;
  /** 추가 클래스 */
  className?: string;
}

/**
 * DatePicker 컴포넌트
 *
 * @param props - 컴포넌트 props
 * @returns JSX.Element
 */
export function DatePicker({
  date,
  onDateChange,
  placeholder = "날짜 선택",
  disabled = false,
  className,
}: DatePickerProps) {
  return (
    <Popover>
      <PopoverTrigger asChild>
        <Button
          variant="outline"
          className={cn(
            "w-[200px] justify-start text-left font-normal",
            !date && "text-muted-foreground",
            className
          )}
          disabled={disabled}
          data-testid="date-picker-trigger"
        >
          <CalendarIcon className="mr-2 h-4 w-4" />
          {date ? format(date, "PPP", { locale: ko }) : <span>{placeholder}</span>}
        </Button>
      </PopoverTrigger>
      <PopoverContent className="w-auto p-0" align="start">
        <Calendar
          mode="single"
          selected={date}
          onSelect={onDateChange}
          initialFocus
          locale={ko}
        />
      </PopoverContent>
    </Popover>
  );
}

/**
 * DateRangePicker Props
 */
interface DateRangePickerProps {
  /** 시작일 */
  startDate?: Date;
  /** 종료일 */
  endDate?: Date;
  /** 시작일 변경 핸들러 */
  onStartDateChange?: (date: Date | undefined) => void;
  /** 종료일 변경 핸들러 */
  onEndDateChange?: (date: Date | undefined) => void;
  /** 추가 클래스 */
  className?: string;
}

/**
 * DateRangePicker 컴포넌트
 *
 * @param props - 컴포넌트 props
 * @returns JSX.Element
 */
export function DateRangePicker({
  startDate,
  endDate,
  onStartDateChange,
  onEndDateChange,
  className,
}: DateRangePickerProps) {
  return (
    <div className={cn("flex items-center gap-2", className)} data-testid="date-range-picker">
      <DatePicker
        date={startDate}
        onDateChange={onStartDateChange}
        placeholder="시작일"
      />
      <span className="text-muted-foreground">~</span>
      <DatePicker
        date={endDate}
        onDateChange={onEndDateChange}
        placeholder="종료일"
      />
    </div>
  );
}

export default DatePicker;
