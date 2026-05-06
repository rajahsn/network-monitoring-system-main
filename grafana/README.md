# Grafana Integration (Live)

This project exposes live Prometheus metrics at `/metrics`.

## Run Grafana + Prometheus

```bash
cd grafana
docker compose up -d
```

Services:
- Grafana: `http://localhost:3000` (admin/admin123)
- Prometheus: `http://localhost:9090`

Prometheus is preconfigured to scrape the Flask app at `http://host.docker.internal:5000/metrics`.

## Provisioned Assets

- Datasource: `provisioning/datasources/datasource.yml`
- Dashboard provider: `provisioning/dashboards/dashboard.yml`
- Dashboard JSON: `dashboards/netguard-overview.json`

## Available Prometheus Metrics

- `netguard_total_traffic`
- `netguard_active_users`
- `netguard_active_ips`
- `netguard_blocked_ips`
- `netguard_recent_alerts`
- `netguard_cpu_load_percent`
- `netguard_memory_load_percent`
