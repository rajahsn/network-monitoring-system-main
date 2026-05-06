import os


def get_env(name, default=None, cast=str):
	value = os.getenv(name, default)
	if value is None:
		return None
	if cast is bool:
		return str(value).lower() in {"1", "true", "yes", "on"}
	return cast(value)


def get_known_ips():
	raw = os.getenv("KNOWN_IPS", "")
	return [ip.strip() for ip in raw.split(",") if ip.strip()]
