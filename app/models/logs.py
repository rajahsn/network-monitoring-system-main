from datetime import datetime

from app.extensions import db


class NetworkLog(db.Model):
	__tablename__ = "network_logs"

	id = db.Column(db.Integer, primary_key=True)
	timestamp = db.Column(db.DateTime, nullable=False, default=datetime.utcnow, index=True)
	source_ip = db.Column(db.String(45), nullable=False, index=True)
	destination_ip = db.Column(db.String(45), nullable=False)
	method = db.Column(db.String(10), nullable=False)
	path = db.Column(db.String(255), nullable=False)
	status_code = db.Column(db.Integer, nullable=False)
	bytes_sent = db.Column(db.Integer, nullable=False, default=0)
	bytes_received = db.Column(db.Integer, nullable=False, default=0)
	response_time_ms = db.Column(db.Float, nullable=False, default=0.0)
	is_suspicious = db.Column(db.Boolean, nullable=False, default=False)
	notes = db.Column(db.String(255), nullable=True)

	def to_dict(self):
		return {
			"id": self.id,
			"timestamp": self.timestamp.isoformat(),
			"source_ip": self.source_ip,
			"destination_ip": self.destination_ip,
			"method": self.method,
			"path": self.path,
			"status_code": self.status_code,
			"bytes_sent": self.bytes_sent,
			"bytes_received": self.bytes_received,
			"response_time_ms": round(self.response_time_ms, 2),
			"is_suspicious": self.is_suspicious,
			"notes": self.notes,
		}


class AttackLog(db.Model):
	__tablename__ = "attack_logs"

	id = db.Column(db.Integer, primary_key=True)
	created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow, index=True)
	ip_address = db.Column(db.String(45), nullable=False, index=True)
	attack_type = db.Column(db.String(64), nullable=False)
	severity = db.Column(db.String(16), nullable=False, default="medium")
	description = db.Column(db.String(255), nullable=False)
	event_count = db.Column(db.Integer, nullable=False, default=1)
	is_blocked = db.Column(db.Boolean, nullable=False, default=False)

	def to_dict(self):
		return {
			"id": self.id,
			"created_at": self.created_at.isoformat(),
			"ip_address": self.ip_address,
			"attack_type": self.attack_type,
			"severity": self.severity,
			"description": self.description,
			"event_count": self.event_count,
			"is_blocked": self.is_blocked,
		}
