# Architecture Diagram

```mermaid
flowchart LR
  client[Client] --> gateway[Gateway Service]
  gateway --> nlp[NLP Service]
  gateway --> vision[Vision Service]
  gateway --> reco[Reco Service]
  nlp --> redis[(Redis Cache)]
  vision --> redis
  reco --> sqlite[(SQLite)]
  gateway --> prometheus[(Prometheus)]
  nlp --> prometheus
  vision --> prometheus
  reco --> prometheus
  prometheus --> grafana[Grafana]
```

This platform uses a gateway for routing, request tracking, auth, and rate limiting. Each service exposes Prometheus metrics. Redis is optional for caching NLP and Vision responses, and SQLite stores user history for recommendations.
