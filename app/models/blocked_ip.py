from datetime import datetime

from app.extensions import db


class BlockedIP(db.Model):
	__tablename__ = "blocked_ips"

	id = db.Column(db.Integer, primary_key=True)
	ip_address = db.Column(db.String(45), nullable=False, unique=True, index=True)
	reason = db.Column(db.String(255), nullable=False)
	blocked_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
	expires_at = db.Column(db.DateTime, nullable=True)
	blocked_by = db.Column(db.String(64), nullable=False, default="system")
	is_active = db.Column(db.Boolean, nullable=False, default=True)

	def to_dict(self):
		return {
			"id": self.id,
			"ip_address": self.ip_address,
			"reason": self.reason,
			"blocked_at": self.blocked_at.isoformat(),
			"expires_at": self.expires_at.isoformat() if self.expires_at else None,
			"blocked_by": self.blocked_by,
			"is_active": self.is_active,
		}
