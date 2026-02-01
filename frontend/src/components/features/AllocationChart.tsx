"use client";

/**
 * AllocationChart 컴포넌트
 *
 * 자산 배분을 파이 차트로 시각화
 */

import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { formatPercent, formatCompactNumber } from "@/lib/format";
import { cn } from "@/lib/utils";
import type { AllocationItem } from "@/types/dashboard";
import {
  PieChart,
  Pie,
  Cell,
  ResponsiveContainer,
  Tooltip,
  Legend,
} from "recharts";

/**
 * AllocationChart Props
 */
interface AllocationChartProps {
  /** 자산 배분 데이터 */
  allocation: AllocationItem[];
  /** 추가 CSS 클래스 */
  className?: string;
}

/**
 * 차트 색상 팔레트
 * 각 자산 유형별 고유 색상
 */
const CHART_COLORS = [
  "#3b82f6", // blue-500 (주식)
  "#22c55e", // green-500 (현금)
  "#f59e0b", // amber-500 (암호화폐)
  "#8b5cf6", // violet-500 (채권)
  "#ec4899", // pink-500 (기타)
];

/**
 * 커스텀 툴팁 컴포넌트
 */
interface CustomTooltipProps {
  active?: boolean;
  payload?: Array<{
    payload: AllocationItem;
  }>;
}

/**
 * 파이 차트 툴팁
 */
function CustomTooltip({ active, payload }: CustomTooltipProps) {
  if (!active || !payload || payload.length === 0) {
    return null;
  }

  const data = payload[0].payload;

  return (
    <div className="bg-popover border rounded-lg shadow-lg p-3">
      <p className="font-medium">{data.name}</p>
      <p className="text-sm text-muted-foreground">
        {formatCompactNumber(data.value)}
      </p>
      <p className="text-sm font-medium">{formatPercent(data.percent)}</p>
    </div>
  );
}

/**
 * 커스텀 레전드 컴포넌트
 */
interface CustomLegendProps {
  payload?: Array<{
    value: string;
    color: string;
    payload: AllocationItem;
  }>;
}

/**
 * 파이 차트 레전드
 */
function CustomLegend({ payload }: CustomLegendProps) {
  if (!payload) return null;

  return (
    <div className="flex flex-wrap justify-center gap-4 mt-4">
      {payload.map((entry, index) => (
        <div key={`legend-${index}`} className="flex items-center gap-2">
          <div
            className="w-3 h-3 rounded-full"
            style={{ backgroundColor: entry.color }}
          />
          <span className="text-sm">
            {entry.value} ({formatPercent(entry.payload.percent)})
          </span>
        </div>
      ))}
    </div>
  );
}

/**
 * 자산 배분 차트 컴포넌트
 *
 * @param props - 컴포넌트 props
 * @returns JSX.Element
 *
 * @example
 * ```tsx
 * <AllocationChart
 *   allocation={[
 *     { name: "주식", value: 80000000, percent: 64 },
 *     { name: "현금", value: 25000000, percent: 20 },
 *     { name: "암호화폐", value: 20000000, percent: 16 },
 *   ]}
 * />
 * ```
 */
export function AllocationChart({
  allocation,
  className,
}: AllocationChartProps) {
  /**
   * 빈 상태 렌더링
   */
  if (allocation.length === 0) {
    return (
      <Card className={cn("w-full", className)}>
        <CardHeader>
          <CardTitle className="text-sm font-medium">자산 배분</CardTitle>
        </CardHeader>
        <CardContent>
          <div
            className="flex items-center justify-center h-48 text-muted-foreground"
            data-testid="empty-allocation"
          >
            자산 배분 데이터가 없습니다
          </div>
        </CardContent>
      </Card>
    );
  }

  return (
    <Card className={cn("w-full", className)}>
      <CardHeader>
        <CardTitle className="text-sm font-medium">자산 배분</CardTitle>
      </CardHeader>
      <CardContent>
        <div className="h-64" data-testid="allocation-chart">
          <ResponsiveContainer width="100%" height="100%">
            <PieChart>
              <Pie
                data={allocation}
                cx="50%"
                cy="50%"
                innerRadius={60}
                outerRadius={80}
                paddingAngle={2}
                dataKey="value"
                nameKey="name"
                label={({ name, percent }) =>
                  `${name} ${formatPercent(percent ?? 0)}`
                }
                labelLine={false}
              >
                {allocation.map((_, index) => (
                  <Cell
                    key={`cell-${index}`}
                    fill={CHART_COLORS[index % CHART_COLORS.length]}
                  />
                ))}
              </Pie>
              <Tooltip content={<CustomTooltip />} />
              <Legend content={<CustomLegend />} />
            </PieChart>
          </ResponsiveContainer>
        </div>
      </CardContent>
    </Card>
  );
}

export default AllocationChart;
