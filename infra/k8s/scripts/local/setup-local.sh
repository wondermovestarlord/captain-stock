#!/bin/bash

###############################################################################
# Local Kubernetes Setup Script
#
# Purpose: One-command setup for local development environment
# - Detect Docker Desktop K8s or minikube
# - Deploy namespaces
# - Deploy NGINX Ingress Controller
# - Generate and apply TLS certificates
# - Validate deployment
#
# Usage:
#   ./setup-local.sh
#   ./setup-local.sh --skip-tls    # Skip TLS certificate generation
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
BLUE='\033[0;34m'
NC='\033[0m' # No Color

SKIP_TLS=false

###############################################################################
# Parse arguments
###############################################################################

while [[ $# -gt 0 ]]; do
  case $1 in
    --skip-tls)
      SKIP_TLS=true
      shift
      ;;
    *)
      echo "Unknown option: $1"
      echo "Usage: $0 [--skip-tls]"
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
    echo -e "${BLUE}==>${NC} ${BOLD}$1${NC}"
}

print_success() {
    echo -e "${GREEN}✓${NC} $1"
}

print_error() {
    echo -e "${RED}✗${NC} $1"
}

print_warn() {
    echo -e "${YELLOW}⚠${NC} $1"
}

###############################################################################
# Main Execution
###############################################################################

print_header "Local Kubernetes Setup - Ultimate Trading System"

echo "This script will set up your local Kubernetes environment:"
echo "  • Create namespaces (development, staging, production)"
echo "  • Deploy NGINX Ingress Controller (NodePort)"
echo "  • Generate TLS certificates"
echo "  • Apply resource quotas"
echo ""

# Step 1: Detect Kubernetes environment
print_step "Step 1: Detecting Kubernetes environment"

if ! command -v kubectl &> /dev/null; then
    print_error "kubectl is not installed"
    echo "Please install kubectl first: https://kubernetes.io/docs/tasks/tools/"
    exit 1
fi

print_success "kubectl is installed"

if ! kubectl cluster-info &> /dev/null; then
    print_error "Cannot connect to Kubernetes cluster"
    echo ""
    echo "Please ensure either Docker Desktop Kubernetes or minikube is running:"
    echo "  • Docker Desktop: Settings → Kubernetes → Enable Kubernetes"
    echo "  • minikube: minikube start"
    exit 1
fi

print_success "Connected to Kubernetes cluster"

CONTEXT=$(kubectl config current-context)
echo "   Current context: $CONTEXT"

# Detect cluster type
if [[ "$CONTEXT" == "docker-desktop" ]]; then
    CLUSTER_TYPE="Docker Desktop"
elif [[ "$CONTEXT" == "minikube" ]]; then
    CLUSTER_TYPE="minikube"
else
    CLUSTER_TYPE="Unknown ($CONTEXT)"
fi

echo "   Cluster type: $CLUSTER_TYPE"

# Step 2: Deploy Namespaces
print_step "Step 2: Creating namespaces"

cd "$(dirname "$0")/../.."
BASE_DIR=$(pwd)

kubectl apply -f "$BASE_DIR/local/namespaces.yaml"

sleep 2

if kubectl get namespace development staging production &> /dev/null; then
    print_success "Namespaces created successfully"
else
    print_error "Failed to create namespaces"
    exit 1
fi

# Step 3: Deploy NGINX Ingress Controller
print_step "Step 3: Deploying NGINX Ingress Controller"

kubectl apply -f "$BASE_DIR/local/ingress-nginx-local.yaml"

print_warn "Waiting for NGINX Ingress Controller to be ready (this may take 2-3 minutes)..."

if kubectl wait --for=condition=Ready pods \
    -l app.kubernetes.io/name=ingress-nginx \
    -n ingress-nginx \
    --timeout=300s &> /dev/null; then
    print_success "NGINX Ingress Controller is ready"
else
    print_warn "NGINX Ingress Controller may still be starting"
    echo "   Check status: kubectl get pods -n ingress-nginx"
fi

# Get NodePort ports
HTTP_PORT=$(kubectl get svc ingress-nginx-controller -n ingress-nginx -o jsonpath='{.spec.ports[?(@.name=="http")].nodePort}')
HTTPS_PORT=$(kubectl get svc ingress-nginx-controller -n ingress-nginx -o jsonpath='{.spec.ports[?(@.name=="https")].nodePort}')

echo "   HTTP Port: $HTTP_PORT"
echo "   HTTPS Port: $HTTPS_PORT"
echo "   Access: http://localhost:$HTTP_PORT or https://localhost:$HTTPS_PORT"

# Step 4: Generate and apply TLS certificates
if [ "$SKIP_TLS" = false ]; then
    print_step "Step 4: Generating TLS certificates"

    cd "$BASE_DIR/scripts/local"
    if [ -x "./generate-tls.sh" ]; then
        if command -v mkcert &> /dev/null; then
            ./generate-tls.sh --mkcert
            print_success "TLS certificates generated with mkcert (trusted)"
        else
            print_warn "mkcert not found, using self-signed certificates"
            ./generate-tls.sh --self-signed
            print_warn "Browsers will show 'Not Secure' warning for self-signed certificates"
        fi
    else
        print_warn "TLS generation script not found, applying default certificates"
        kubectl apply -f "$BASE_DIR/local/tls-selfsigned.yaml"
    fi
else
    print_step "Step 4: Skipping TLS certificate generation"
fi

# Step 5: Validate deployment
print_step "Step 5: Validating deployment"

sleep 2

cd "$BASE_DIR/scripts/local"
if [ -x "./validate-local.sh" ]; then
    ./validate-local.sh
else
    print_warn "Validation script not found, skipping validation"
fi

# Final Summary
print_header "Setup Complete!"

echo -e "${GREEN}${BOLD}✓ Local Kubernetes environment is ready!${NC}"
echo ""
echo "Next steps:"
echo "  1. Access applications via http://localhost:$HTTP_PORT"
echo "  2. Deploy your first application to 'development' namespace"
echo "  3. Create an Ingress resource to expose your service"
echo ""
echo "Useful commands:"
echo "  kubectl get all -n development           # List all resources"
echo "  kubectl logs -f deployment/my-app -n development  # View logs"
echo "  kubectl describe pod <pod-name> -n development    # Debug pods"
echo ""
echo "Documentation:"
echo "  See infra/k8s/local/README.md for detailed usage guide"
echo ""

exit 0
