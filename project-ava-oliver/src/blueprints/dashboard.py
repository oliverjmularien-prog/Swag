from flask import Blueprint, render_template, request, redirect, url_for, session
from blueprints.extensions import get_db_path
import sqlite3

dashboard_bp = Blueprint('dashboard', __name__)

@dashboard_bp.route("/dashboard")
def dashboard():
    if 'username' not in session:
        return redirect(url_for('auth.login'))
    return render_template("dashboard.html", username=session['username'])


@dashboard_bp.route("/api/save_commodity_form", methods=["POST"])
def save_commodity_form():
    if 'username' not in session:
        return redirect(url_for('auth.login'))
    commodity = request.form.get("commodity")
    conn = sqlite3.connect(get_db_path())
    try:
        count = conn.execute(
            "SELECT COUNT(*) FROM saved_commodities WHERE username = ?",
            (session['username'],)
        ).fetchone()[0]
        if count < 5:
            conn.execute(
                "INSERT OR IGNORE INTO saved_commodities (username, commodity) VALUES (?, ?)",
                (session['username'], commodity)
            )
            conn.commit()
    finally:
        conn.close()
    return redirect(url_for('search.search'))