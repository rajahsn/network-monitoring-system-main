import time
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[1]
if str(ROOT_DIR) not in sys.path:
	sys.path.insert(0, str(ROOT_DIR))

from app import create_app
from app.services.threat_detection import detect_threats


def run(interval_seconds=30):
	app = create_app()
	with app.app_context():
		while True:
			alerts = detect_threats(auto_block=True)
			if alerts:
				print(f"[scheduler] generated {len(alerts)} alert(s)")
			else:
				print("[scheduler] no new alerts")
			time.sleep(interval_seconds)


if __name__ == "__main__":
	run()
