from flask import Blueprint, render_template

from app.utils.auth import get_current_user, login_required, role_required


dashboard_bp = Blueprint("dashboard", __name__)


@dashboard_bp.get("/")
@login_required
def home():
	return render_template("dashboard.html", current_user=get_current_user())


@dashboard_bp.get("/dashboard")
@login_required
def dashboard():
	return render_template("dashboard.html", current_user=get_current_user())


@dashboard_bp.get("/admin")
@login_required
@role_required("admin")
def admin_panel():
	return render_template("admin.html", current_user=get_current_user())
