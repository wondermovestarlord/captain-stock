#!/bin/bash
# Ultimate Trading System - Database Validation Script
# TASK-002 Acceptance Criteria 검증

echo "=== TASK-002 AC Validation ==="
echo ""

PASS=0
FAIL=0
NAMESPACE="development"

# AC1: PostgreSQL deployed on K8s with StatefulSet
echo "[AC1] PostgreSQL StatefulSet..."
if kubectl get statefulset postgres -n $NAMESPACE 2>/dev/null | grep -q "1/1"; then
    echo "  ✅ PASS: PostgreSQL StatefulSet is running"
    PASS=$((PASS+1))
else
    echo "  ❌ FAIL: PostgreSQL StatefulSet not ready"
    FAIL=$((FAIL+1))
fi

# AC2: TimescaleDB extension enabled
echo "[AC2] TimescaleDB extension..."
TIMESCALE_VERSION=$(kubectl exec -n $NAMESPACE postgres-0 -- psql -U trading_admin -d trading_system -t -c "SELECT extversion FROM pg_extension WHERE extname = 'timescaledb';" 2>/dev/null | tr -d ' ')
if [ -n "$TIMESCALE_VERSION" ]; then
    echo "  ✅ PASS: TimescaleDB $TIMESCALE_VERSION installed"
    PASS=$((PASS+1))
else
    echo "  ❌ FAIL: TimescaleDB not installed"
    FAIL=$((FAIL+1))
fi

# AC3: Connection test
echo "[AC3] Database connection..."
if kubectl exec -n $NAMESPACE postgres-0 -- pg_isready -U trading_admin -d trading_system > /dev/null 2>&1; then
    echo "  ✅ PASS: Database accepting connections"
    PASS=$((PASS+1))
else
    echo "  ❌ FAIL: Database not accepting connections"
    FAIL=$((FAIL+1))
fi

# AC4: PersistentVolume attached
echo "[AC4] Persistent storage..."
if kubectl get pvc postgres-data-postgres-0 -n $NAMESPACE 2>/dev/null | grep -q "Bound"; then
    echo "  ✅ PASS: Persistent storage attached"
    PASS=$((PASS+1))
else
    echo "  ❌ FAIL: Persistent storage not ready"
    FAIL=$((FAIL+1))
fi

# Summary
echo ""
echo "=== Validation Summary ==="
echo "Passed: $PASS / 4"
echo "Failed: $FAIL / 4"
echo ""

if [ $FAIL -eq 0 ]; then
    echo "✅ TASK-002 COMPLETE - All AC satisfied"
    exit 0
else
    echo "❌ TASK-002 INCOMPLETE - $FAIL AC(s) not met"
    exit 1
fi
