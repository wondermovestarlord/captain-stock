# Kubernetes Infrastructure - Ultimate Trading System

> **TASK-001: Setup Kubernetes cluster and base infrastructure**
>
> Version: 1.0
> Date: 2026-02-01
> Status: Production Ready

---

## Overview

This directory contains Kubernetes manifests and scripts for deploying the Ultimate Trading System infrastructure.

### Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     Kubernetes Cluster                       │
│                        (3 Nodes)                             │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  ┌────────────────────────────────────────────────────┐    │
│  │ Node 1: Master + Worker                            │    │
│  │ - Control Plane                                    │    │
│  │ - NGINX Ingress Controller                         │    │
│  │ - Application Pods (FastAPI)                       │    │
│  └────────────────────────────────────────────────────┘    │
│                                                              │
│  ┌────────────────────────────────────────────────────┐    │
│  │ Node 2: Worker                                     │    │
│  │ - Application Pods (FastAPI)                       │    │
│  │ - Celery Workers                                   │    │
│  │ - PostgreSQL Primary                               │    │
│  └────────────────────────────────────────────────────┘    │
│                                                              │
│  ┌────────────────────────────────────────────────────┐    │
│  │ Node 3: Worker                                     │    │
│  │ - Application Pods (FastAPI)                       │    │
│  │ - Celery Workers                                   │    │
│  │ - PostgreSQL Replica                               │    │
│  └────────────────────────────────────────────────────┘    │
│                                                              │
└─────────────────────────────────────────────────────────────┘
```

### Components

| Component | Version | Purpose |
|-----------|---------|---------|
| **Kubernetes** | 1.28+ | Container orchestration |
| **NGINX Ingress Controller** | v1.10.0 | Load balancing, SSL termination |
| **cert-manager** | v1.14.0 | Automated SSL/TLS certificate management |
| **Let's Encrypt** | ACME v2 | Free SSL certificates |

---

## Directory Structure

```
infra/k8s/
├── cluster/
│   ├── cluster-topology.yaml       # Cluster architecture and node configuration
│   └── namespaces.yaml             # Namespace definitions (production, staging, monitoring)
├── ingress/
│   ├── nginx-ingress.yaml          # NGINX Ingress Controller
│   └── certificate.yaml            # cert-manager + Let's Encrypt
├── scripts/
│   ├── validate-cluster.sh         # AC validation script
│   └── deploy.sh                   # Deployment automation script
└── README.md                       # This file
```

---

## Prerequisites

### Required Tools

1. **kubectl** (v1.28+)
   ```bash
   # Install on Linux
   curl -LO "https://dl.k8s.io/release/$(curl -L -s https://dl.k8s.io/release/stable.txt)/bin/linux/amd64/kubectl"
   sudo install -o root -g root -m 0755 kubectl /usr/local/bin/kubectl

   # Verify
   kubectl version --client
   ```

2. **Kubernetes Cluster**
   - AWS EKS, GCP GKE, Azure AKS, or self-hosted
   - 3 nodes minimum
   - Each node: 4 vCPU, 16GB RAM, 100GB SSD

3. **Cluster Admin Access**
   ```bash
   # Verify access
   kubectl cluster-info
   kubectl get nodes
   ```

---

## Quick Start

### Option 1: One-Command Deployment

```bash
# Deploy all components
cd infra/k8s/scripts
./deploy.sh
```

### Option 2: Step-by-Step Deployment

#### Step 1: Deploy Namespaces

```bash
kubectl apply -f cluster/namespaces.yaml

# Verify
kubectl get namespaces production staging monitoring
```

#### Step 2: Deploy NGINX Ingress Controller

```bash
kubectl apply -f ingress/nginx-ingress.yaml

# Wait for pods to be ready (2-3 minutes)
kubectl wait --for=condition=Ready pods \
  -l app.kubernetes.io/name=ingress-nginx \
  -n ingress-nginx \
  --timeout=300s

# Verify
kubectl get pods,svc -n ingress-nginx
```

**Expected Output:**
```
NAME                                            READY   STATUS    RESTARTS   AGE
pod/ingress-nginx-controller-5f6b8c9d7b-abcde   1/1     Running   0          2m
pod/ingress-nginx-controller-5f6b8c9d7b-fghij   1/1     Running   0          2m

NAME                                         TYPE           EXTERNAL-IP      PORT(S)
service/ingress-nginx-controller             LoadBalancer   203.0.113.10     80:31234/TCP,443:31235/TCP
```

#### Step 3: Deploy cert-manager

```bash
# Install cert-manager CRDs
kubectl apply -f https://github.com/cert-manager/cert-manager/releases/download/v1.14.0/cert-manager.yaml

# Wait for cert-manager (2-3 minutes)
kubectl wait --for=condition=Ready pods \
  -l app.kubernetes.io/instance=cert-manager \
  -n cert-manager \
  --timeout=300s

# Apply ClusterIssuers and Certificates
kubectl apply -f ingress/certificate.yaml

# Verify
kubectl get pods -n cert-manager
kubectl get clusterissuer
```

**Expected Output:**
```
NAME                  READY   AGE
letsencrypt-prod      True    30s
letsencrypt-staging   True    30s
selfsigned-issuer     True    30s
```

#### Step 4: Validate Deployment

```bash
./scripts/validate-cluster.sh
```

**Expected Output:**
```
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Validation Summary
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
✓ ALL CHECKS PASSED
Total checks: 15
Passed: 15
Failed: 0

TASK-001 Acceptance Criteria: PASSED
```

---

## Acceptance Criteria Validation

### AC 1: K8s cluster operational with 3 nodes ✓

```bash
kubectl get nodes
```

**Expected:**
- 3 nodes in `Ready` state
- Kubernetes version 1.28+

### AC 2: NGINX Ingress Controller installed ✓

```bash
kubectl get pods -n ingress-nginx
kubectl get svc -n ingress-nginx ingress-nginx-controller
```

**Expected:**
- NGINX Ingress Controller pods running
- LoadBalancer service with external IP

### AC 3: SSL/TLS 1.3 certificates configured ✓

```bash
kubectl get clusterissuer
kubectl get certificates --all-namespaces
```

**Expected:**
- ClusterIssuers created (letsencrypt-prod, letsencrypt-staging)
- TLS 1.3 enforced in NGINX ConfigMap

### AC 4: Namespaces created ✓

```bash
kubectl get namespaces production staging monitoring
```

**Expected:**
- All 3 namespaces exist
- Resource quotas and limit ranges applied

### AC 5: kubectl access configured ✓

```bash
kubectl cluster-info
kubectl auth can-i create deployments --all-namespaces
```

**Expected:**
- Cluster accessible
- Admin permissions configured

---

## Configuration

### TLS 1.3 Enforcement

TLS 1.3 is enforced in the NGINX Ingress Controller:

```yaml
# ingress/nginx-ingress.yaml
data:
  ssl-protocols: "TLSv1.3"
  ssl-ciphers: "TLS_AES_128_GCM_SHA256:TLS_AES_256_GCM_SHA384:TLS_CHACHA20_POLY1305_SHA256"
```

Verify:
```bash
kubectl get configmap ingress-nginx-controller -n ingress-nginx -o yaml | grep ssl-protocols
```

### Rate Limiting

Default rate limit: 100 requests per minute per IP

```yaml
# ingress/nginx-ingress.yaml
data:
  limit-req-status-code: "429"
  limit-conn-status-code: "429"
```

Override per Ingress:
```yaml
metadata:
  annotations:
    nginx.ingress.kubernetes.io/limit-rps: "100"
    nginx.ingress.kubernetes.io/limit-rpm: "100"
```

### Resource Quotas

Production namespace limits:
- CPU: 20 cores (request), 40 cores (limit)
- Memory: 40GB (request), 80GB (limit)
- Pods: 100 max
- PVCs: 20 max

View quotas:
```bash
kubectl get resourcequota -n production
kubectl describe resourcequota production-quota -n production
```

---

## SSL/TLS Certificate Management

### Automatic Certificate Issuance

Certificates are automatically issued by cert-manager using Let's Encrypt.

**Example Ingress with TLS:**

```yaml
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: my-app-ingress
  namespace: production
  annotations:
    cert-manager.io/cluster-issuer: "letsencrypt-prod"
    nginx.ingress.kubernetes.io/ssl-protocols: "TLSv1.3"
spec:
  ingressClassName: nginx
  tls:
  - hosts:
    - trading.example.com
    secretName: my-app-tls-secret  # Auto-created by cert-manager
  rules:
  - host: trading.example.com
    http:
      paths:
      - path: /
        pathType: Prefix
        backend:
          service:
            name: my-app-service
            port:
              number: 8000
```

### Certificate Renewal

Certificates are automatically renewed 30 days before expiration.

**Monitor certificate status:**
```bash
kubectl get certificates --all-namespaces
kubectl describe certificate trading-system-tls -n production
```

**Certificate events:**
```bash
kubectl get events -n production --field-selector involvedObject.kind=Certificate
```

---

## Troubleshooting

### NGINX Ingress Controller not starting

```bash
# Check pod logs
kubectl logs -n ingress-nginx -l app.kubernetes.io/name=ingress-nginx

# Common issues:
# 1. Port 80/443 already in use
# 2. Insufficient permissions
# 3. Image pull errors

# Restart controller
kubectl rollout restart deployment ingress-nginx-controller -n ingress-nginx
```

### LoadBalancer IP pending

```bash
# Check service status
kubectl get svc ingress-nginx-controller -n ingress-nginx

# Cloud provider may take 5-10 minutes to assign IP
# For local clusters (minikube, kind), use NodePort instead:
kubectl patch svc ingress-nginx-controller -n ingress-nginx -p '{"spec":{"type":"NodePort"}}'
```

### cert-manager certificate not issued

```bash
# Check certificate status
kubectl describe certificate trading-system-tls -n production

# Check cert-manager logs
kubectl logs -n cert-manager -l app=cert-manager

# Common issues:
# 1. DNS not pointing to LoadBalancer IP
# 2. Firewall blocking port 80 (HTTP-01 challenge)
# 3. Rate limit exceeded (use staging issuer)

# Manual verification
kubectl describe certificaterequest -n production
kubectl describe order -n production
```

### Namespace stuck in "Terminating" state

```bash
# Force delete namespace
kubectl get namespace production -o json | jq '.spec.finalizers = []' | kubectl replace --raw "/api/v1/namespaces/production/finalize" -f -
```

---

## Maintenance

### Update NGINX Ingress Controller

```bash
# Update image version in nginx-ingress.yaml
# Then apply
kubectl apply -f ingress/nginx-ingress.yaml

# Rolling update (zero downtime)
kubectl rollout status deployment ingress-nginx-controller -n ingress-nginx
```

### Update cert-manager

```bash
# Update to new version
kubectl apply -f https://github.com/cert-manager/cert-manager/releases/download/v1.15.0/cert-manager.yaml

# Verify
kubectl get pods -n cert-manager
```

### Backup and Restore

**Backup cluster configuration:**
```bash
# Backup all resources
kubectl get all --all-namespaces -o yaml > cluster-backup.yaml

# Backup namespaces
kubectl get namespace -o yaml > namespaces-backup.yaml

# Backup certificates
kubectl get certificates --all-namespaces -o yaml > certificates-backup.yaml
```

**Restore:**
```bash
kubectl apply -f cluster-backup.yaml
```

---

## Security Best Practices

### Network Policies

Network policies are configured to:
- Deny inter-namespace traffic by default
- Allow ingress from NGINX Ingress Controller
- Allow monitoring from monitoring namespace

```bash
# View network policies
kubectl get networkpolicy -n production
```

### RBAC

Ensure least-privilege access:
```bash
# View service accounts
kubectl get sa --all-namespaces

# Audit permissions
kubectl auth can-i --list --as=system:serviceaccount:production:default
```

### Secret Management

Store sensitive data in Kubernetes Secrets:
```bash
# Create secret for database credentials
kubectl create secret generic db-credentials \
  --from-literal=username=admin \
  --from-literal=password='P@ssw0rd!' \
  -n production

# Use in pod
# env:
# - name: DB_PASSWORD
#   valueFrom:
#     secretKeyRef:
#       name: db-credentials
#       key: password
```

---

## Monitoring

### Metrics

NGINX Ingress Controller exposes Prometheus metrics:

```bash
# Port-forward to metrics endpoint
kubectl port-forward -n ingress-nginx svc/ingress-nginx-controller-metrics 10254:10254

# Access metrics
curl http://localhost:10254/metrics
```

### cert-manager Metrics

```bash
# Port-forward to cert-manager metrics
kubectl port-forward -n cert-manager svc/cert-manager 9402:9402

# Access metrics
curl http://localhost:9402/metrics
```

---

## Next Steps

After infrastructure deployment, proceed with:

1. **TASK-002**: Setup PostgreSQL 15 + TimescaleDB database
2. **TASK-003**: Setup Redis 7.0 with Sentinel
3. **TASK-024**: Setup monitoring stack (Prometheus + Grafana + Sentry)
4. **TASK-025**: Setup CI/CD pipeline (GitHub Actions)

---

## Support

### Useful Commands

```bash
# Get all resources
kubectl get all --all-namespaces

# Describe node
kubectl describe node <node-name>

# View logs
kubectl logs -f <pod-name> -n <namespace>

# Execute shell in pod
kubectl exec -it <pod-name> -n <namespace> -- /bin/bash

# Get events
kubectl get events --all-namespaces --sort-by='.lastTimestamp'

# Resource usage
kubectl top nodes
kubectl top pods --all-namespaces
```

### References

- [Kubernetes Documentation](https://kubernetes.io/docs/)
- [NGINX Ingress Controller](https://kubernetes.github.io/ingress-nginx/)
- [cert-manager Documentation](https://cert-manager.io/docs/)
- [Let's Encrypt](https://letsencrypt.org/docs/)

---

**Document Version**: 1.0
**Last Updated**: 2026-02-01
**Author**: Ultimate Trading System Team
