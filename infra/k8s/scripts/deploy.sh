#!/bin/bash

###############################################################################
# Kubernetes Cluster Deployment Script
#
# Purpose: Deploy Ultimate Trading System infrastructure on Kubernetes
# - Create namespaces
# - Install NGINX Ingress Controller
# - Install cert-manager
# - Configure SSL/TLS certificates
#
# Usage:
#   ./deploy.sh              # Deploy all components
#   ./deploy.sh --namespaces # Deploy namespaces only
#   ./deploy.sh --ingress    # Deploy NGINX Ingress only
#   ./deploy.sh --certs      # Deploy cert-manager only
#   ./deploy.sh --validate   # Validate deployment
#
# Prerequisites:
# - kubectl installed and configured
# - Cluster admin access
# - Internet connectivity for image pulls
#
# Author: Ultimate Trading System Team
# Version: 1.0
# Date: 2026-02-01
###############################################################################

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
K8S_DIR="$(dirname "$SCRIPT_DIR")"

BOLD='\033[1m'
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

###############################################################################
# Helper Functions
###############################################################################

print_header() {
    echo -e "\n${BOLD}${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo -e "${BOLD}${BLUE}$1${NC}"
    echo -e "${BOLD}${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}\n"
}

print_info() {
    echo -e "${BLUE}ℹ${NC} $1"
}

print_success() {
    echo -e "${GREEN}✓${NC} $1"
}

print_error() {
    echo -e "${RED}✗${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}⚠${NC} $1"
}

wait_for_pods() {
    local namespace=$1
    local label=$2
    local timeout=${3:-300}

    print_info "Waiting for pods in namespace '$namespace' with label '$label' (timeout: ${timeout}s)..."

    kubectl wait --for=condition=Ready pods \
        -l "$label" \
        -n "$namespace" \
        --timeout="${timeout}s" 2>/dev/null || {
        print_warning "Timeout waiting for pods. Checking status..."
        kubectl get pods -n "$namespace" -l "$label"
        return 1
    }

    print_success "Pods are ready"
}

###############################################################################
# Deployment Functions
###############################################################################

deploy_namespaces() {
    print_header "Deploying Namespaces"

    print_info "Creating namespaces: production, staging, monitoring"
    kubectl apply -f "$K8S_DIR/cluster/namespaces.yaml"

    print_success "Namespaces deployed successfully"

    echo -e "\n${BOLD}Namespace Status:${NC}"
    kubectl get namespaces production staging monitoring
}

deploy_nginx_ingress() {
    print_header "Deploying NGINX Ingress Controller"

    # Check if ingress-nginx namespace already exists
    if kubectl get namespace ingress-nginx &> /dev/null; then
        print_warning "ingress-nginx namespace already exists. Skipping creation."
    fi

    print_info "Applying NGINX Ingress Controller manifests..."
    kubectl apply -f "$K8S_DIR/ingress/nginx-ingress.yaml"

    print_info "Waiting for NGINX Ingress Controller to be ready (may take 2-3 minutes)..."
    sleep 10

    # Wait for controller pods
    wait_for_pods "ingress-nginx" "app.kubernetes.io/name=ingress-nginx" 300 || {
        print_error "NGINX Ingress Controller pods not ready"
        kubectl get pods -n ingress-nginx
        return 1
    }

    print_success "NGINX Ingress Controller deployed successfully"

    echo -e "\n${BOLD}Ingress Controller Status:${NC}"
    kubectl get pods,svc -n ingress-nginx

    # Get LoadBalancer external IP
    echo -e "\n${BOLD}LoadBalancer External IP:${NC}"
    kubectl get svc ingress-nginx-controller -n ingress-nginx -o jsonpath='{.status.loadBalancer.ingress[0].ip}{"\n"}' 2>/dev/null || \
    kubectl get svc ingress-nginx-controller -n ingress-nginx -o jsonpath='{.status.loadBalancer.ingress[0].hostname}{"\n"}' 2>/dev/null || \
    print_warning "LoadBalancer IP pending. It may take a few minutes to assign."
}

deploy_cert_manager() {
    print_header "Deploying cert-manager"

    # Check if cert-manager is already installed
    if kubectl get namespace cert-manager &> /dev/null; then
        print_warning "cert-manager namespace already exists. Checking installation..."
        if kubectl get deployment -n cert-manager cert-manager &> /dev/null; then
            print_info "cert-manager already installed. Skipping installation."
            kubectl get pods -n cert-manager
            return 0
        fi
    fi

    print_info "Installing cert-manager CRDs and controller..."

    # Install cert-manager using official manifest
    CERT_MANAGER_VERSION="v1.14.0"
    kubectl apply -f "https://github.com/cert-manager/cert-manager/releases/download/${CERT_MANAGER_VERSION}/cert-manager.yaml"

    print_info "Waiting for cert-manager to be ready (may take 2-3 minutes)..."
    sleep 20

    # Wait for cert-manager pods
    wait_for_pods "cert-manager" "app.kubernetes.io/instance=cert-manager" 300 || {
        print_error "cert-manager pods not ready"
        kubectl get pods -n cert-manager
        return 1
    }

    print_success "cert-manager deployed successfully"

    echo -e "\n${BOLD}cert-manager Status:${NC}"
    kubectl get pods -n cert-manager

    # Apply ClusterIssuers and Certificate resources
    print_info "Creating ClusterIssuers and Certificates..."
    kubectl apply -f "$K8S_DIR/ingress/certificate.yaml"

    sleep 5

    echo -e "\n${BOLD}ClusterIssuers:${NC}"
    kubectl get clusterissuer

    print_success "SSL/TLS certificates configured"
}

validate_deployment() {
    print_header "Validating Deployment"

    "$SCRIPT_DIR/validate-cluster.sh"
}

###############################################################################
# Main Execution
###############################################################################

show_usage() {
    echo "Usage: $0 [OPTIONS]"
    echo ""
    echo "Options:"
    echo "  --namespaces    Deploy namespaces only"
    echo "  --ingress       Deploy NGINX Ingress Controller only"
    echo "  --certs         Deploy cert-manager only"
    echo "  --validate      Validate deployment only"
    echo "  --all           Deploy all components (default)"
    echo "  --help          Show this help message"
    echo ""
    echo "Examples:"
    echo "  $0                  # Deploy everything"
    echo "  $0 --namespaces     # Deploy namespaces"
    echo "  $0 --validate       # Validate deployment"
}

main() {
    print_header "Ultimate Trading System - Kubernetes Deployment"

    # Check prerequisites
    if ! command -v kubectl &> /dev/null; then
        print_error "kubectl is not installed. Please install kubectl first."
        exit 1
    fi

    if ! kubectl cluster-info &> /dev/null; then
        print_error "Cannot connect to Kubernetes cluster. Please check your kubeconfig."
        exit 1
    fi

    print_success "kubectl is configured and cluster is accessible"

    # Parse arguments
    case "${1:-}" in
        --namespaces)
            deploy_namespaces
            ;;
        --ingress)
            deploy_nginx_ingress
            ;;
        --certs)
            deploy_cert_manager
            ;;
        --validate)
            validate_deployment
            ;;
        --all|"")
            deploy_namespaces
            deploy_nginx_ingress
            deploy_cert_manager
            validate_deployment
            ;;
        --help)
            show_usage
            exit 0
            ;;
        *)
            print_error "Unknown option: $1"
            show_usage
            exit 1
            ;;
    esac

    print_header "Deployment Complete"

    echo -e "${GREEN}${BOLD}✓ Infrastructure deployment successful!${NC}\n"

    echo "Next steps:"
    echo "  1. Update DNS records to point to LoadBalancer IP"
    echo "  2. Update domain names in certificate.yaml"
    echo "  3. Deploy application workloads (TASK-002, TASK-003)"
    echo "  4. Configure monitoring (TASK-024)"
    echo ""
    echo "Validation:"
    echo "  ./scripts/validate-cluster.sh"
    echo ""
}

main "$@"
