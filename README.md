# AccuKnox DevOps Trainee Assessment (Problem Statement 1 & 2)

This repository contains complete solutions for both problem statements of the AccuKnox DevOps Trainee Assessment:

- **Problem Statement 1 (`problem-statement-1/`):** Containerization, Kubernetes deployment, GitHub Actions CI/CD pipeline, and TLS/HTTPS configuration for the **Wisecow** application.
- **Problem Statement 2 (`problem-statement-2/`):** Python automation scripts for System Health Monitoring and Application Health Checking.

## Repository Structure

```text
accuknox-devops-assignment/
├── .github/
│   └── workflows/
│       └── ci-cd.yml              # GitHub Actions CI pipeline for Docker build & push
├── problem-statement-1/
│   ├── k8s/
│   │   ├── deployment.yaml        # Kubernetes Deployment manifest (2 replicas)
│   │   ├── service.yaml           # Kubernetes Service manifest (port 4499)
│   │   └── ingress.yaml           # NGINX Ingress manifest with TLS termination
│   ├── Dockerfile                 # Docker build configuration for Wisecow
│   └── wisecow.sh                 # Wisecow application script
├── problem-statement-2/
│   ├── system_health.py           # System Health Monitoring script
│   └── app_health_checker.py      # Application Health Checker script
├── screenshots/                   # Execution proof screenshots
├── .gitignore                     # Ignores local TLS keys/certs and .log files
├── LICENSE
└── README.md
```

## Prerequisites

- Docker Desktop (with Kubernetes enabled)
- `kubectl` CLI
- OpenSSL (for generating self-signed TLS certificates)
- Docker Hub account (`arpitku202`)
- Python 3 with `psutil` and `requests`

---

## 1. Dockerization & Local Testing (Problem Statement 1)

The `Dockerfile` inside `problem-statement-1/` packages `wisecow.sh` along with its required dependencies (`cowsay`, `fortune`, `netcat`) and exposes port `4499`.

### Build and Run Locally

```bash
# Build the Docker image
docker build -t wisecow-app:v1 ./problem-statement-1

# Run the container locally
docker run -d -p 4499:4499 --name wisecow-test wisecow-app:v1
```

Verify in the browser at `http://localhost:4499` (each refresh displays a new fortune quote with the ASCII cow).

### Tag and Push to Docker Hub

```bash
docker tag wisecow-app:v1 arpitku202/wisecow-app:v1
docker login
docker push arpitku202/wisecow-app:v1
```

**Docker Hub Image:** `arpitku202/wisecow-app:v1` (and `latest` via CI/CD)

---

## 2. Kubernetes Deployment

The application is deployed to a local Kubernetes cluster (Docker Desktop `kind` cluster) with 2 replicas for high availability.

### Apply Manifests

```bash
# Ensure kubectl is pointing to the local cluster
kubectl config use-context docker-desktop

# Deploy the application and service
kubectl apply -f problem-statement-1/k8s/deployment.yaml
kubectl apply -f problem-statement-1/k8s/service.yaml
```

### Verify Resources

```bash
kubectl get deployments
kubectl get pods
kubectl get svc
```

### Access via Port-Forwarding

```bash
kubectl port-forward svc/wisecow-service 4499:4499
```

Open `http://localhost:4499` to verify the running Kubernetes service.

---

## 3. CI/CD Pipeline (GitHub Actions)

The workflow file at `.github/workflows/ci-cd.yml` automates building and pushing the Docker image from `./problem-statement-1` whenever changes are pushed to the `main` branch.

### Workflow Highlights
- **Trigger:** `push` to `main` branch.
- **Steps:** Checks out code, logs into Docker Hub using GitHub Repository Secrets (`DOCKERHUB_USERNAME` and `DOCKERHUB_TOKEN`), and builds/pushes `arpitku202/wisecow-app:latest` along with the commit SHA tag using `context: ./problem-statement-1` and `file: ./problem-statement-1/Dockerfile`.
- **Note on Continuous Deployment (Challenge Goal):** Because the Kubernetes cluster runs locally on Docker Desktop, cloud-hosted GitHub Actions runners (`ubuntu-latest`) cannot reach the local cluster directly without a cloud cluster or a configured self-hosted runner. In a cloud Kubernetes setup (such as EKS/GKE/AKS) or with a self-hosted runner, a `kubectl apply -f problem-statement-1/k8s/` job can be chained directly after the image push step.

---

## 4. TLS / HTTPS Implementation (Challenge Goal)

Secure HTTPS access is implemented using the **NGINX Ingress Controller** and a Kubernetes TLS Secret backed by a self-signed certificate.

### Setup Steps

1. **Generate a self-signed TLS certificate** (excluded from Git via `.gitignore` so private keys are never committed):
   ```bash
   openssl req -x509 -nodes -days 365 -newkey rsa:2048 \
     -keyout tls.key -out tls.crt \
     -subj "/CN=wisecow.local/O=wisecow" \
     -addext "subjectAltName=DNS:wisecow.local"
   ```

2. **Create the Kubernetes TLS Secret:**
   ```bash
   kubectl create secret tls wisecow-tls --cert=tls.crt --key=tls.key
   ```

3. **Install the NGINX Ingress Controller:**
   ```bash
   kubectl apply -f [https://raw.githubusercontent.com/kubernetes/ingress-nginx/main/deploy/static/provider/cloud/deploy.yaml](https://raw.githubusercontent.com/kubernetes/ingress-nginx/main/deploy/static/provider/cloud/deploy.yaml)
   kubectl get pods -n ingress-nginx
   ```

4. **Apply the Ingress Resource:**
   ```bash
   kubectl apply -f problem-statement-1/k8s/ingress.yaml
   kubectl get ingress
   ```

### Verify HTTPS & TLS Certificate

Forward the Ingress Controller's HTTPS port (`443`) to a local port (e.g., `9443`):

```bash
kubectl port-forward -n ingress-nginx svc/ingress-nginx-controller 9443:443
```

In a second terminal, verify the TLS certificate and HTTPS response:

```bash
# Verify certificate subject and issuer (CN=wisecow.local)
echo Q | openssl s_client -connect 127.0.0.1:9443 -servername wisecow.local 2>/dev/null | openssl x509 -noout -subject -issuer

# Verify HTTPS response from Wisecow
curl -ik --resolve wisecow.local:9443:127.0.0.1 [https://wisecow.local:9443](https://wisecow.local:9443)
```

---

## 5. Proof of Execution (Problem Statement 1)

### Wisecow Application Running
![Wisecow App](screenshots/wisecow-app.png)

### Kubernetes Deployment & Running Pods
![Kubernetes Status](screenshots/k8s-status.png)

### TLS / HTTPS Verification
![TLS Certificate](screenshots/tls-cert.png)

![HTTPS 200 Status](screenshots/tls-status.png)

![HTTPS Wisecow Output](screenshots/tls-response.png)

### GitHub Actions CI Pipeline
![GitHub Actions](screenshots/github-actions.png)

---

## 6. Problem Statement 2 – Automation Scripts

Two Python automation scripts are implemented under the `problem-statement-2/` directory.

### Prerequisites

```bash
pip install psutil requests
```

### 1. System Health Monitoring Script (`problem-statement-2/system_health.py`)

Monitors CPU usage, memory usage, disk space, and total running processes. Logs alerts to both the console and `system_health.log` whenever any metric crosses the 80% threshold.

```bash
python problem-statement-2/system_health.py
```

### 2. Application Health Checker (`problem-statement-2/app_health_checker.py`)

Checks HTTP/HTTPS endpoints and reports whether each application is **UP** (HTTP 2xx/3xx) or **DOWN** (HTTP 4xx/5xx or unreachable). Logs results to both the console and `app_health.log`.

```bash
python problem-statement-2/app_health_checker.py
```

### Execution Proof

![Problem Statement 2 Output](screenshots/ps2-scripts.png)
![Problem Statement 2 Output 2](screenshots/ps2-scripts-2.png)