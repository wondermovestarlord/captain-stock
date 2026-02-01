#!/bin/bash

###############################################################################
# TLS Certificate Generation Script
#
# Purpose: Generate TLS certificates for local development
# Options:
#   --mkcert       : Generate locally-trusted certificates using mkcert
#   --self-signed  : Generate self-signed certificates using openssl
#
# Usage:
#   ./generate-tls.sh --mkcert      # Recommended
#   ./generate-tls.sh --self-signed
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

METHOD=""

###############################################################################
# Parse arguments
###############################################################################

while [[ $# -gt 0 ]]; do
  case $1 in
    --mkcert)
      METHOD="mkcert"
      shift
      ;;
    --self-signed)
      METHOD="self-signed"
      shift
      ;;
    *)
      echo "Unknown option: $1"
      echo "Usage: $0 [--mkcert|--self-signed]"
      exit 1
      ;;
  esac
done

if [ -z "$METHOD" ]; then
    echo "Usage: $0 [--mkcert|--self-signed]"
    exit 1
fi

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
# Certificate Generation Functions
###############################################################################

generate_mkcert() {
    print_header "Generating TLS Certificates with mkcert"

    if ! command -v mkcert &> /dev/null; then
        print_error "mkcert is not installed"
        echo ""
        echo "Install mkcert:"
        echo "  macOS:  brew install mkcert"
        echo "  Linux:  wget -O mkcert https://github.com/FiloSottile/mkcert/releases/latest/download/mkcert-v*-linux-amd64"
        echo "          chmod +x mkcert && sudo mv mkcert /usr/local/bin/"
        echo ""
        echo "After installation, run: mkcert -install"
        exit 1
    fi

    # Create temp directory
    TEMP_DIR=$(mktemp -d)
    cd "$TEMP_DIR"

    print_success "Generating certificates for localhost and trading.local"

    # Generate certificate
    mkcert \
        localhost \
        127.0.0.1 \
        ::1 \
        trading.local \
        *.trading.local

    # Rename files
    mv localhost+4.pem tls.crt
    mv localhost+4-key.pem tls.key

    print_success "Certificates generated in $TEMP_DIR"

    # Apply to Kubernetes
    apply_to_kubernetes "$TEMP_DIR"

    # Cleanup
    cd - > /dev/null
    rm -rf "$TEMP_DIR"

    print_success "Certificate generation complete"
    echo ""
    echo "Browsers will trust these certificates (no 'Not Secure' warning)."
    echo ""
    echo "To add custom domains, edit /etc/hosts:"
    echo "  127.0.0.1 trading.local api.trading.local"
}

generate_self_signed() {
    print_header "Generating Self-Signed TLS Certificates"

    # Create temp directory
    TEMP_DIR=$(mktemp -d)
    cd "$TEMP_DIR"

    print_success "Generating self-signed certificate for localhost"

    # Generate private key
    openssl genrsa -out tls.key 2048

    # Generate certificate
    openssl req -new -x509 -sha256 \
        -key tls.key \
        -out tls.crt \
        -days 365 \
        -subj "/C=US/ST=State/L=City/O=TradingSystem/CN=localhost" \
        -addext "subjectAltName=DNS:localhost,DNS:trading.local,DNS:*.trading.local,IP:127.0.0.1"

    print_success "Self-signed certificate generated in $TEMP_DIR"

    # Apply to Kubernetes
    apply_to_kubernetes "$TEMP_DIR"

    # Cleanup
    cd - > /dev/null
    rm -rf "$TEMP_DIR"

    print_warn "Certificate generation complete"
    echo ""
    echo "NOTE: Browsers will show 'Not Secure' warning for self-signed certificates."
    echo "For trusted certificates, use: ./generate-tls.sh --mkcert"
    echo ""
}

apply_to_kubernetes() {
    local CERT_DIR=$1

    print_header "Applying Certificates to Kubernetes"

    # Create/update secrets in each namespace
    NAMESPACES=("development" "staging" "production")

    for NS in "${NAMESPACES[@]}"; do
        # Check if namespace exists
        if ! kubectl get namespace "$NS" &> /dev/null; then
            print_warn "Namespace '$NS' does not exist, skipping"
            continue
        fi

        # Delete existing secret if it exists
        if kubectl get secret tls-local-cert -n "$NS" &> /dev/null 2>&1; then
            kubectl delete secret tls-local-cert -n "$NS"
        fi

        # Create new secret
        kubectl create secret tls tls-local-cert \
            --cert="$CERT_DIR/tls.crt" \
            --key="$CERT_DIR/tls.key" \
            -n "$NS"

        print_success "TLS secret created in namespace '$NS'"
    done
}

###############################################################################
# Main Execution
###############################################################################

main() {
    if [ "$METHOD" = "mkcert" ]; then
        generate_mkcert
    elif [ "$METHOD" = "self-signed" ]; then
        generate_self_signed
    fi

    echo ""
    echo "Example Ingress with TLS:"
    echo ""
    echo "apiVersion: networking.k8s.io/v1"
    echo "kind: Ingress"
    echo "metadata:"
    echo "  name: my-app-ingress"
    echo "  namespace: development"
    echo "spec:"
    echo "  ingressClassName: nginx"
    echo "  tls:"
    echo "  - hosts:"
    echo "    - trading.local"
    echo "    secretName: tls-local-cert"
    echo "  rules:"
    echo "  - host: trading.local"
    echo "    http:"
    echo "      paths:"
    echo "      - path: /"
    echo "        pathType: Prefix"
    echo "        backend:"
    echo "          service:"
    echo "            name: my-app-service"
    echo "            port:"
    echo "              number: 8000"
    echo ""
}

main "$@"
