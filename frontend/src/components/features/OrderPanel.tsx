"use client";

/**
 * OrderPanel 컴포넌트
 *
 * 주문 실행 패널 - 매수/매도 주문 입력 및 확인
 */

import { useState, useCallback, useMemo } from "react";
import {
  Sheet,
  SheetContent,
  SheetDescription,
  SheetHeader,
  SheetTitle,
  SheetTrigger,
} from "@/components/ui/sheet";
import {
  AlertDialog,
  AlertDialogAction,
  AlertDialogCancel,
  AlertDialogContent,
  AlertDialogDescription,
  AlertDialogFooter,
  AlertDialogHeader,
  AlertDialogTitle,
} from "@/components/ui/alert-dialog";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Badge } from "@/components/ui/badge";
import { Separator } from "@/components/ui/separator";
import { toast } from "sonner";
import { cn } from "@/lib/utils";
import { formatCurrency, formatPercent } from "@/lib/format";
import { validateOrder, calculateEstimate } from "@/lib/order-utils";
import {
  type OrderFormData,
  type OrderSide,
  type OrderType,
  ORDER_ERROR_MESSAGES,
} from "@/types/order";
import {
  TrendingUp,
  TrendingDown,
  AlertCircle,
  Check,
  Loader2,
} from "lucide-react";

/**
 * 시장 유형
 */
type MarketType = "KRX" | "NYSE" | "CRYPTO";

/**
 * OrderPanel Props
 */
interface OrderPanelProps {
  /** 종목 심볼 */
  symbol: string;
  /** 종목명 */
  name: string;
  /** 현재가 */
  currentPrice: number;
  /** 통화 */
  currency: "KRW" | "USD";
  /** 시장 유형 */
  market: MarketType;
  /** 보유 현금 */
  cashBalance: number;
  /** 보유 수량 (매도 시) */
  holdingQuantity?: number;
  /** 최대 포지션 수 */
  maxPositions?: number;
  /** 현재 포지션 수 */
  currentPositions?: number;
  /** 트리거 버튼 (옵션) */
  trigger?: React.ReactNode;
  /** 주문 완료 콜백 */
  onOrderComplete?: (orderId: string) => void;
}

/**
 * OrderPanel 컴포넌트
 *
 * @param props - 컴포넌트 props
 * @returns JSX.Element
 *
 * @example
 * ```tsx
 * <OrderPanel
 *   symbol="005930"
 *   name="삼성전자"
 *   currentPrice={72000}
 *   currency="KRW"
 *   market="KRX"
 *   cashBalance={10000000}
 * />
 * ```
 */
export function OrderPanel({
  symbol,
  name,
  currentPrice,
  currency,
  market,
  cashBalance,
  holdingQuantity = 0,
  maxPositions = 10,
  currentPositions = 0,
  trigger,
  onOrderComplete,
}: OrderPanelProps) {
  // 폼 상태
  const [side, setSide] = useState<OrderSide>("BUY");
  const [orderType, setOrderType] = useState<OrderType>("MARKET");
  const [quantity, setQuantity] = useState<string>("");
  const [limitPrice, setLimitPrice] = useState<string>("");

  // UI 상태
  const [isOpen, setIsOpen] = useState(false);
  const [showConfirm, setShowConfirm] = useState(false);
  const [isSubmitting, setIsSubmitting] = useState(false);

  /**
   * 폼 데이터 생성
   */
  const formData = useMemo((): OrderFormData => {
    return {
      symbol,
      side,
      orderType,
      quantity: parseInt(quantity, 10) || 0,
      limitPrice: orderType === "LIMIT" ? parseFloat(limitPrice) || undefined : undefined,
    };
  }, [symbol, side, orderType, quantity, limitPrice]);

  /**
   * 유효성 검증
   */
  const validationError = useMemo(() => {
    if (!quantity) return null;
    return validateOrder(
      formData,
      cashBalance,
      currentPrice,
      maxPositions,
      currentPositions,
      holdingQuantity
    );
  }, [formData, cashBalance, currentPrice, maxPositions, currentPositions, holdingQuantity, quantity]);

  /**
   * 예상 계산
   */
  const estimate = useMemo(() => {
    if (formData.quantity <= 0) return null;
    return calculateEstimate(formData, currentPrice, market);
  }, [formData, currentPrice, market]);

  /**
   * 최대 수량 계산
   */
  const maxQuantity = useMemo(() => {
    if (side === "SELL") {
      return holdingQuantity;
    }
    const price = orderType === "LIMIT" && limitPrice ? parseFloat(limitPrice) : currentPrice;
    if (price <= 0) return 0;
    return Math.floor(cashBalance / price);
  }, [side, orderType, limitPrice, currentPrice, cashBalance, holdingQuantity]);

  /**
   * 폼 리셋
   */
  const resetForm = useCallback(() => {
    setQuantity("");
    setLimitPrice("");
    setOrderType("MARKET");
  }, []);

  /**
   * 주문 방향 변경
   */
  const handleSideChange = useCallback((newSide: OrderSide) => {
    setSide(newSide);
    resetForm();
  }, [resetForm]);

  /**
   * 최대 수량 설정
   */
  const handleMaxQuantity = useCallback(() => {
    setQuantity(maxQuantity.toString());
  }, [maxQuantity]);

  /**
   * 주문 제출
   */
  const handleSubmit = useCallback(async () => {
    if (validationError) {
      toast.error(ORDER_ERROR_MESSAGES[validationError]);
      return;
    }

    setShowConfirm(true);
  }, [validationError]);

  /**
   * 주문 확인
   */
  const handleConfirmOrder = useCallback(async () => {
    setShowConfirm(false);
    setIsSubmitting(true);

    try {
      // TODO: 실제 API 호출
      await new Promise((resolve) => setTimeout(resolve, 1500));

      const orderId = `ORD-${Date.now()}`;

      toast.success(
        side === "BUY" ? "매수 주문이 완료되었습니다" : "매도 주문이 완료되었습니다",
        {
          description: `${symbol} ${quantity}주 ${orderType === "LIMIT" ? `지정가 ${formatCurrency(parseFloat(limitPrice), currency)}` : "시장가"}`,
        }
      );

      onOrderComplete?.(orderId);
      resetForm();
      setIsOpen(false);
    } catch {
      toast.error("주문 처리 중 오류가 발생했습니다", {
        description: "잠시 후 다시 시도해주세요",
      });
    } finally {
      setIsSubmitting(false);
    }
  }, [side, symbol, quantity, orderType, limitPrice, currency, onOrderComplete, resetForm]);

  /**
   * 패널 닫기
   */
  const handleOpenChange = useCallback((open: boolean) => {
    if (!open) {
      resetForm();
    }
    setIsOpen(open);
  }, [resetForm]);

  return (
    <>
      <Sheet open={isOpen} onOpenChange={handleOpenChange}>
        <SheetTrigger asChild>
          {trigger || (
            <Button data-testid="order-panel-trigger">
              주문하기
            </Button>
          )}
        </SheetTrigger>

        <SheetContent className="w-full sm:max-w-md" data-testid="order-panel">
          <SheetHeader>
            <SheetTitle className="flex items-center gap-2">
              <span>{symbol}</span>
              <Badge variant="secondary">{name}</Badge>
            </SheetTitle>
            <SheetDescription>
              현재가: {formatCurrency(currentPrice, currency)}
            </SheetDescription>
          </SheetHeader>

          <div className="mt-6 space-y-6">
            {/* 매수/매도 선택 */}
            <div className="grid grid-cols-2 gap-2">
              <Button
                variant={side === "BUY" ? "default" : "outline"}
                className={cn(
                  "w-full",
                  side === "BUY" && "bg-green-600 hover:bg-green-700"
                )}
                onClick={() => handleSideChange("BUY")}
                data-testid="buy-btn"
              >
                <TrendingUp className="mr-2 h-4 w-4" />
                매수
              </Button>
              <Button
                variant={side === "SELL" ? "default" : "outline"}
                className={cn(
                  "w-full",
                  side === "SELL" && "bg-red-600 hover:bg-red-700"
                )}
                onClick={() => handleSideChange("SELL")}
                data-testid="sell-btn"
              >
                <TrendingDown className="mr-2 h-4 w-4" />
                매도
              </Button>
            </div>

            {/* 주문 유형 선택 */}
            <div className="space-y-2">
              <Label>주문 유형</Label>
              <div className="grid grid-cols-2 gap-2">
                <Button
                  variant={orderType === "MARKET" ? "default" : "outline"}
                  size="sm"
                  onClick={() => setOrderType("MARKET")}
                  data-testid="market-order-btn"
                >
                  시장가
                </Button>
                <Button
                  variant={orderType === "LIMIT" ? "default" : "outline"}
                  size="sm"
                  onClick={() => setOrderType("LIMIT")}
                  data-testid="limit-order-btn"
                >
                  지정가
                </Button>
              </div>
            </div>

            {/* 지정가 입력 */}
            {orderType === "LIMIT" && (
              <div className="space-y-2">
                <Label htmlFor="limit-price">지정가</Label>
                <Input
                  id="limit-price"
                  type="number"
                  placeholder="0"
                  value={limitPrice}
                  onChange={(e) => setLimitPrice(e.target.value)}
                  data-testid="limit-price-input"
                />
              </div>
            )}

            {/* 수량 입력 */}
            <div className="space-y-2">
              <div className="flex items-center justify-between">
                <Label htmlFor="quantity">수량</Label>
                <Button
                  variant="ghost"
                  size="sm"
                  onClick={handleMaxQuantity}
                  className="h-6 px-2 text-xs"
                  data-testid="max-quantity-btn"
                >
                  최대 {maxQuantity}주
                </Button>
              </div>
              <Input
                id="quantity"
                type="number"
                placeholder="0"
                value={quantity}
                onChange={(e) => setQuantity(e.target.value)}
                data-testid="quantity-input"
              />
            </div>

            {/* 에러 메시지 */}
            {validationError && (
              <div
                className="flex items-center gap-2 text-sm text-destructive"
                data-testid="validation-error"
              >
                <AlertCircle className="h-4 w-4" />
                <span>{ORDER_ERROR_MESSAGES[validationError]}</span>
              </div>
            )}

            <Separator />

            {/* 예상 결과 */}
            {estimate && (
              <div className="space-y-3" data-testid="order-estimate">
                <div className="flex justify-between text-sm">
                  <span className="text-muted-foreground">예상 체결가</span>
                  <span>{formatCurrency(estimate.estimatedPrice, currency)}</span>
                </div>
                <div className="flex justify-between text-sm">
                  <span className="text-muted-foreground">예상 금액</span>
                  <span>{formatCurrency(estimate.estimatedAmount, currency)}</span>
                </div>
                {estimate.estimatedSlippage !== 0 && (
                  <div className="flex justify-between text-sm">
                    <span className="text-muted-foreground">예상 슬리피지</span>
                    <span
                      className={cn(
                        estimate.estimatedSlippage > 0 ? "text-red-500" : "text-green-500"
                      )}
                    >
                      {estimate.estimatedSlippage > 0 ? "+" : ""}
                      {formatCurrency(estimate.estimatedSlippage, currency)}
                    </span>
                  </div>
                )}
                <div className="flex justify-between text-sm">
                  <span className="text-muted-foreground">예상 수수료</span>
                  <span>{formatCurrency(estimate.estimatedFee, currency)}</span>
                </div>
                <Separator />
                <div className="flex justify-between font-semibold">
                  <span>{side === "BUY" ? "총 필요금액" : "총 예상수익"}</span>
                  <span
                    className={cn(side === "BUY" ? "text-red-500" : "text-green-500")}
                  >
                    {formatCurrency(estimate.totalCost, currency)}
                  </span>
                </div>
              </div>
            )}

            {/* 보유 정보 */}
            <div className="rounded-lg bg-muted p-3 text-sm space-y-1">
              <div className="flex justify-between">
                <span className="text-muted-foreground">보유 현금</span>
                <span>{formatCurrency(cashBalance, currency)}</span>
              </div>
              {holdingQuantity > 0 && (
                <div className="flex justify-between">
                  <span className="text-muted-foreground">보유 수량</span>
                  <span>{holdingQuantity}주</span>
                </div>
              )}
            </div>

            {/* 주문 버튼 */}
            <Button
              className={cn(
                "w-full",
                side === "BUY"
                  ? "bg-green-600 hover:bg-green-700"
                  : "bg-red-600 hover:bg-red-700"
              )}
              disabled={!quantity || !!validationError || isSubmitting}
              onClick={handleSubmit}
              data-testid="submit-order-btn"
            >
              {isSubmitting ? (
                <>
                  <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                  주문 처리 중...
                </>
              ) : (
                <>
                  {side === "BUY" ? "매수" : "매도"} 주문
                </>
              )}
            </Button>
          </div>
        </SheetContent>
      </Sheet>

      {/* 주문 확인 다이얼로그 */}
      <AlertDialog open={showConfirm} onOpenChange={setShowConfirm}>
        <AlertDialogContent data-testid="confirm-dialog">
          <AlertDialogHeader>
            <AlertDialogTitle>
              주문 확인
            </AlertDialogTitle>
            <AlertDialogDescription asChild>
              <div className="space-y-2">
                <p>다음 주문을 실행하시겠습니까?</p>
                <div className="rounded-lg bg-muted p-3 text-sm space-y-1 text-foreground">
                  <div className="flex justify-between">
                    <span>종목</span>
                    <span className="font-medium">{symbol} ({name})</span>
                  </div>
                  <div className="flex justify-between">
                    <span>주문유형</span>
                    <span className="font-medium">
                      {side === "BUY" ? "매수" : "매도"} / {orderType === "MARKET" ? "시장가" : "지정가"}
                    </span>
                  </div>
                  <div className="flex justify-between">
                    <span>수량</span>
                    <span className="font-medium">{quantity}주</span>
                  </div>
                  {estimate && (
                    <div className="flex justify-between">
                      <span>예상 금액</span>
                      <span className="font-medium">
                        {formatCurrency(estimate.totalCost, currency)}
                      </span>
                    </div>
                  )}
                </div>
              </div>
            </AlertDialogDescription>
          </AlertDialogHeader>
          <AlertDialogFooter>
            <AlertDialogCancel data-testid="cancel-order-btn">
              취소
            </AlertDialogCancel>
            <AlertDialogAction
              onClick={handleConfirmOrder}
              className={cn(
                side === "BUY"
                  ? "bg-green-600 hover:bg-green-700"
                  : "bg-red-600 hover:bg-red-700"
              )}
              data-testid="confirm-order-btn"
            >
              <Check className="mr-2 h-4 w-4" />
              주문 실행
            </AlertDialogAction>
          </AlertDialogFooter>
        </AlertDialogContent>
      </AlertDialog>
    </>
  );
}

export default OrderPanel;
