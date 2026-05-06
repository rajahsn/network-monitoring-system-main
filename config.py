import os
from datetime import timedelta


BASE_DIR = os.path.abspath(os.path.dirname(__file__))
DEFAULT_SQLITE_PATH = os.path.join(BASE_DIR, "database", "network_monitor.db")


class Config:
	SECRET_KEY = os.getenv("SECRET_KEY", "change-this-secret-key")
	SQLALCHEMY_DATABASE_URI = os.getenv(
		"DATABASE_URL", f"sqlite:///{DEFAULT_SQLITE_PATH}"
	)
	SQLALCHEMY_TRACK_MODIFICATIONS = False
	SESSION_COOKIE_HTTPONLY = True
	SESSION_COOKIE_SAMESITE = os.getenv("SESSION_COOKIE_SAMESITE", "Lax")
	SESSION_COOKIE_SECURE = os.getenv("SESSION_COOKIE_SECURE", "0") == "1"
	REMEMBER_COOKIE_HTTPONLY = True
	REMEMBER_COOKIE_SAMESITE = os.getenv("REMEMBER_COOKIE_SAMESITE", "Lax")
	REMEMBER_COOKIE_SECURE = os.getenv("REMEMBER_COOKIE_SECURE", "0") == "1"
	PERMANENT_SESSION_LIFETIME = timedelta(hours=8)
	WTF_CSRF_TIME_LIMIT = 3600
	ACTIVE_SESSION_TIMEOUT_MINUTES = int(os.getenv("ACTIVE_SESSION_TIMEOUT_MINUTES", "15"))
	INTEGRATION_API_KEY = os.getenv("INTEGRATION_API_KEY", "change-integration-key")
	INGEST_API_KEY = os.getenv("INGEST_API_KEY", "change-ingest-key")

	REQUEST_ALERT_THRESHOLD = int(os.getenv("REQUEST_ALERT_THRESHOLD", "120"))
	LOGIN_ALERT_THRESHOLD = int(os.getenv("LOGIN_ALERT_THRESHOLD", "6"))
	THREAT_WINDOW_MINUTES = int(os.getenv("THREAT_WINDOW_MINUTES", "5"))
	AUTO_BLOCK_PRIVATE_IPS = os.getenv("AUTO_BLOCK_PRIVATE_IPS", "0") == "1"
	TRUSTED_IPS = [ip.strip() for ip in os.getenv("TRUSTED_IPS", "").split(",") if ip.strip()]

	# Empty list means unknown IP detection is disabled by default.
	KNOWN_IPS = [ip.strip() for ip in os.getenv("KNOWN_IPS", "").split(",") if ip.strip()]
