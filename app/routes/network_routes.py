from flask import Blueprint, current_app, jsonify, request

from app.extensions import csrf, db
from app.models.logs import NetworkLog
from app.models.user import User
from app.services.ip_blocker import block_ip, unblock_ip
from app.services.network_monitor import (
	get_active_blocked_ips,
	get_dashboard_metrics,
	get_recent_attacks,
	get_recent_logs,
	get_recent_traffic_series,
	get_user_counts_by_role,
)
from app.services.threat_detection import detect_threats
from app.utils.auth import get_current_user, login_required, role_required
from app.utils.validators import parse_client_ip, validate_ip_address


network_bp = Blueprint("network", __name__)


@network_bp.get("/dashboard-data")
@login_required
def dashboard_data():
	metrics = get_dashboard_metrics()
	response = {
		"metrics": metrics,
		"traffic_series": get_recent_traffic_series(),
		"recent_logs": get_recent_logs(limit=20),
		"blocked_ips": get_active_blocked_ips(limit=20),
		"alerts": get_recent_attacks(limit=20),
		"users": get_user_counts_by_role(),
	}
	return jsonify(response)


@network_bp.get("/api/dashboard-data")
@login_required
def dashboard_data_api_alias():
	return dashboard_data()


@network_bp.get("/network-logs")
@login_required
@role_required("admin", "security_analyst")
def network_logs():
	try:
		limit = min(max(int(request.args.get("limit", 100)), 1), 500)
	except ValueError:
		return jsonify({"error": "limit must be an integer"}), 400
	return jsonify({"logs": get_recent_logs(limit=limit)})


@network_bp.get("/api/network-logs")
@login_required
@role_required("admin", "security_analyst")
def network_logs_api_alias():
	return network_logs()


@network_bp.post("/detect-threat")
@login_required
@role_required("admin", "security_analyst")
def detect_threat():
	auto_block = request.args.get("auto_block", "true").lower() != "false"
	alerts = detect_threats(auto_block=auto_block)
	return jsonify({"alerts": alerts, "count": len(alerts)})


@network_bp.post("/api/detect-threat")
@login_required
@role_required("admin", "security_analyst")
def detect_threat_api_alias():
	return detect_threat()


@network_bp.post("/block-ip")
@login_required
@role_required("admin")
def block_ip_route():
	payload = request.get_json(silent=True) or request.form
	ip_address = (payload.get("ip_address") or "").strip()
	reason = (payload.get("reason") or "Manual block by admin").strip()

	if not ip_address:
		return jsonify({"error": "ip_address is required"}), 400

	validated_ip = validate_ip_address(ip_address)
	if not validated_ip:
		return jsonify({"error": "ip_address must be a valid IPv4 or IPv6 address"}), 400

	current_client_ip = parse_client_ip(
		request.headers.get("X-Forwarded-For", request.remote_addr or "")
	)
	current_client_ip = validate_ip_address(current_client_ip)
	if current_client_ip and current_client_ip == validated_ip:
		return jsonify({"error": "Cannot block your current client IP"}), 400

	current_user = get_current_user()
	record = block_ip(validated_ip, reason=reason, blocked_by=current_user.username)
	return jsonify({"message": "IP blocked", "blocked": record.to_dict()})


@network_bp.post("/api/block-ip")
@login_required
@role_required("admin")
def block_ip_route_api_alias():
	return block_ip_route()


@network_bp.post("/unblock-ip/<int:record_id>")
@login_required
@role_required("admin")
def unblock_ip_route(record_id):
	record = unblock_ip(record_id=record_id)
	if not record:
		return jsonify({"error": "Blocked IP record not found"}), 404
	return jsonify({"message": "IP unblocked", "blocked": record.to_dict()})


@network_bp.get("/users")
@login_required
@role_required("admin")
def users():
	user_list = [user.to_dict() for user in User.query.order_by(User.id.asc()).all()]
	return jsonify({"users": user_list})


@network_bp.get("/api/users")
@login_required
@role_required("admin")
def users_api_alias():
	return users()


@network_bp.post("/ingest-log")
@csrf.exempt
def ingest_log():
	api_key = request.headers.get("X-Ingest-Key", "")
	if api_key != current_app.config.get("INGEST_API_KEY"):
		return jsonify({"error": "Invalid ingestion API key"}), 401

	payload = request.get_json(silent=True) or {}
	required = ["source_ip", "destination_ip", "method", "path", "status_code"]
	missing = [field for field in required if field not in payload]
	if missing:
		return jsonify({"error": f"Missing fields: {', '.join(missing)}"}), 400

	source_ip = validate_ip_address(payload.get("source_ip", ""))
	destination_ip = validate_ip_address(payload.get("destination_ip", ""))
	if not source_ip or not destination_ip:
		return jsonify({"error": "source_ip and destination_ip must be valid IP addresses"}), 400

	log = NetworkLog(
		source_ip=source_ip,
		destination_ip=destination_ip,
		method=payload["method"],
		path=payload["path"],
		status_code=int(payload["status_code"]),
		bytes_sent=int(payload.get("bytes_sent", 0)),
		bytes_received=int(payload.get("bytes_received", 0)),
		response_time_ms=float(payload.get("response_time_ms", 0.0)),
		is_suspicious=bool(payload.get("is_suspicious", False)),
		notes=payload.get("notes", "collector-ingested"),
	)
	db.session.add(log)
	db.session.commit()
	return jsonify({"message": "Log ingested", "log": log.to_dict()}), 201
