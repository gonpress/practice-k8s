# FastAPI Load Testing Project

이 프로젝트는 FastAPI 애플리케이션을 Kubernetes에 배포하고 JMeter를 통한 부하테스트를 위한 간단한 예제입니다.

## 프로젝트 구조

```
.
├── app.py                    # FastAPI 애플리케이션
├── Dockerfile               # Docker 이미지 빌드 파일
├── requirements.txt         # Python 의존성
├── fastapi-deployment.yaml  # Kubernetes Deployment 설정
├── fastapi-service.yaml     # Kubernetes Service 설정
├── fastapi-hpa.yaml         # Kubernetes HPA 설정
└── README.md               # 이 파일
```

## 애플리케이션 개요

- **엔드포인트**: `/echo/{text}`
- **기능**: 입력된 텍스트를 받아 CPU 집약적인 계산(천만번 반복)을 수행한 후 결과를 반환
- **목적**: CPU 부하를 생성하여 오토스케일링 테스트

## 사전 준비사항

### 1. Minikube 설치 및 시작

#### macOS (Homebrew 사용)
```bash
# Minikube 설치
brew install minikube

# Docker Desktop 또는 VirtualBox 설치 (Minikube 드라이버로 사용)
brew install --cask docker

# Minikube 시작
minikube start

# Minikube 상태 확인
minikube status
```

#### Linux
```bash
# Minikube 다운로드 및 설치
curl -LO https://storage.googleapis.com/minikube/releases/latest/minikube-linux-amd64
sudo install minikube-linux-amd64 /usr/local/bin/minikube

# Minikube 시작
minikube start

# Minikube 상태 확인
minikube status
```

#### Windows
```bash
# Chocolatey를 통한 설치
choco install minikube

# 또는 직접 다운로드
# https://minikube.sigs.k8s.io/docs/start/

# Minikube 시작
minikube start

# Minikube 상태 확인
minikube status
```

### 2. Metrics Server 활성화 (HPA 사용을 위해 필수)
```bash
minikube addons enable metrics-server
```

### 3. Docker 환경 설정
```bash
# Minikube의 Docker 환경 사용
eval $(minikube docker-env)
```

## 빠른 시작

### 1. Docker 이미지 빌드

```bash
docker build -t fastapi-test:latest .
```

### 2. Kubernetes 배포

#### 기본 배포
```bash
# Deployment 생성
kubectl apply -f fastapi-deployment.yaml

# Service 생성
kubectl apply -f fastapi-service.yaml
```

#### HPA(Horizontal Pod Autoscaler) 설정
CPU 사용률 70% 초과 시 최대 5개 pod까지 자동 스케일링:

```bash
# HPA 생성
kubectl autoscale deployment fastapi-deployment --cpu-percent=70 --min=1 --max=5

# 또는 YAML 파일로 생성 (권장)
kubectl apply -f fastapi-hpa.yaml
```

### 3. 배포 확인

```bash
# Pod 상태 확인
kubectl get pods

# Service 확인
kubectl get services

# HPA 상태 확인
kubectl get hpa

# 상세 정보 확인
kubectl describe hpa fastapi-deployment
```

### 4. 애플리케이션 접근

#### 방법 1: Minikube Service (추천)
```bash
# 모든 서비스 확인 및 접근
minikube service --all

# 특정 서비스만 접근 (브라우저 자동 열림)
minikube service fastapi-service

# URL만 출력 (브라우저 열지 않음)
minikube service fastapi-service --url

# 테스트 요청
curl $(minikube service fastapi-service --url)/echo/hello
```

#### 방법 2: 포트 포워딩
```bash
# 로컬에서 포트 포워딩
kubectl port-forward service/fastapi-service 8000:80

# 테스트 요청 (다른 터미널에서)
curl http://localhost:8000/echo/hello
```

## 부하 테스트

### JMeter를 이용한 부하 테스트
1. JMeter에서 HTTP Request 샘플러 생성
2. 대상 URL: `http://localhost:8000/echo/test`
3. 스레드 수와 반복 횟수를 조정하여 부하 생성
4. `kubectl get hpa` 명령어로 스케일링 상태 모니터링

### 스케일링 모니터링
```bash
# 실시간 HPA 상태 확인
kubectl get hpa -w

# Pod 상태 실시간 확인
kubectl get pods -w

# 리소스 사용량 확인 (metrics-server 필요)
kubectl top pods
kubectl top nodes
```

## 정리

### Kubernetes 리소스 삭제
```bash
# 모든 리소스 삭제
kubectl delete -f fastapi-hpa.yaml
kubectl delete -f fastapi-service.yaml
kubectl delete -f fastapi-deployment.yaml

# 또는 한번에 삭제
kubectl delete deployment,service,hpa -l app=fastapi
```

### Minikube 정지 및 삭제
```bash
# Minikube 정지
minikube stop

# Minikube 완전 삭제 (선택사항)
minikube delete
```

## 주의사항

- Kubernetes 클러스터에 metrics-server가 설치되어 있어야 HPA가 정상 작동합니다
- Docker 이미지를 로컬에서 빌드한 경우 `imagePullPolicy: Never` 설정이 필요합니다
- 실제 운영환경에서는 이미지를 레지스트리에 푸시하여 사용하는 것을 권장합니다