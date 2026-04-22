from flask import Blueprint, render_template, request, redirect, url_for, session
from functools import wraps
import sqlite3
from dotenv import load_dotenv
import os
from blueprints.extensions import get_db_path

admin_bp = Blueprint('admin', __name__)

# decorator
def login_required(f):
    """
    cehcks if the session has the admin logged in,
    if not redirects to the admin login page
    RETURN: redirect to admin_login
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not session.get('admin_logged_in'):
            return redirect(url_for('admin.admin_login'))
        return f(*args, **kwargs)
    return decorated_function


# log out admin w/session key
@admin_bp.route("/admin/logout")
def admin_logout():
    """
    simply pops the admin_logged_in from the session
    // removing access to the admin dashboard
    """
    # remove the session key
    session.pop('admin_logged_in', None)  
    return redirect(url_for('admin.admin_login'))


#admin login page
@admin_bp.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    """
    loads variables from .env into environment
    should be more secure in future!!
    """
    load_dotenv()  
    admin_user = os.getenv("ADMIN_USERNAME")
    admin_pass = os.getenv("ADMIN_PASSWORD")
    error = None

    # Post request w/form login
    if request.method == 'POST':
        entered_name = request.form.get('username')
        entered_password = request.form.get('password')

        if entered_name == admin_user and entered_password == admin_pass:
            session['admin_logged_in'] = True
            return redirect(url_for("admin.admin"))
        else:
            error = "Wrong username or password!"  # Set error message

    return render_template("adminlogin.html", error=error)  
   
@admin_bp.route("/admin")
@login_required
def admin():
    db_path = get_db_path()
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users")
    users = cursor.fetchall()
    conn.close()
    return render_template("admin.html", users=users)





@admin_bp.route("/admin/remove_user/<int:user_id>", methods=["POST"])
@login_required
def remove_user(user_id):
    """
    This is used on the admin dashboard when they click 
    "DELETE USER"
    """
    db_path = get_db_path()
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    try:
        cursor.execute("DELETE FROM users WHERE id = ?", (user_id,))
        conn.commit()
    finally:
        conn.close()
    return redirect(url_for("admin.admin"))

def fetch_users():
    """
    returns the usernames, emails, and created_at date from the users table,
    returned as a list of tuples!
    """
    db_path = get_db_path()
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("SELECT username, email, created_at FROM users")
    users = cursor.fetchall()  # list of tuples [(username, email, created_at), ...]
    conn.close()
    return users 

