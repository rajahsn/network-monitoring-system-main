import random
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[1]
if str(ROOT_DIR) not in sys.path:
	sys.path.insert(0, str(ROOT_DIR))

from app import create_app
from app.extensions import db
from app.models.logs import NetworkLog


SAMPLE_IPS = [
	"203.0.113.2",
	"203.0.113.5",
	"198.51.100.8",
	"198.51.100.42",
	"192.0.2.10",
	"10.0.0.15",
]
SAMPLE_PATHS = ["/login", "/dashboard-data", "/network-logs", "/admin", "/users"]
METHODS = ["GET", "POST"]


def collect_once(records=50):
	app = create_app()
	with app.app_context():
		for _ in range(records):
			path = random.choice(SAMPLE_PATHS)
			status = random.choices([200, 401, 403, 500], weights=[70, 15, 10, 5], k=1)[0]
			log = NetworkLog(
				source_ip=random.choice(SAMPLE_IPS),
				destination_ip="127.0.0.1",
				method=random.choice(METHODS),
				path=path,
				status_code=status,
				bytes_sent=random.randint(500, 8000),
				bytes_received=random.randint(0, 1200),
				response_time_ms=random.uniform(15.0, 650.0),
				is_suspicious=status >= 400,
				notes=f"synthetic-{datetime.now(timezone.utc).isoformat()}",
			)
			db.session.add(log)
		db.session.commit()


if __name__ == "__main__":
	collect_once(records=80)
	print("Synthetic network data collected.")
