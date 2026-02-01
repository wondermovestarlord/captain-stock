#!/bin/bash
# Ultimate Trading System - Teardown Script
# 로컬 개발 환경 정리

set -e

echo "=== Ultimate Trading System - Teardown ==="

read -p "Are you sure you want to delete the minikube cluster? (y/N) " -n 1 -r
echo

if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo "Stopping and deleting minikube cluster..."
    minikube stop
    minikube delete
    echo "✅ Cluster deleted"
else
    echo "Cancelled"
fi
