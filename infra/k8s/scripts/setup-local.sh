#!/bin/bash
# Ultimate Trading System - Local K8s Setup Script
# minikube 클러스터 설정 및 기본 인프라 구축

set -e

echo "=== Ultimate Trading System - Local K8s Setup ==="

# 1. minikube 상태 확인
echo "[1/5] Checking minikube status..."
if ! minikube status > /dev/null 2>&1; then
    echo "Starting minikube cluster..."
    minikube start --driver=docker --cpus=4 --memory=8192 --kubernetes-version=v1.28.0
else
    echo "minikube is already running"
fi

# 2. NGINX Ingress 활성화
echo "[2/5] Enabling NGINX Ingress..."
minikube addons enable ingress

# 3. Namespace 생성
echo "[3/5] Creating namespaces..."
kubectl apply -f ../base/namespaces.yaml

# 4. /etc/hosts 설정 안내
echo "[4/5] Host configuration required:"
MINIKUBE_IP=$(minikube ip)
echo "Add to /etc/hosts:"
echo "$MINIKUBE_IP trading.local"

# 5. 상태 확인
echo "[5/5] Verifying cluster status..."
kubectl get nodes
kubectl get namespaces | grep -E "development|staging|production|monitoring"

echo ""
echo "=== Setup Complete ==="
echo "Next steps:"
echo "1. Add '$MINIKUBE_IP trading.local' to /etc/hosts"
echo "2. Deploy PostgreSQL: kubectl apply -f ../postgres/"
echo "3. Deploy Redis: kubectl apply -f ../redis/"
