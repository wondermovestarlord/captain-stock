# Ultimate Trading System - Infrastructure

> 로컬 개발 및 프로덕션 배포를 위한 인프라 설정

## 디렉토리 구조

```
infra/
├── k8s/
│   ├── base/                 # 공통 K8s 리소스
│   │   ├── namespaces.yaml   # 환경별 네임스페이스
│   │   └── kustomization.yaml
│   ├── local/                # 로컬 개발 환경 (minikube)
│   │   ├── ingress-config.yaml
│   │   └── kustomization.yaml
│   └── scripts/
│       ├── setup-local.sh    # 로컬 환경 설정
│       ├── validate-cluster.sh # AC 검증
│       └── teardown.sh       # 환경 정리
└── docker/
    └── docker-compose.dev.yaml  # K8s 없이 개발 시 사용
```

## 로컬 개발 환경 (minikube)

### 사전 요구사항

- Docker 20.10+
- kubectl 1.28+
- minikube 1.30+

### 설정

```bash
# 1. 클러스터 시작
minikube start --driver=docker --cpus=4 --memory=8192 --kubernetes-version=v1.28.0

# 2. Ingress 활성화
minikube addons enable ingress

# 3. Namespace 생성
kubectl apply -f k8s/base/namespaces.yaml

# 4. 호스트 설정
echo "$(minikube ip) trading.local" | sudo tee -a /etc/hosts
```

### 검증

```bash
./k8s/scripts/validate-cluster.sh
```

### 정리

```bash
./k8s/scripts/teardown.sh
```

## Namespace 구조

| Namespace | 용도 |
|-----------|------|
| development | 개발 환경 |
| staging | 스테이징 테스트 |
| production | 프로덕션 배포 |
| monitoring | 모니터링 (Prometheus, Grafana) |

## 다음 단계

1. PostgreSQL + TimescaleDB 배포 (TASK-002)
2. Redis + Sentinel 배포 (TASK-003)
3. Backend API 배포 (TASK-005+)
4. Frontend 배포 (TASK-016+)
