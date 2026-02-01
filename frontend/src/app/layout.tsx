import type { Metadata, Viewport } from "next";
import { Geist, Geist_Mono } from "next/font/google";
import "./globals.css";
import { ThemeProvider } from "@/lib/theme-provider";
import { QueryProvider } from "@/lib/query-provider";

/**
 * Geist Sans 폰트 설정
 */
const geistSans = Geist({
  variable: "--font-geist-sans",
  subsets: ["latin"],
});

/**
 * Geist Mono 폰트 설정
 */
const geistMono = Geist_Mono({
  variable: "--font-geist-mono",
  subsets: ["latin"],
});

/**
 * 메타데이터 설정
 */
export const metadata: Metadata = {
  title: "Trading System | Paper Trading Platform",
  description: "실시간 주식/암호화폐 모의 투자 플랫폼",
  keywords: ["trading", "paper trading", "stock", "crypto", "investment"],
  authors: [{ name: "Trading System" }],
};

/**
 * 뷰포트 설정
 */
export const viewport: Viewport = {
  width: "device-width",
  initialScale: 1,
  themeColor: [
    { media: "(prefers-color-scheme: light)", color: "#ffffff" },
    { media: "(prefers-color-scheme: dark)", color: "#0a0a0a" },
  ],
};

/**
 * Root Layout Component
 *
 * 모든 페이지에 적용되는 루트 레이아웃
 * - ThemeProvider: 다크/라이트 모드 지원
 * - QueryProvider: TanStack Query 서버 상태 관리
 */
export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="ko" suppressHydrationWarning>
      <body
        className={`${geistSans.variable} ${geistMono.variable} antialiased min-h-screen bg-background text-foreground`}
      >
        <ThemeProvider defaultTheme="dark" enableSystem>
          <QueryProvider>{children}</QueryProvider>
        </ThemeProvider>
      </body>
    </html>
  );
}
