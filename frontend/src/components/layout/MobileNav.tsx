"use client";

/**
 * MobileNav 컴포넌트
 *
 * 모바일 하단 고정 네비게이션 바
 */

import { usePathname } from "next/navigation";
import Link from "next/link";
import { cn } from "@/lib/utils";
import { TOUCH_TARGET_CLASSES } from "@/lib/responsive-utils";
import {
  Home,
  TrendingUp,
  BarChart3,
  History,
  User,
} from "lucide-react";

/**
 * 네비게이션 아이템 정의
 */
interface NavItem {
  /** 경로 */
  href: string;
  /** 레이블 */
  label: string;
  /** 아이콘 */
  icon: React.ElementType;
}

/**
 * 네비게이션 아이템 목록
 */
const NAV_ITEMS: NavItem[] = [
  { href: "/", label: "홈", icon: Home },
  { href: "/market", label: "시장", icon: TrendingUp },
  { href: "/chart/005930", label: "차트", icon: BarChart3 },
  { href: "/transactions", label: "거래내역", icon: History },
  { href: "/profile", label: "프로필", icon: User },
];

/**
 * MobileNav Props
 */
interface MobileNavProps {
  /** 추가 클래스 */
  className?: string;
}

/**
 * MobileNav 컴포넌트
 *
 * 모바일 화면에서만 표시되는 하단 고정 네비게이션
 *
 * @param props - 컴포넌트 props
 * @returns JSX.Element
 *
 * @example
 * ```tsx
 * <MobileNav />
 * ```
 */
export function MobileNav({ className }: MobileNavProps) {
  const pathname = usePathname();

  /**
   * 현재 경로와 일치하는지 확인
   */
  const isActive = (href: string) => {
    if (href === "/") {
      return pathname === "/";
    }
    return pathname.startsWith(href);
  };

  return (
    <nav
      role="navigation"
      aria-label="메인 네비게이션"
      className={cn(
        "fixed bottom-0 left-0 right-0 z-50",
        "bg-background/95 backdrop-blur supports-[backdrop-filter]:bg-background/60",
        "border-t border-border",
        "safe-area-bottom",
        "md:hidden",
        className
      )}
      data-testid="mobile-nav"
    >
      <div className="flex items-center justify-around h-16 px-2">
        {NAV_ITEMS.map((item) => {
          const Icon = item.icon;
          const active = isActive(item.href);

          return (
            <Link
              key={item.href}
              href={item.href}
              className={cn(
                "flex flex-col items-center justify-center",
                TOUCH_TARGET_CLASSES,
                "rounded-lg transition-colors",
                "text-xs",
                active
                  ? "text-primary"
                  : "text-muted-foreground hover:text-foreground"
              )}
              data-testid={`nav-${item.label}`}
            >
              <Icon
                className={cn(
                  "h-5 w-5 mb-1",
                  active && "text-primary"
                )}
              />
              <span className={cn(
                "text-[10px] font-medium",
                active && "font-semibold"
              )}>
                {item.label}
              </span>
            </Link>
          );
        })}
      </div>
    </nav>
  );
}

export default MobileNav;
