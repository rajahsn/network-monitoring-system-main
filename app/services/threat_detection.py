from datetime import datetime, timedelta
import ipaddress

from flask import current_app

from app.extensions import db
from app.models.logs import AttackLog, NetworkLog
from app.services.ip_blocker import block_ip


def detect_threats(auto_block=True):
	window_minutes = current_app.config.get("THREAT_WINDOW_MINUTES", 5)
	start_time = datetime.utcnow() - timedelta(minutes=window_minutes)

	alerts = []
	alerts.extend(_detect_ddos(start_time, auto_block=auto_block))
	alerts.extend(_detect_login_bruteforce(start_time, auto_block=auto_block))
	alerts.extend(_detect_unknown_ip(start_time, auto_block=auto_block))

	if alerts:
		db.session.commit()
	return alerts


def _detect_ddos(start_time, auto_block=True):
	threshold = current_app.config.get("REQUEST_ALERT_THRESHOLD", 120)
	grouped = (
		db.session.query(NetworkLog.source_ip, db.func.count(NetworkLog.id))
		.filter(NetworkLog.timestamp >= start_time)
		.group_by(NetworkLog.source_ip)
		.all()
	)

	alerts = []
	for ip_address, count in grouped:
		if count < threshold:
			continue
		description = (
			f"DDoS-like behavior detected from {ip_address}: {count} requests "
			f"in last {(datetime.utcnow() - start_time).seconds // 60} minutes"
		)
		alerts.append(
			_log_alert(
				ip_address=ip_address,
				attack_type="DDoS",
				severity="high",
				description=description,
				event_count=count,
				auto_block=auto_block,
			)
		)

	return alerts


def _detect_login_bruteforce(start_time, auto_block=True):
	threshold = current_app.config.get("LOGIN_ALERT_THRESHOLD", 6)
	grouped = (
		db.session.query(NetworkLog.source_ip, db.func.count(NetworkLog.id))
		.filter(NetworkLog.timestamp >= start_time)
		.filter(NetworkLog.path.ilike("%login%"))
		.filter(NetworkLog.status_code == 401)
		.group_by(NetworkLog.source_ip)
		.all()
	)

	alerts = []
	for ip_address, count in grouped:
		if count < threshold:
			continue
		description = f"Repeated failed login attempts from {ip_address}: {count} failures"
		alerts.append(
			_log_alert(
				ip_address=ip_address,
				attack_type="Brute Force Login",
				severity="medium",
				description=description,
				event_count=count,
				auto_block=auto_block,
			)
		)
	return alerts


def _detect_unknown_ip(start_time, auto_block=True):
	known_ips = set(current_app.config.get("KNOWN_IPS") or [])
	if not known_ips:
		return []

	grouped = (
		db.session.query(NetworkLog.source_ip, db.func.count(NetworkLog.id))
		.filter(NetworkLog.timestamp >= start_time)
		.group_by(NetworkLog.source_ip)
		.all()
	)

	alerts = []
	for ip_address, count in grouped:
		if ip_address in known_ips:
			continue
		description = f"Unknown IP access detected from {ip_address} ({count} requests)"
		alerts.append(
			_log_alert(
				ip_address=ip_address,
				attack_type="Unknown IP Access",
				severity="low",
				description=description,
				event_count=count,
				auto_block=auto_block,
			)
		)
	return alerts


def _log_alert(ip_address, attack_type, severity, description, event_count, auto_block):
	already_logged = (
		AttackLog.query.filter_by(
			ip_address=ip_address,
			attack_type=attack_type,
			description=description,
		)
		.filter(AttackLog.created_at >= datetime.utcnow() - timedelta(minutes=1))
		.first()
	)
	if already_logged:
		return already_logged.to_dict()

	attack_log = AttackLog(
		ip_address=ip_address,
		attack_type=attack_type,
		severity=severity,
		description=description,
		event_count=event_count,
	)
	db.session.add(attack_log)
	db.session.flush()

	if auto_block and severity in {"high", "medium"}:
		if _can_auto_block_ip(ip_address):
			block_ip(
				ip_address=ip_address,
				reason=f"Auto-blocked: {attack_type}",
				blocked_by="system",
			)
			attack_log.is_blocked = True

	return attack_log.to_dict()


def _can_auto_block_ip(ip_address):
	trusted_ips = set(current_app.config.get("TRUSTED_IPS") or [])
	known_ips = set(current_app.config.get("KNOWN_IPS") or [])
	if ip_address in trusted_ips or ip_address in known_ips:
		return False

	try:
		parsed_ip = ipaddress.ip_address(ip_address)
	except ValueError:
		return True

	if current_app.config.get("AUTO_BLOCK_PRIVATE_IPS", False):
		return True

	# Default-safe behavior: do not auto-block local/private network clients.
	if parsed_ip.is_private or parsed_ip.is_loopback or parsed_ip.is_link_local:
		return False

	return True
