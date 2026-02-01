"use client";

/**
 * CollapsibleSection 컴포넌트
 *
 * 모바일에서 접을 수 있는 섹션
 */

import { useState, useCallback } from "react";
import { cn } from "@/lib/utils";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { ChevronDown, ChevronUp } from "lucide-react";

/**
 * CollapsibleSection Props
 */
interface CollapsibleSectionProps {
  /** 섹션 제목 */
  title: string;
  /** 자식 요소 */
  children: React.ReactNode;
  /** 기본 열림 상태 */
  defaultOpen?: boolean;
  /** 모바일에서만 접기 가능 */
  mobileOnly?: boolean;
  /** 추가 클래스 */
  className?: string;
}

/**
 * CollapsibleSection 컴포넌트
 *
 * 모바일에서 정보 밀도를 조절하기 위한 접을 수 있는 섹션
 *
 * @param props - 컴포넌트 props
 * @returns JSX.Element
 *
 * @example
 * ```tsx
 * <CollapsibleSection title="상세 정보" defaultOpen={false}>
 *   <p>상세 정보 내용...</p>
 * </CollapsibleSection>
 * ```
 */
export function CollapsibleSection({
  title,
  children,
  defaultOpen = true,
  mobileOnly = true,
  className,
}: CollapsibleSectionProps) {
  const [isOpen, setIsOpen] = useState(defaultOpen);

  // 고유 ID 생성 (aria-controls용)
  const contentId = `collapsible-content-${title.replace(/\s+/g, '-').toLowerCase()}`;

  /**
   * 토글 핸들러
   */
  const handleToggle = useCallback(() => {
    setIsOpen((prev) => !prev);
  }, []);

  return (
    <Card className={cn("", className)} data-testid="collapsible-section">
      <CardHeader className="py-3 px-4">
        <div className="flex items-center justify-between">
          <CardTitle className="text-base font-medium">{title}</CardTitle>
          <Button
            variant="ghost"
            size="sm"
            onClick={handleToggle}
            aria-expanded={isOpen}
            aria-controls={contentId}
            aria-label={`${title} 섹션 ${isOpen ? '접기' : '펼치기'}`}
            className={cn(
              "h-8 w-8 p-0",
              mobileOnly && "md:hidden"
            )}
            data-testid="collapse-toggle"
          >
            {isOpen ? (
              <ChevronUp className="h-4 w-4" />
            ) : (
              <ChevronDown className="h-4 w-4" />
            )}
          </Button>
        </div>
      </CardHeader>
      <CardContent
        id={contentId}
        className={cn(
          "px-4 pb-4 pt-0",
          !isOpen && "hidden",
          mobileOnly && "md:block"
        )}
        data-testid="collapse-content"
      >
        {children}
      </CardContent>
    </Card>
  );
}

export default CollapsibleSection;
