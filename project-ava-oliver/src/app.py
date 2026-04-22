from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for, flash, redirect, session, abort, jsonify
from fill_user_data import is_username_and_password_valid, add_single_user_data, generate_new_reset_code, reset_password_function, hashify_password
from dotenv import load_dotenv
from functools import wraps
from main import *
import sqlite3
import os
import re
import smtplib
import ssl
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from blueprints.auth import auth
from blueprints.admin import admin_bp
from blueprints.search import search_bp
from blueprints.dashboard import dashboard_bp

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY")



"""
REGISTER ALL BLUEPRINT FILES
"""
app.register_blueprint(auth)
app.register_blueprint(admin_bp)
app.register_blueprint(search_bp)
app.register_blueprint(dashboard_bp)


trends = Agritrend()
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "..", "agritrend.db")
records = load_records_from_db(DB_PATH)
trends.set_records(records)
trends.analyze_data()


## Routes for different 

#landing page 
@app.route("/")
def index():
    """landing page"""
    return render_template("index.html")

@app.route("/about")
def about():
    """about"""
    return render_template("about.html")

# # Custom 404 error handler
# @app.errorhandler(404)
# def page_not_found(_):
#     """Custom 404 page"""
#     return render_template("404.html"), 404



if __name__ == "__main__":
    app.run(debug=True, port=5000)
