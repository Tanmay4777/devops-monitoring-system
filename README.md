# DevOps Monitoring & Alerting System

A complete, containerized system monitoring and alerting solution built with **Python, Bash, Linux, SQLite, Streamlit, Plotly, Prometheus, Grafana, and Docker**.

## Key Features
- **Aesthetic Live Dashboard (`app.py`):** Real-time CPU, Memory, Disk, and HTTP Endpoint health monitoring with interactive gauge charts and alert banners.
- **Automated Alerting & Logging:** Logs metrics and threshold breaches into a local SQLite database (`metrics_history.db`).
- **Bash Automation (`scripts/health_check.sh`):** Lightweight Linux script for cron-based CLI health checks and logging.
- **Full Observability Stack (`docker-compose.yml`):** Ready-to-run **Prometheus**, **Node Exporter**, **Grafana**, and **Dashboard** stack with alert rules.
- **CI/CD Pipeline:** GitHub Actions workflow validates Python, Bash syntax, and builds the Docker image on every push.

## Quick Run (Dashboard Only)
```bash
pip install -r requirements.txt
streamlit run app.py
```

## Full Stack with Docker Compose
```bash
docker compose up --build
```
- **Dashboard:** `http://localhost:8501`
- **Prometheus:** `http://localhost:9090`
- **Grafana:** `http://localhost:3000` (default login: `admin` / `admin`)
