# Real-Time Network Monitoring & Security Dashboard

Flask-based web application for network monitoring, threat detection, and role-based access.

## Features

- Real-time style dashboard updates (polling every 5 seconds)
- Automatic capture of incoming/outgoing request metadata
- Flask-Login based authentication with tracked active user sessions
- Threat detection for:
	- High request-rate (DDoS-like behavior)
	- Repeated failed login attempts
	- Unknown IP access (when allowlist is configured)
- Automatic IP blocking for medium/high severity alerts
- CSRF protection for form and state-changing browser API actions
- IP address validation for block and ingestion APIs
- Role-based access control:
	- admin: full access, user API access, block/unblock controls
	- security_analyst: logs + detection access
	- viewer: read-only dashboard
- Bootstrap 5 responsive UI:
	- Login page
	- Dashboard page
	- Admin panel

## Project Structure

```
app/
	models/
	routes/
	services/
	templates/
	static/
scripts/
database/
grafana/
kibana/
```

## Installation

1. Create and activate a Python virtual environment.
2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Run the app:

```bash
python run.py
```

The SQLite database is created automatically at `database/network_monitor.db`.

## Demo Users

- admin / admin123
- analyst / analyst123
- viewer / viewer123

## Core Endpoints

- `GET, POST /login`
- `POST /logout`
- `GET /dashboard-data`
- `GET /network-logs`
- `POST /detect-threat`
- `POST /block-ip`
- `GET /users`
- `POST /ingest-log` (requires `X-Ingest-Key`)
- `GET /metrics` (Prometheus datasource endpoint)
- `GET /integrations/grafana/traffic` (requires login with admin/analyst or `X-Integration-Key`)
- `GET /integrations/kibana/events` (requires login with admin/analyst or `X-Integration-Key`)

Alias API routes are also available under `/api/*` for key data endpoints.

## Security Notes

- Passwords are hashed using Werkzeug.
- Flask-WTF CSRF protection is enabled globally.
- Session cookies are hardened with HttpOnly and SameSite.
- Production secure cookies can be enabled with:
	- `SESSION_COOKIE_SECURE=1`
	- `REMEMBER_COOKIE_SECURE=1`
- Set strong integration keys in production:
	- `INTEGRATION_API_KEY`
	- `INGEST_API_KEY`

## Active Users Metric

`active_users` on the dashboard is now based on live authenticated sessions (`user_sessions` table) with a configurable timeout:

- `ACTIVE_SESSION_TIMEOUT_MINUTES` (default: 15)

## Data Collection & Scheduler

Generate synthetic network logs:

```bash
python scripts/data_collector.py
```

Run periodic threat detection scheduler:

```bash
python scripts/scheduler.py
```

## Grafana / Kibana

Live integration assets are available:

- `grafana/`
- `kibana/`

### Grafana

1. Start the Flask app on port 5000.
2. Run:

```bash
cd grafana
docker compose up -d
```

This provisions Prometheus + Grafana and loads a NetGuard dashboard from `grafana/dashboards/netguard-overview.json`.

### Kibana

1. Start Elasticsearch + Kibana.
2. Run Filebeat with `kibana/filebeat/filebeat-httpjson.yml`.
3. Import `kibana/index-pattern.json` and build visualizations on `netguard-events-*`.
