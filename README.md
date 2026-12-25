# Notes API - Fouad Abubakar (20232022828)

FastAPI app with Docker, GitHub Actions, Prometheus/Grafana and Loki.

## Run
    docker compose up --build -d
    sh traffic.sh

- API docs: http://localhost:8000/docs
- Prometheus: http://localhost:9090
- Grafana: http://localhost:3000 (first login admin / admin), dashboard "Notes API"

Log search (Grafana > Explore > Loki): `{job="notes-app", level="warning"}`

Stop with `docker compose down`.

## Test
    pip install -r requirements-dev.txt
    python -m pytest

## Architecture
```mermaid
flowchart LR
  Code --> GA[GitHub Actions] --> GHCR
  App -- metrics --> Prometheus --> Grafana
  App -- log file --> Alloy --> Loki --> Grafana
```
