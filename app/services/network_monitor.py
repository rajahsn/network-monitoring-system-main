from collections import Counter
from datetime import datetime, timedelta

from flask import current_app
import psutil
from sqlalchemy import func

from app.models.blocked_ip import BlockedIP
from app.models.logs import AttackLog, NetworkLog
from app.models.user import User
from app.models.user_session import UserSession


def get_system_load():
	return {
		"cpu": psutil.cpu_percent(interval=0.1),
		"memory": psutil.virtual_memory().percent,
	}


def get_recent_traffic_series(minutes=15):
	start_time = datetime.utcnow() - timedelta(minutes=minutes)
	logs = (
		NetworkLog.query.filter(NetworkLog.timestamp >= start_time)
		.order_by(NetworkLog.timestamp.asc())
		.all()
	)

	buckets = {}
	for log in logs:
		key = log.timestamp.strftime("%H:%M")
		buckets[key] = buckets.get(key, 0) + 1

	return {
		"labels": list(buckets.keys()),
		"values": list(buckets.values()),
	}


def get_dashboard_metrics():
	now = datetime.utcnow()
	last_hour = now - timedelta(hours=1)
	recent_logs = NetworkLog.query.filter(NetworkLog.timestamp >= last_hour)

	active_ip_count = (
		recent_logs.with_entities(NetworkLog.source_ip).distinct().count()
	)
	active_user_count = get_active_user_count()
	total_traffic = NetworkLog.query.count()
	blocked_count = BlockedIP.query.filter_by(is_active=True).count()
	alerts_count = AttackLog.query.filter(AttackLog.created_at >= last_hour).count()

	top_ips = (
		db_safe_counter(
			recent_logs.with_entities(NetworkLog.source_ip, func.count(NetworkLog.id))
			.group_by(NetworkLog.source_ip)
			.all()
		)
		if total_traffic
		else []
	)

	load = get_system_load()
	return {
		"total_traffic": total_traffic,
		"active_users": active_user_count,
		"active_ips": active_ip_count,
		"blocked_ips": blocked_count,
		"alerts": alerts_count,
		"cpu_load": load["cpu"],
		"memory_load": load["memory"],
		"top_ips": top_ips,
	}


def get_active_user_count():
	timeout_minutes = current_app.config.get("ACTIVE_SESSION_TIMEOUT_MINUTES", 15)
	last_seen_cutoff = datetime.utcnow() - timedelta(minutes=timeout_minutes)
	return (
		UserSession.query.filter_by(is_active=True)
		.filter(UserSession.last_seen_at >= last_seen_cutoff)
		.with_entities(UserSession.user_id)
		.distinct()
		.count()
	)


def db_safe_counter(rows):
	return [{"ip": ip, "count": count} for ip, count in rows]


def get_recent_logs(limit=50):
	logs = NetworkLog.query.order_by(NetworkLog.timestamp.desc()).limit(limit).all()
	return [log.to_dict() for log in logs]


def get_recent_attacks(limit=20):
	attacks = AttackLog.query.order_by(AttackLog.created_at.desc()).limit(limit).all()
	return [attack.to_dict() for attack in attacks]


def get_active_blocked_ips(limit=100):
	records = (
		BlockedIP.query.filter_by(is_active=True)
		.order_by(BlockedIP.blocked_at.desc())
		.limit(limit)
		.all()
	)
	return [record.to_dict() for record in records]


def get_user_counts_by_role():
	roles = Counter(user.role for user in User.query.all())
	return {
		"admin": roles.get("admin", 0),
		"security_analyst": roles.get("security_analyst", 0),
		"viewer": roles.get("viewer", 0),
		"total": sum(roles.values()),
	}
