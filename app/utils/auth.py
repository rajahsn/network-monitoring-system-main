from functools import wraps
from datetime import datetime, timedelta
from uuid import uuid4

from flask import abort, current_app, redirect, request, session, url_for
from flask_login import current_user, login_user as flask_login_user, logout_user as flask_logout_user

from app.models.user import User
from app.models.user_session import UserSession
from app.extensions import db


def get_current_user():
    if current_user.is_authenticated:
        return current_user
    return None


def login_user(user):
    flask_login_user(user)
    session_token = uuid4().hex
    session["session_token"] = session_token
    session.permanent = True

    tracked = UserSession(
        user_id=user.id,
        session_token=session_token,
        is_active=True,
    )
    db.session.add(tracked)
    db.session.commit()


def logout_user():
    session_token = session.get("session_token")
    if session_token:
        tracked = UserSession.query.filter_by(session_token=session_token, is_active=True).first()
        if tracked:
            tracked.is_active = False
            tracked.logout_at = datetime.utcnow()
            db.session.commit()

    session.pop("session_token", None)
    flask_logout_user()


def touch_active_session():
    timeout_minutes = current_app.config.get("ACTIVE_SESSION_TIMEOUT_MINUTES", 15)
    stale_before = datetime.utcnow() - timedelta(minutes=timeout_minutes)
    stale_sessions = (
        UserSession.query.filter_by(is_active=True)
        .filter(UserSession.last_seen_at < stale_before)
        .all()
    )
    for stale in stale_sessions:
        stale.is_active = False
        stale.logout_at = stale.logout_at or stale.last_seen_at

    session_token = session.get("session_token")
    if not session_token or not current_user.is_authenticated:
        if stale_sessions:
            db.session.commit()
        return

    tracked = UserSession.query.filter_by(session_token=session_token, is_active=True).first()
    if tracked:
        tracked.last_seen_at = datetime.utcnow()

    if stale_sessions or tracked:
        db.session.commit()


def login_required(view_func):
    @wraps(view_func)
    def wrapped(*args, **kwargs):
        if not current_user.is_authenticated:
            if request.path.startswith("/api") or request.is_json:
                return {"error": "Authentication required"}, 401
            return redirect(url_for("auth.login_page"))
        return view_func(*args, **kwargs)

    return wrapped


def role_required(*roles):
    def decorator(view_func):
        @wraps(view_func)
        def wrapped(*args, **kwargs):
            user = current_user if current_user.is_authenticated else None
            if not user:
                return redirect(url_for("auth.login_page"))
            if user.role not in roles:
                abort(403)
            return view_func(*args, **kwargs)

        return wrapped

    return decorator
