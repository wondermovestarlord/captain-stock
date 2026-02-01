/**
 * Dashboard Layout
 *
 * 대시보드 섹션의 레이아웃 - 모바일 네비게이션 포함
 */

import type { ReactNode } from "react";
import { MobileNav } from "@/components/layout/MobileNav";

/**
 * DashboardLayout Props
 */
interface DashboardLayoutProps {
  /** 자식 요소 */
  children: ReactNode;
}

/**
 * 대시보드 레이아웃 컴포넌트
 *
 * @param props - 컴포넌트 props
 * @returns JSX.Element
 */
export default function DashboardLayout({ children }: DashboardLayoutProps) {
  return (
    <div className="min-h-screen bg-background">
      {/* TODO: 헤더 컴포넌트 추가 */}
      {/* TODO: 사이드바 컴포넌트 추가 */}
      <main className="flex-1 pb-16 md:pb-0">{children}</main>
      {/* 모바일 하단 네비게이션 */}
      <MobileNav />
    </div>
  );
}
