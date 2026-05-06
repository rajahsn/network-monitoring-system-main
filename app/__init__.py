import time
from pathlib import Path

from flask import Flask, g, jsonify, request
from flask_login import current_user

from config import Config
from app.extensions import csrf, db, login_manager
from app.models.user import User
from app.utils.auth import touch_active_session
from app.utils.validators import parse_client_ip, validate_ip_address


def create_app():
    app = Flask(__name__, template_folder="templates", static_folder="static")
    app.config.from_object(Config)

    _ensure_database_dir(app)

    db.init_app(app)
    login_manager.init_app(app)
    csrf.init_app(app)
    login_manager.login_view = "auth.login_page"

    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    @app.context_processor
    def inject_user_context():
        return {"current_user": current_user if current_user.is_authenticated else None}

    _register_request_hooks(app)

    with app.app_context():
        from app.models import User

        db.create_all()
        _seed_users_if_empty(User)

    from app.routes.auth_routes import auth_bp
    from app.routes.dashboard_routes import dashboard_bp
    from app.routes.integration_routes import integration_bp
    from app.routes.network_routes import network_bp
    from app.routes.security_scanner_routes import scanner_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(integration_bp)
    app.register_blueprint(network_bp)
    app.register_blueprint(scanner_bp)

    return app


def _seed_users_if_empty(user_model):
    if user_model.query.count() > 0:
        return

    defaults = [
        ("admin", "admin123", "admin"),
        ("analyst", "analyst123", "security_analyst"),
        ("viewer", "viewer123", "viewer"),
    ]
    for username, password, role in defaults:
        user = user_model(username=username, role=role)
        user.set_password(password)
        db.session.add(user)
    db.session.commit()


def _register_request_hooks(app):
    from app.models.blocked_ip import BlockedIP
    from app.models.logs import NetworkLog

    @app.before_request
    def check_blocked_ips_and_track_start():
        g.request_start = time.perf_counter()
        if request.path.startswith("/static"):
            return None

        touch_active_session()

        source_ip = parse_client_ip(request.headers.get("X-Forwarded-For", request.remote_addr))
        source_ip = validate_ip_address(source_ip) or "0.0.0.0"

        blocked = BlockedIP.query.filter_by(ip_address=source_ip, is_active=True).first()
        if blocked and request.path not in {"/login", "/logout"}:
            return jsonify({"error": "IP blocked", "reason": blocked.reason}), 403
        return None

    @app.after_request
    def log_network_activity(response):
        if request.path.startswith("/static"):
            return response

        start = getattr(g, "request_start", None)
        elapsed_ms = (time.perf_counter() - start) * 1000 if start else 0.0
        source_ip = parse_client_ip(request.headers.get("X-Forwarded-For", request.remote_addr))
        source_ip = validate_ip_address(source_ip) or "0.0.0.0"

        log = NetworkLog(
            source_ip=source_ip,
            destination_ip=request.host.split(":")[0],
            method=request.method,
            path=request.path,
            status_code=response.status_code,
            bytes_sent=response.calculate_content_length() or 0,
            bytes_received=request.content_length or 0,
            response_time_ms=elapsed_ms,
            is_suspicious=response.status_code >= 400,
            notes="auto-captured",
        )
        db.session.add(log)
        db.session.commit()
        return response


def _ensure_database_dir(app):
    db_uri = app.config.get("SQLALCHEMY_DATABASE_URI", "")
    if not db_uri.startswith("sqlite:///"):
        return
    sqlite_path = db_uri.replace("sqlite:///", "", 1)
    Path(sqlite_path).parent.mkdir(parents=True, exist_ok=True)
