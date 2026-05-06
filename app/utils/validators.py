import ipaddress


def parse_client_ip(raw_value):
    value = (raw_value or "0.0.0.0").strip()
    if "," in value:
        value = value.split(",", 1)[0].strip()
    return value


def validate_ip_address(value):
    if not isinstance(value, str) or not value.strip():
        return None
    candidate = value.strip()
    try:
        normalized = ipaddress.ip_address(candidate)
    except ValueError:
        return None
    return str(normalized)
