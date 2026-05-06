from datetime import datetime

from app.extensions import db
from app.models.blocked_ip import BlockedIP


def block_ip(ip_address, reason, blocked_by="system", expires_at=None):
	record = BlockedIP.query.filter_by(ip_address=ip_address).first()
	if record:
		record.reason = reason
		record.blocked_by = blocked_by
		record.expires_at = expires_at
		record.blocked_at = datetime.utcnow()
		record.is_active = True
	else:
		record = BlockedIP(
			ip_address=ip_address,
			reason=reason,
			blocked_by=blocked_by,
			expires_at=expires_at,
			is_active=True,
		)
		db.session.add(record)

	db.session.commit()
	return record


def unblock_ip(ip_address=None, record_id=None):
	query = BlockedIP.query
	if record_id is not None:
		query = query.filter_by(id=record_id)
	elif ip_address:
		query = query.filter_by(ip_address=ip_address)
	else:
		return None

	record = query.first()
	if not record:
		return None

	record.is_active = False
	db.session.commit()
	return record


def is_blocked(ip_address):
	return (
		BlockedIP.query.filter_by(ip_address=ip_address, is_active=True).first()
		is not None
	)
