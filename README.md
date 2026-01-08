# AI Microservices Platform (Inference at Scale)

Production-style microservices platform with FastAPI services for NLP sentiment analysis, vision classification, and recommendations, fronted by an API gateway with auth and rate limiting.

## Architecture (High-Level)
- Gateway routes requests, injects `request_id`, enforces API key and rate limits, and returns consistent errors.
- NLP and Vision services support optional Redis caching with TTL.
- Reco service stores user history in SQLite.
- Prometheus metrics exposed by every service.

See `docs/architecture.md` for a Mermaid diagram.

## Services
- **gateway-service**: `/nlp/predict`, `/vision/predict`, `/reco/recommend`
- **nlp-service**: sentiment analysis, `/predict`, `/healthz`, `/readyz`, `/metrics`
- **vision-service**: image classification, `/predict`, `/healthz`, `/readyz`, `/metrics`
- **reco-service**: popularity + history recommendations, `/recommend`, `/healthz`, `/readyz`, `/metrics`

## Local Run (Docker Compose)
1) From `C:\Users\krish\Downloads\DEVOPS`:

```powershell
docker compose --env-file .env.example up --build
```

2) Gateway endpoints (API key default `devkey`):

```powershell
# NLP
curl -X POST http://localhost:8080/nlp/predict -H "Content-Type: application/json" -H "X-API-Key: devkey" -d '{"text":"I love this platform"}'

# Vision (base64 example)
curl -X POST http://localhost:8080/vision/predict -H "Content-Type: application/json" -H "X-API-Key: devkey" -d '{"image_base64":"iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR4nGMAAQAABQABDQottAAAAABJRU5ErkJggg=="}'

# Reco
curl -X POST http://localhost:8080/reco/recommend -H "Content-Type: application/json" -H "X-API-Key: devkey" -d '{"user_id":"u1","history":["item-1"],"limit":5}'
```

3) Direct service endpoints (optional):
```powershell
curl http://localhost:8001/healthz
curl http://localhost:8002/healthz
curl http://localhost:8003/healthz
```

## Kubernetes (Minikube)
1) Start Minikube:

```powershell
minikube start
```

2) Build and load images (placeholder registry in manifests):

```powershell
# Build images locally
docker build -t gateway-service:local ./services/gateway-service
docker build -t nlp-service:local ./services/nlp-service
docker build -t vision-service:local ./services/vision-service
docker build -t reco-service:local ./services/reco-service

# Load into Minikube
minikube image load gateway-service:local
minikube image load nlp-service:local
minikube image load vision-service:local
minikube image load reco-service:local
```

3) Apply manifests:

```powershell
kubectl apply -f k8s/gateway
kubectl apply -f k8s/nlp
kubectl apply -f k8s/vision
kubectl apply -f k8s/reco
```

4) Enable ingress (if needed):

```powershell
minikube addons enable ingress
```

5) Add hosts (Windows hosts file) for local ingress tests:
```
127.0.0.1 gateway.ai.local
127.0.0.1 nlp.ai.local
127.0.0.1 vision.ai.local
127.0.0.1 reco.ai.local
```

## CI/CD (GitHub Actions)
Each service has a workflow that runs lint + unit tests, builds a Docker image, runs Trivy scan, pushes to a registry, and applies K8s manifests. Fill in registry and kubeconfig secrets:
- `REGISTRY_USER`
- `REGISTRY_PASSWORD`
- `REGISTRY`
- `KUBE_CONFIG` (base64-encoded kubeconfig)

Workflows live in `.github/workflows/`.

## Monitoring
- Prometheus scrape config: `monitoring/prometheus.yml`
- Optional Grafana dashboard: `monitoring/grafana-dashboard.json`

Local monitoring:
```powershell
docker compose -f docker-compose.yml -f monitoring/docker-compose.monitoring.yml up --build
```
Then open:
- Prometheus: http://localhost:9090
- Grafana: http://localhost:3000 (admin/admin)

Kubernetes (optional): install the Prometheus stack (e.g., kube-prometheus) and ensure services are scraped via the `prometheus.io` annotations.

## Autoscaling (K8s)
Each service has an HPA (min 2, max 10) based on CPU. To observe scaling:
```powershell
kubectl get hpa
kubectl top pods
```
Run the load test to generate traffic:
```powershell
python scripts/load_test.py --base-url http://localhost:8080 --endpoint /nlp/predict
```

## Tests
```powershell
pip install -r services/gateway-service/requirements.txt
pytest services/gateway-service/tests

pip install -r services/nlp-service/requirements.txt
pytest services/nlp-service/tests

pip install -r services/vision-service/requirements.txt
pytest services/vision-service/tests

pip install -r services/reco-service/requirements.txt
pytest services/reco-service/tests
```
