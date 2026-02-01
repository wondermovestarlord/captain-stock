#!/bin/bash

###############################################################################
# Local Kubernetes Validation Script
#
# Purpose: Validate local development environment setup
# - Kubernetes cluster accessible
# - Namespaces created
# - NGINX Ingress Controller running
# - TLS certificates configured
# - Resource quotas applied
#
# Author: Ultimate Trading System Team
# Version: 1.0
# Date: 2026-02-01
###############################################################################

set -e

BOLD='\033[1m'
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

FAILED_CHECKS=0
TOTAL_CHECKS=0

###############################################################################
# Helper Functions
###############################################################################

print_header() {
    echo ""
    echo -e "${BOLD}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo -e "${BOLD}$1${NC}"
    echo -e "${BOLD}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo ""
}

check_pass() {
    echo -e "${GREEN}✓${NC} $1"
    TOTAL_CHECKS=$((TOTAL_CHECKS + 1))
}

check_fail() {
    echo -e "${RED}✗${NC} $1"
    FAILED_CHECKS=$((FAILED_CHECKS + 1))
    TOTAL_CHECKS=$((TOTAL_CHECKS + 1))
}

check_warn() {
    echo -e "${YELLOW}⚠${NC} $1"
    TOTAL_CHECKS=$((TOTAL_CHECKS + 1))
}

###############################################################################
# Validation Functions
###############################################################################

validate_cluster() {
    print_header "Validating Kubernetes Cluster"

    # Check kubectl
    if command -v kubectl &> /dev/null; then
        check_pass "kubectl is installed"
    else
        check_fail "kubectl is not installed"
        return 1
    fi

    # Check cluster access
    if kubectl cluster-info &> /dev/null; then
        check_pass "kubectl can connect to cluster"
    else
        check_fail "Cannot connect to Kubernetes cluster"
        return 1
    fi

    # Detect cluster type
    CONTEXT=$(kubectl config current-context 2>/dev/null)
    if [[ "$CONTEXT" == "docker-desktop" ]]; then
        check_pass "Docker Desktop Kubernetes detected"
    elif [[ "$CONTEXT" == "minikube" ]]; then
        check_pass "minikube detected"
    else
        check_warn "Unknown Kubernetes context: $CONTEXT"
    fi

    # Check nodes
    NODE_COUNT=$(kubectl get nodes --no-headers 2>/dev/null | wc -l)
    if [ "$NODE_COUNT" -ge 1 ]; then
        check_pass "Cluster has $NODE_COUNT node(s)"
    else
        check_fail "No nodes found in cluster"
    fi
}

validate_namespaces() {
    print_header "Validating Namespaces"

    REQUIRED_NAMESPACES=("development" "staging" "production")

    for NS in "${REQUIRED_NAMESPACES[@]}"; do
        if kubectl get namespace "$NS" &> /dev/null; then
            check_pass "Namespace '$NS' exists"
        else
            check_fail "Namespace '$NS' not found"
        fi
    done

    # Check resource quotas
    for NS in "${REQUIRED_NAMESPACES[@]}"; do
        if kubectl get resourcequota -n "$NS" &> /dev/null 2>&1; then
            QUOTA_COUNT=$(kubectl get resourcequota -n "$NS" --no-headers 2>/dev/null | wc -l)
            if [ "$QUOTA_COUNT" -gt 0 ]; then
                check_pass "Resource quota configured for '$NS'"
            else
                check_warn "No resource quota found for '$NS'"
            fi
        else
            check_warn "Could not check resource quota for '$NS'"
        fi
    done
}

validate_ingress_controller() {
    print_header "Validating NGINX Ingress Controller"

    # Check namespace
    if kubectl get namespace ingress-nginx &> /dev/null; then
        check_pass "ingress-nginx namespace exists"
    else
        check_fail "ingress-nginx namespace not found"
        return 1
    fi

    # Check deployment
    NGINX_PODS=$(kubectl get pods -n ingress-nginx -l app.kubernetes.io/name=ingress-nginx --no-headers 2>/dev/null | wc -l)
    if [ "$NGINX_PODS" -gt 0 ]; then
        check_pass "NGINX Ingress Controller pods found ($NGINX_PODS)"
    else
        check_fail "NGINX Ingress Controller pods not found"
    fi

    # Check running status
    RUNNING_PODS=$(kubectl get pods -n ingress-nginx -l app.kubernetes.io/name=ingress-nginx --no-headers 2>/dev/null | grep "Running" | wc -l)
    if [ "$RUNNING_PODS" -gt 0 ]; then
        check_pass "NGINX Ingress Controller is running ($RUNNING_PODS pod(s))"
    else
        check_fail "NGINX Ingress Controller is not running"
    fi

    # Check service
    if kubectl get svc ingress-nginx-controller -n ingress-nginx &> /dev/null; then
        check_pass "NGINX Ingress Controller service exists"

        # Check service type
        SVC_TYPE=$(kubectl get svc ingress-nginx-controller -n ingress-nginx -o jsonpath='{.spec.type}' 2>/dev/null)
        if [ "$SVC_TYPE" = "NodePort" ]; then
            check_pass "Service type is NodePort (correct for local)"

            # Get ports
            HTTP_PORT=$(kubectl get svc ingress-nginx-controller -n ingress-nginx -o jsonpath='{.spec.ports[?(@.name=="http")].nodePort}' 2>/dev/null)
            HTTPS_PORT=$(kubectl get svc ingress-nginx-controller -n ingress-nginx -o jsonpath='{.spec.ports[?(@.name=="https")].nodePort}' 2>/dev/null)

            echo ""
            echo "   HTTP:  http://localhost:$HTTP_PORT"
            echo "   HTTPS: https://localhost:$HTTPS_PORT"
        else
            check_warn "Service type is $SVC_TYPE (expected: NodePort)"
        fi
    else
        check_fail "NGINX Ingress Controller service not found"
    fi
}

validate_tls() {
    print_header "Validating TLS Certificates"

    NAMESPACES=("development" "staging" "production")
    SECRET_NAME="tls-local-cert"

    for NS in "${NAMESPACES[@]}"; do
        if kubectl get secret "$SECRET_NAME" -n "$NS" &> /dev/null 2>&1; then
            check_pass "TLS secret exists in '$NS'"
        else
            check_warn "No TLS secret found in '$NS' (run generate-tls.sh)"
        fi
    done
}

###############################################################################
# Main Execution
###############################################################################

main() {
    print_header "Local K8s Cluster Validation"

    echo "This script validates the local development environment:"
    echo "  ✓ Kubernetes cluster accessibility"
    echo "  ✓ Namespaces (development, staging, production)"
    echo "  ✓ NGINX Ingress Controller"
    echo "  ✓ TLS certificates"
    echo ""

    validate_cluster
    validate_namespaces
    validate_ingress_controller
    validate_tls

    # Final summary
    print_header "Validation Summary"

    if [ "$FAILED_CHECKS" -eq 0 ]; then
        echo -e "${GREEN}${BOLD}✓ ALL CHECKS PASSED${NC}"
        echo ""
        echo "Total checks: $TOTAL_CHECKS"
        echo -e "Passed: ${GREEN}$((TOTAL_CHECKS - FAILED_CHECKS))${NC}"
        echo -e "Failed: ${GREEN}0${NC}"
        echo ""
        echo -e "${GREEN}Local environment ready for development!${NC}"
        exit 0
    else
        echo -e "${RED}${BOLD}✗ VALIDATION FAILED${NC}"
        echo ""
        echo "Total checks: $TOTAL_CHECKS"
        echo -e "Passed: ${GREEN}$((TOTAL_CHECKS - FAILED_CHECKS))${NC}"
        echo -e "Failed: ${RED}$FAILED_CHECKS${NC}"
        echo ""
        echo "Please fix the failed checks before proceeding."
        echo "Run './setup-local.sh' to set up the environment."
        exit 1
    fi
}

main "$@"
