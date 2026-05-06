from datetime import datetime, timedelta

from flask import Blueprint, Response, current_app, jsonify, request
from flask_login import current_user
from prometheus_client import CollectorRegistry, Gauge, generate_latest

from app.models.logs import AttackLog, NetworkLog
from app.services.network_monitor import get_dashboard_metrics


integration_bp = Blueprint("integration", __name__)


@integration_bp.get("/metrics")
def prometheus_metrics():
    registry = CollectorRegistry()

    total_traffic = Gauge("netguard_total_traffic", "Total captured network logs", registry=registry)
    active_ips = Gauge("netguard_active_ips", "Distinct active source IPs in last hour", registry=registry)
    active_users = Gauge("netguard_active_users", "Distinct authenticated users active in session window", registry=registry)
    blocked_ips = Gauge("netguard_blocked_ips", "Currently blocked IP addresses", registry=registry)
    active_alerts = Gauge("netguard_recent_alerts", "Attack alerts raised in the last hour", registry=registry)
    cpu_load = Gauge("netguard_cpu_load_percent", "Server CPU load percentage", registry=registry)
    memory_load = Gauge("netguard_memory_load_percent", "Server memory load percentage", registry=registry)

    metrics = get_dashboard_metrics()
    total_traffic.set(metrics["total_traffic"])
    active_ips.set(metrics["active_ips"])
    active_users.set(metrics["active_users"])
    blocked_ips.set(metrics["blocked_ips"])
    active_alerts.set(metrics["alerts"])
    cpu_load.set(metrics["cpu_load"])
    memory_load.set(metrics["memory_load"])

    payload = generate_latest(registry)
    return Response(payload, mimetype="text/plain; version=0.0.4")


@integration_bp.get("/integrations/grafana/traffic")
def grafana_traffic_series():
    if not _integration_authorized():
        return jsonify({"error": "Unauthorized integration request"}), 401

    try:
        minutes = min(max(int(request.args.get("minutes", 60)), 5), 1440)
    except ValueError:
        return jsonify({"error": "minutes must be an integer"}), 400

    start_time = datetime.utcnow() - timedelta(minutes=minutes)
    logs = (
        NetworkLog.query.filter(NetworkLog.timestamp >= start_time)
        .order_by(NetworkLog.timestamp.asc())
        .all()
    )

    bucket_map = {}
    for log in logs:
        key = log.timestamp.strftime("%Y-%m-%dT%H:%M:00Z")
        bucket_map[key] = bucket_map.get(key, 0) + 1

    return jsonify(
        {
            "series": [{"time": key, "requests": value} for key, value in bucket_map.items()],
            "count": len(bucket_map),
            "source": "NetGuard",
        }
    )


@integration_bp.get("/integrations/kibana/events")
def kibana_events():
    if not _integration_authorized():
        return jsonify({"error": "Unauthorized integration request"}), 401

    try:
        limit = min(max(int(request.args.get("limit", 200)), 1), 2000)
    except ValueError:
        return jsonify({"error": "limit must be an integer"}), 400

    logs = NetworkLog.query.order_by(NetworkLog.timestamp.desc()).limit(limit).all()
    alerts = AttackLog.query.order_by(AttackLog.created_at.desc()).limit(limit).all()

    events = []
    for log in logs:
        events.append(
            {
                "@timestamp": log.timestamp.isoformat() + "Z",
                "event": {"category": "network", "kind": "event", "outcome": "success" if log.status_code < 400 else "failure"},
                "source": {"ip": log.source_ip},
                "destination": {"ip": log.destination_ip},
                "http": {"request": {"method": log.method}, "response": {"status_code": log.status_code}},
                "url": {"path": log.path},
                "network": {"bytes": log.bytes_sent + log.bytes_received},
                "labels": {"notes": log.notes or ""},
            }
        )

    for alert in alerts:
        events.append(
            {
                "@timestamp": alert.created_at.isoformat() + "Z",
                "event": {"category": "intrusion_detection", "kind": "alert", "severity": alert.severity},
                "source": {"ip": alert.ip_address},
                "threat": {"technique": {"name": alert.attack_type}},
                "message": alert.description,
                "labels": {"event_count": alert.event_count, "is_blocked": alert.is_blocked},
            }
        )

    events.sort(key=lambda item: item["@timestamp"], reverse=True)
    return jsonify({"events": events[:limit], "count": min(len(events), limit)})


@integration_bp.get("/integrations/health")
def integrations_health():
    return jsonify(
        {
            "grafana": {
                "prometheus_metrics": "/metrics",
                "traffic_endpoint": "/integrations/grafana/traffic",
            },
            "kibana": {
                "events_endpoint": "/integrations/kibana/events",
            },
            "recommended_timeout_minutes": current_app.config.get("ACTIVE_SESSION_TIMEOUT_MINUTES", 15),
        }
    )


def _integration_authorized():
    if current_user.is_authenticated and current_user.role in {"admin", "security_analyst"}:
        return True

    provided_key = request.headers.get("X-Integration-Key") or request.args.get("integration_key")
    configured_key = current_app.config.get("INTEGRATION_API_KEY")
    return bool(provided_key and configured_key and provided_key == configured_key)
