#!/bin/bash

###############################################################################
# Local Kubernetes Teardown Script
#
# Purpose: Clean up local development environment
# - Delete all resources in development/staging/production namespaces
# - Remove NGINX Ingress Controller
# - Optionally delete namespaces
#
# Usage:
#   ./teardown.sh                  # Remove all resources and namespaces
#   ./teardown.sh --keep-namespaces  # Keep namespaces, remove apps only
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

KEEP_NAMESPACES=false

###############################################################################
# Parse arguments
###############################################################################

while [[ $# -gt 0 ]]; do
  case $1 in
    --keep-namespaces)
      KEEP_NAMESPACES=true
      shift
      ;;
    *)
      echo "Unknown option: $1"
      echo "Usage: $0 [--keep-namespaces]"
      exit 1
      ;;
  esac
done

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

print_step() {
    echo -e "${YELLOW}==>${NC} ${BOLD}$1${NC}"
}

print_success() {
    echo -e "${GREEN}✓${NC} $1"
}

print_warn() {
    echo -e "${YELLOW}⚠${NC} $1"
}

###############################################################################
# Main Execution
###############################################################################

print_header "Local Kubernetes Teardown"

echo "This script will remove local Kubernetes resources."
echo ""

if [ "$KEEP_NAMESPACES" = true ]; then
    echo "Mode: Keep namespaces, remove applications only"
else
    echo "Mode: Remove all resources including namespaces"
fi

echo ""
read -p "Are you sure you want to proceed? [y/N] " -n 1 -r
echo ""

if [[ ! $REPLY =~ ^[Yy]$ ]]; then
    echo "Teardown cancelled."
    exit 0
fi

# Step 1: Delete resources in application namespaces
print_step "Step 1: Deleting resources in application namespaces"

NAMESPACES=("development" "staging" "production")

for NS in "${NAMESPACES[@]}"; do
    if kubectl get namespace "$NS" &> /dev/null; then
        echo ""
        echo "Deleting resources in namespace: $NS"

        # Delete all resources except resource quotas and limit ranges
        kubectl delete all --all -n "$NS" --ignore-not-found=true
        kubectl delete ingress --all -n "$NS" --ignore-not-found=true
        kubectl delete pvc --all -n "$NS" --ignore-not-found=true
        kubectl delete configmap --all -n "$NS" --ignore-not-found=true

        # Delete TLS secrets
        kubectl delete secret tls-local-cert -n "$NS" --ignore-not-found=true

        print_success "Deleted resources in namespace '$NS'"
    else
        print_warn "Namespace '$NS' does not exist, skipping"
    fi
done

# Step 2: Delete NGINX Ingress Controller
print_step "Step 2: Removing NGINX Ingress Controller"

if kubectl get namespace ingress-nginx &> /dev/null; then
    kubectl delete namespace ingress-nginx --ignore-not-found=true

    # Wait for namespace deletion
    echo "Waiting for ingress-nginx namespace to be deleted..."
    kubectl wait --for=delete namespace/ingress-nginx --timeout=60s || true

    # Clean up cluster-wide resources
    kubectl delete clusterrole ingress-nginx --ignore-not-found=true
    kubectl delete clusterrolebinding ingress-nginx --ignore-not-found=true
    kubectl delete ingressclass nginx --ignore-not-found=true

    print_success "NGINX Ingress Controller removed"
else
    print_warn "NGINX Ingress Controller not found, skipping"
fi

# Step 3: Delete namespaces (if not keeping)
if [ "$KEEP_NAMESPACES" = false ]; then
    print_step "Step 3: Deleting namespaces"

    for NS in "${NAMESPACES[@]}"; do
        if kubectl get namespace "$NS" &> /dev/null; then
            kubectl delete namespace "$NS" --ignore-not-found=true
            print_success "Deleted namespace '$NS'"
        fi
    done

    echo "Waiting for namespaces to be deleted..."
    for NS in "${NAMESPACES[@]}"; do
        kubectl wait --for=delete namespace/"$NS" --timeout=60s || true
    done
else
    print_step "Step 3: Keeping namespaces (as requested)"
fi

# Final Summary
print_header "Teardown Complete"

if [ "$KEEP_NAMESPACES" = true ]; then
    echo -e "${GREEN}✓ All applications removed from namespaces${NC}"
    echo ""
    echo "Namespaces still exist:"
    kubectl get namespaces development staging production 2>/dev/null || echo "  (none)"
else
    echo -e "${GREEN}✓ All resources and namespaces removed${NC}"
fi

echo ""
echo "To set up the environment again, run:"
echo "  cd infra/k8s/scripts/local && ./setup-local.sh"
echo ""

exit 0
