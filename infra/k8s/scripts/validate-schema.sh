#!/bin/bash
# TASK-004 Schema Validation Script

echo "=== TASK-004 AC Validation ==="
echo ""

PASS=0
FAIL=0
NAMESPACE="development"

# AC1: All tables created
echo "[AC1] Database tables (12 expected)..."
TABLE_COUNT=$(kubectl exec -n $NAMESPACE postgres-0 -- psql -U trading_admin -d trading_system -t -c "SELECT COUNT(*) FROM information_schema.tables WHERE table_schema = 'public' AND table_type = 'BASE TABLE';" 2>/dev/null | tr -d ' ')
if [ "$TABLE_COUNT" -ge 12 ]; then
    echo "  ✅ PASS: $TABLE_COUNT tables created"
    PASS=$((PASS+1))
else
    echo "  ❌ FAIL: Only $TABLE_COUNT tables (expected 12)"
    FAIL=$((FAIL+1))
fi

# AC2: TimescaleDB hypertables
echo "[AC2] TimescaleDB hypertables..."
HYPER_COUNT=$(kubectl exec -n $NAMESPACE postgres-0 -- psql -U trading_admin -d trading_system -t -c "SELECT COUNT(*) FROM timescaledb_information.hypertables;" 2>/dev/null | tr -d ' ')
if [ "$HYPER_COUNT" -ge 2 ]; then
    echo "  ✅ PASS: $HYPER_COUNT hypertables (prices, signals)"
    PASS=$((PASS+1))
else
    echo "  ❌ FAIL: Only $HYPER_COUNT hypertables"
    FAIL=$((FAIL+1))
fi

# AC3: Markets seed data
echo "[AC3] Seed data (markets)..."
MARKET_COUNT=$(kubectl exec -n $NAMESPACE postgres-0 -- psql -U trading_admin -d trading_system -t -c "SELECT COUNT(*) FROM markets;" 2>/dev/null | tr -d ' ')
if [ "$MARKET_COUNT" -ge 3 ]; then
    echo "  ✅ PASS: $MARKET_COUNT markets (KRX, NYSE, CRYPTO)"
    PASS=$((PASS+1))
else
    echo "  ❌ FAIL: Only $MARKET_COUNT markets"
    FAIL=$((FAIL+1))
fi

# AC4: Strategies seed data
echo "[AC4] Seed data (strategies)..."
STRATEGY_COUNT=$(kubectl exec -n $NAMESPACE postgres-0 -- psql -U trading_admin -d trading_system -t -c "SELECT COUNT(*) FROM strategies;" 2>/dev/null | tr -d ' ')
if [ "$STRATEGY_COUNT" -ge 3 ]; then
    echo "  ✅ PASS: $STRATEGY_COUNT strategies"
    PASS=$((PASS+1))
else
    echo "  ❌ FAIL: Only $STRATEGY_COUNT strategies"
    FAIL=$((FAIL+1))
fi

echo ""
echo "=== Validation Summary ==="
echo "Passed: $PASS / 4"
echo "Failed: $FAIL / 4"
echo ""

if [ $FAIL -eq 0 ]; then
    echo "✅ TASK-004 COMPLETE - All AC satisfied"
    exit 0
else
    echo "❌ TASK-004 INCOMPLETE - $FAIL AC(s) not met"
    exit 1
fi
