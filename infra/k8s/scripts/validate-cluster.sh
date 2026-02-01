#!/bin/bash
# Ultimate Trading System - Cluster Validation Script
# TASK-001 Acceptance Criteria 검증

echo "=== TASK-001 AC Validation ==="
echo ""

PASS=0
FAIL=0

# AC1: K8s cluster operational
echo "[AC1] K8s cluster operational..."
if kubectl get nodes 2>/dev/null | grep -q "Ready"; then
    echo "  ✅ PASS: Cluster is operational"
    PASS=$((PASS+1))
else
    echo "  ❌ FAIL: Cluster not ready"
    FAIL=$((FAIL+1))
fi

# AC2: NGINX Ingress Controller installed
echo "[AC2] NGINX Ingress Controller..."
if kubectl get pods -n ingress-nginx 2>/dev/null | grep -q "Running"; then
    echo "  ✅ PASS: Ingress controller is running"
    PASS=$((PASS+1))
else
    echo "  ❌ FAIL: Ingress controller not found"
    FAIL=$((FAIL+1))
fi

# AC3: Namespaces created
echo "[AC3] Namespaces (development, staging, production, monitoring)..."
NS_PASS=true
for NS in development staging production monitoring; do
    if ! kubectl get namespace $NS > /dev/null 2>&1; then
        echo "  ❌ Missing namespace: $NS"
        NS_PASS=false
    fi
done
if [ "$NS_PASS" = true ]; then
    echo "  ✅ PASS: All namespaces exist"
    PASS=$((PASS+1))
else
    FAIL=$((FAIL+1))
fi

# AC4: kubectl access configured
echo "[AC4] kubectl access configured..."
if kubectl cluster-info > /dev/null 2>&1; then
    echo "  ✅ PASS: kubectl is configured"
    PASS=$((PASS+1))
else
    echo "  ❌ FAIL: kubectl not configured"
    FAIL=$((FAIL+1))
fi

# Summary
echo ""
echo "=== Validation Summary ==="
echo "Passed: $PASS / 4"
echo "Failed: $FAIL / 4"
echo ""

if [ $FAIL -eq 0 ]; then
    echo "✅ TASK-001 COMPLETE - All AC satisfied"
    exit 0
else
    echo "❌ TASK-001 INCOMPLETE - $FAIL AC(s) not met"
    exit 1
fi
