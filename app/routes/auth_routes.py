from flask import Blueprint, flash, jsonify, redirect, render_template, request, url_for

from app.models.user import User
from app.utils.auth import get_current_user, login_user, logout_user


auth_bp = Blueprint("auth", __name__)


@auth_bp.get("/login")
def login_page():
	current_user = get_current_user()
	if current_user:
		return redirect(url_for("dashboard.dashboard"))
	return render_template("login.html")


@auth_bp.post("/login")
def login():
	payload = request.get_json(silent=True) or request.form
	username = (payload.get("username") or "").strip()
	password = payload.get("password") or ""

	user = User.query.filter_by(username=username).first()
	if not user or not user.check_password(password):
		if request.is_json:
			return jsonify({"error": "Invalid username or password"}), 401
		flash("Invalid username or password", "danger")
		return redirect(url_for("auth.login_page"))

	login_user(user)
	if request.is_json:
		return jsonify({"message": "Logged in", "user": user.to_dict()})
	return redirect(url_for("dashboard.dashboard"))


@auth_bp.post("/logout")
def logout():
	logout_user()
	if request.is_json:
		return jsonify({"message": "Logged out"})
	return redirect(url_for("auth.login_page"))
