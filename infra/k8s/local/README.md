# Local Development Kubernetes Setup

> **Environment**: Docker Desktop Kubernetes / minikube
> **Purpose**: Paper Trading MVP Development and Testing
> **Version**: 1.0
> **Date**: 2026-02-01

---

## Overview

This directory contains Kubernetes manifests optimized for **local development** using Docker Desktop Kubernetes or minikube. Unlike the production setup (3-node cluster with cloud LoadBalancer), this configuration is designed for single-machine development.

### Key Differences from Production

| Aspect | Production | Local Development |
|--------|------------|-------------------|
| **Cluster** | 3-node cloud cluster | Docker Desktop K8s / minikube |
| **Ingress Service** | LoadBalancer | NodePort |
| **SSL/TLS** | Let's Encrypt | Self-signed / mkcert |
| **Namespaces** | production, staging, monitoring | development, staging, production |
| **Resource Limits** | 20 CPU / 40GB RAM | 2 CPU / 4GB RAM |
| **Storage** | Cloud PV (AWS EBS, GCE PD) | hostPath / local-path |

---

## Prerequisites

### Option 1: Docker Desktop Kubernetes

**Recommended for**: macOS, Windows

1. Install Docker Desktop
   - macOS: https://docs.docker.com/desktop/install/mac-install/
   - Windows: https://docs.docker.com/desktop/install/windows-install/

2. Enable Kubernetes
   ```
   Docker Desktop → Settings → Kubernetes → Enable Kubernetes → Apply & Restart
   ```

3. Verify Installation
   ```bash
   kubectl cluster-info
   kubectl get nodes
   ```

   **Expected Output:**
   ```
   NAME             STATUS   ROLES           AGE   VERSION
   docker-desktop   Ready    control-plane   5d    v1.28.2
   ```

### Option 2: minikube

**Recommended for**: Linux, or advanced users

1. Install minikube
   ```bash
   # Linux
   curl -LO https://storage.googleapis.com/minikube/releases/latest/minikube-linux-amd64
   sudo install minikube-linux-amd64 /usr/local/bin/minikube

   # macOS
   brew install minikube
   ```

2. Start minikube
   ```bash
   minikube start --cpus=4 --memory=8192 --disk-size=50g
   ```

3. Verify
   ```bash
   kubectl get nodes
   ```

### Required Tools

- **kubectl** (v1.28+)
- **mkcert** (for local TLS - optional but recommended)
  ```bash
  # macOS
  brew install mkcert
  mkcert -install

  # Linux
  sudo apt install libnss3-tools
  wget -O mkcert https://github.com/FiloSottile/mkcert/releases/latest/download/mkcert-v*-linux-amd64
  chmod +x mkcert
  sudo mv mkcert /usr/local/bin/
  mkcert -install
  ```

---

## Quick Start

### 1. Deploy Local Infrastructure

```bash
cd infra/k8s/scripts/local
./setup-local.sh
```

This script will:
1. Create namespaces (development, staging, production)
2. Deploy NGINX Ingress Controller (NodePort)
3. Generate self-signed TLS certificates
4. Apply resource quotas
5. Validate deployment

**Estimated Time**: 3-5 minutes

### 2. Verify Deployment

```bash
./validate-local.sh
```

**Expected Output:**
```
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Local K8s Cluster Validation
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

✓ Docker Desktop Kubernetes detected
✓ kubectl configured
✓ Namespaces created (3)
✓ NGINX Ingress Controller running
✓ TLS certificates configured
✓ Resource quotas applied

Local environment ready for development!
```

### 3. Access Applications

Once you deploy your applications, access them via:

- **HTTP**: http://localhost:30080
- **HTTPS**: https://localhost:30443
- **API**: https://localhost:30443/api

---

## Directory Structure

```
infra/k8s/local/
├── README.md                      # This file
├── namespaces.yaml                # Local namespaces (development, staging, production)
├── ingress-nginx-local.yaml       # NGINX Ingress (NodePort for local)
├── tls-selfsigned.yaml            # Self-signed TLS certificates
├── resource-quotas-local.yaml     # Reduced resource limits
└── kustomization.yaml             # Kustomize overlay
```

```
infra/k8s/scripts/local/
├── setup-local.sh                 # One-command local setup
├── validate-local.sh              # Validation script
├── generate-tls.sh                # TLS certificate generation
└── teardown.sh                    # Cleanup script
```

---

## Step-by-Step Setup

### Step 1: Create Namespaces

```bash
kubectl apply -f infra/k8s/local/namespaces.yaml
```

**Verify:**
```bash
kubectl get namespaces development staging production
```

### Step 2: Deploy NGINX Ingress Controller

```bash
kubectl apply -f infra/k8s/local/ingress-nginx-local.yaml
```

**Wait for pods to be ready (2-3 minutes):**
```bash
kubectl wait --for=condition=Ready pods \
  -l app.kubernetes.io/name=ingress-nginx \
  -n ingress-nginx \
  --timeout=300s
```

**Verify:**
```bash
kubectl get pods,svc -n ingress-nginx
```

**Expected:**
```
NAME                                       READY   STATUS    RESTARTS   AGE
ingress-nginx-controller-xxxxx-yyyyy       1/1     Running   0          2m

NAME                                     TYPE        CLUSTER-IP      EXTERNAL-IP   PORT(S)
service/ingress-nginx-controller         NodePort    10.96.123.45    <none>        80:30080/TCP,443:30443/TCP
```

**Access Points:**
- HTTP: http://localhost:30080
- HTTPS: https://localhost:30443

### Step 3: Generate TLS Certificates

**Option A: Using mkcert (Recommended)**

```bash
cd infra/k8s/scripts/local
./generate-tls.sh --mkcert
```

This creates locally-trusted certificates.

**Option B: Self-Signed Certificates**

```bash
./generate-tls.sh --self-signed
```

**Apply certificates:**
```bash
kubectl apply -f infra/k8s/local/tls-selfsigned.yaml
```

### Step 4: Apply Resource Quotas

```bash
kubectl apply -f infra/k8s/local/resource-quotas-local.yaml
```

---

## Configuration

### NGINX Ingress NodePort

The NGINX Ingress Controller is configured as **NodePort** (not LoadBalancer) for local access:

```yaml
# infra/k8s/local/ingress-nginx-local.yaml
spec:
  type: NodePort
  ports:
    - name: http
      port: 80
      targetPort: 80
      nodePort: 30080    # http://localhost:30080
    - name: https
      port: 443
      targetPort: 443
      nodePort: 30443    # https://localhost:30443
```

### Local Domain Names (Optional)

Add to `/etc/hosts` (macOS/Linux) or `C:\Windows\System32\drivers\etc\hosts` (Windows):

```
127.0.0.1 trading.local
127.0.0.1 api.trading.local
127.0.0.1 staging.trading.local
```

Then access via:
- http://trading.local:30080
- https://trading.local:30443

### Resource Quotas (Local)

Reduced limits for local development:

```yaml
# Development namespace
requests.cpu: "2"        # 2 CPU cores
requests.memory: "4Gi"   # 4GB RAM
limits.cpu: "4"          # Burst to 4 cores
limits.memory: "8Gi"     # Burst to 8GB
pods: "30"               # Max 30 pods
```

---

## Development Workflow

### 1. Deploy Sample Application

```bash
kubectl create deployment hello-app \
  --image=gcr.io/google-samples/hello-app:1.0 \
  -n development

kubectl expose deployment hello-app \
  --port=8080 \
  --target-port=8080 \
  -n development
```

### 2. Create Ingress Route

```yaml
# hello-ingress.yaml
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: hello-ingress
  namespace: development
  annotations:
    nginx.ingress.kubernetes.io/ssl-redirect: "false"
spec:
  ingressClassName: nginx
  rules:
  - host: trading.local
    http:
      paths:
      - path: /hello
        pathType: Prefix
        backend:
          service:
            name: hello-app
            port:
              number: 8080
```

```bash
kubectl apply -f hello-ingress.yaml
```

### 3. Test Access

```bash
curl http://localhost:30080/hello
# Expected: Hello, world!
```

---

## Troubleshooting

### NGINX Ingress not accessible

```bash
# Check pod status
kubectl get pods -n ingress-nginx

# Check logs
kubectl logs -n ingress-nginx -l app.kubernetes.io/name=ingress-nginx

# Restart if needed
kubectl rollout restart deployment ingress-nginx-controller -n ingress-nginx
```

### Port already in use

If NodePort 30080/30443 are already in use:

**Option 1: Change NodePort**
Edit `ingress-nginx-local.yaml`:
```yaml
nodePort: 30081  # Use different port
```

**Option 2: Stop conflicting service**
```bash
# Find process using port
sudo lsof -i :30080
sudo lsof -i :30443

# Kill process (if safe)
kill <PID>
```

### Self-signed certificate warnings

Browser will show "Not Secure" for self-signed certificates.

**Solution**: Use mkcert instead:
```bash
cd infra/k8s/scripts/local
./generate-tls.sh --mkcert
```

### Pods in ImagePullBackOff

```bash
# Check image name
kubectl describe pod <pod-name> -n development

# Use local images (for development)
docker pull <image-name>

# For minikube, use minikube's Docker daemon
eval $(minikube docker-env)
docker build -t my-app:latest .
```

### Resource quota exceeded

```bash
# Check quota usage
kubectl describe resourcequota -n development

# Increase quota if needed
kubectl edit resourcequota development-quota -n development
```

---

## Cleanup

### Remove all resources

```bash
cd infra/k8s/scripts/local
./teardown.sh
```

This will:
1. Delete all deployments in development/staging/production namespaces
2. Remove NGINX Ingress Controller
3. Delete namespaces (optional)
4. Clean up TLS secrets

### Keep namespaces, remove apps only

```bash
./teardown.sh --keep-namespaces
```

---

## Migration to Production

When ready to deploy to production cluster:

1. Use production manifests from `infra/k8s/cluster/` and `infra/k8s/ingress/`
2. Change Ingress service type from NodePort to LoadBalancer
3. Replace self-signed certificates with Let's Encrypt
4. Increase resource quotas
5. Apply production security policies

See `infra/k8s/README.md` for production deployment guide.

---

## Useful Commands

```bash
# Get all resources in development namespace
kubectl get all -n development

# Port-forward a service
kubectl port-forward svc/my-service 8080:8080 -n development

# View logs
kubectl logs -f deployment/my-app -n development

# Execute shell in pod
kubectl exec -it pod/my-app-xxx -n development -- /bin/bash

# Get events
kubectl get events -n development --sort-by='.lastTimestamp'

# Resource usage
kubectl top nodes
kubectl top pods -n development
```

---

## Next Steps

After local infrastructure setup:

1. **TASK-002**: Setup PostgreSQL 15 + TimescaleDB (local)
2. **TASK-003**: Setup Redis 7.0 (local)
3. Develop and test FastAPI backend locally
4. Deploy to production when MVP is stable

---

**Document Version**: 1.0
**Last Updated**: 2026-02-01
**Author**: Ultimate Trading System Team
