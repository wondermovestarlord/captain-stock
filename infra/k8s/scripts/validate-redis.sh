#!/bin/bash
# TASK-003 Redis Validation Script

echo "=== TASK-003 AC Validation ==="
echo ""

PASS=0
FAIL=0
NAMESPACE="development"

# AC1: Redis deployed
echo "[AC1] Redis Deployment..."
if kubectl get deploy redis -n $NAMESPACE 2>/dev/null | grep -q "1/1"; then
    echo "  ✅ PASS: Redis Deployment is running"
    PASS=$((PASS+1))
else
    echo "  ❌ FAIL: Redis Deployment not ready"
    FAIL=$((FAIL+1))
fi

# AC2: Redis version 7.x
echo "[AC2] Redis version 7.x..."
REDIS_VERSION=$(kubectl exec -n $NAMESPACE deploy/redis -- redis-cli INFO server 2>/dev/null | grep redis_version | cut -d: -f2 | tr -d '\r')
if [[ "$REDIS_VERSION" == 7* ]]; then
    echo "  ✅ PASS: Redis $REDIS_VERSION"
    PASS=$((PASS+1))
else
    echo "  ❌ FAIL: Redis version not 7.x (got: $REDIS_VERSION)"
    FAIL=$((FAIL+1))
fi

# AC3: Redis PING
echo "[AC3] Redis connection..."
if kubectl exec -n $NAMESPACE deploy/redis -- redis-cli PING 2>/dev/null | grep -q "PONG"; then
    echo "  ✅ PASS: Redis responding to PING"
    PASS=$((PASS+1))
else
    echo "  ❌ FAIL: Redis not responding"
    FAIL=$((FAIL+1))
fi

# AC4: Redis Service
echo "[AC4] Redis Service..."
if kubectl get svc redis-service -n $NAMESPACE 2>/dev/null | grep -q "6379"; then
    echo "  ✅ PASS: Redis Service exposed on 6379"
    PASS=$((PASS+1))
else
    echo "  ❌ FAIL: Redis Service not found"
    FAIL=$((FAIL+1))
fi

echo ""
echo "=== Validation Summary ==="
echo "Passed: $PASS / 4"
echo "Failed: $FAIL / 4"
echo ""

if [ $FAIL -eq 0 ]; then
    echo "✅ TASK-003 COMPLETE - All AC satisfied"
    exit 0
else
    echo "❌ TASK-003 INCOMPLETE - $FAIL AC(s) not met"
    exit 1
fi
