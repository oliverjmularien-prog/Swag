from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from fill_user_data import is_username_and_password_valid, add_single_user_data, generate_new_reset_code, reset_password_function
import os
import re
import ssl
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

auth = Blueprint('auth', __name__)

#---------------------- USER LOGIN ---------------------------------------#

@auth.route("/login", methods=['GET', 'POST'])
def login():
    """
    login Page
    Conencts to a form found on the login.html, looks for POST method when
    the user clicks the "login" button. From there, checks if the username
    and password is valid using the "is_username_and_password_valid" function
    if so, session is updated with the username;
    RETURN: redirects page to dashboard if sucessful; if not displays error
    """
    error = None
    if request.method == 'POST':
        name = request.form.get('username', '')
        password = request.form.get('password', '')
        action = request.form.get('action', 'login')

        if action == "login":
            if is_username_and_password_valid(name, password):
                session['username'] = name
                return redirect(url_for('dashboard.dashboard'))
            else:
                error = "Wrong username or password!"

    return render_template("login.html", error = error)


@auth.route("/logout", methods=['GET', 'POST'])
def logout_user():
    """
    Logout user route, pops the current user off the session;
    Also uses a POST request in order to be accessable from the button on the 
    dashboard page!
    RETURNS: redirects to the login page
    """
    session.pop('username', None)
    return redirect(url_for('auth.login'))


def is_valid_email(email):
    """
    This code was taken from "mail-checker.com"
    """
    # A common regex pattern for standard emails
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    # Use re.fullmatch to ensure the entire string matches the pattern
    if re.fullmatch(pattern, email):
        return True
    else:
        return False

#register page
@auth.route("/register", methods=['GET', 'POST'])
def register():
    """
    This function handles the /register route
    The route handler looks for incoming POST requests; This can be triggered
    when the user clicks the "register" button found on register.hmtl
    When this occurs, the first try case occurs, checking if both the original
    password and confirm_password are both idential, if not the page loads
    an error message: passwords did not match!
    And secondly, passes the fields through the "add_single_user_data" function
    created within the fill_user_data.py file;
    Please read docstring for that function for better clarification;
    to summarize it attemps to add a new user, if unsucessful returns a false
    and if sucessful a true.
    Finally, if the new user is sucessfully added, changes url to the login page!
    """
    error = None
    if request.method == 'POST':
        username = request.form.get('username', '')
        password = request.form.get('password', '')
        confirm_password = request.form.get('confirm_password', '')
        email = request.form.get('email', '')
        action = request.form.get('action', 'register')
        if action == 'register':
            if confirm_password == password:
                if is_valid_email(email):
                    result_from_atempting_new_user = add_single_user_data(username, email, password)
                    if result_from_atempting_new_user:
                        return redirect(url_for('auth.login'))
                    else:
                        error = "Username or email already exists"
                else:
                    error = "The provided email is not valid"
            else:
                error = "Passwords did not match!"
    return render_template("register.html",error = error)

#-----------------------------------------------------------------------------#



@auth.route("/forgot-password", methods=["GET", "POST"])
def forgot_password():
    """
    Forgot password generates the form in which the user
    enters their username + email as a security messure;
    from there this passes their email + username to the
    generate_new_reset_code function, this updates their 
    token under their db. and finally runs the sent email function
    using this new token to generate
    """
    error = None
    message = None
    if request.method == "POST":
        email = request.form["email"]
        username = request.form["username"]
        reset_token = generate_new_reset_code(email, username)
        if reset_token:
            send_reset_email(email, reset_token)
            message = "Reset email sent! Check your inbox."
        else:
            error = "No account found with that username and email."
    return render_template("forgot_password.html", error=error, message=message)


# ---------------------------------------------------------------------------#

def send_reset_email(user_email, reset_token):
    """
    This uses SMTP as well as my email + app password,
    This sends an email to the desired user (email is stored in thier respective row int
    users database.) will concatinate the reset token onto the email link, this link is generated
    to be unique for each attempt to reset.
    """
    # SMTP Configuration
    smtp_server = "smtp.gmail.com"
    port = 587
    sender_email = os.getenv("EMAIL_ADDRESS")
    password = os.getenv("EMAIL_PASSWORD")
    # Email Content
    subject = "Password Reset Request"
    reset_link = f"http://localhost:5000/reset-password/{reset_token}"
    body = render_template("reset_pass_email.html", reset_link=reset_link)
    #f"Click here to reset your password: {reset_link}"

    message = MIMEMultipart()
    message["From"] = sender_email
    message["To"] = user_email
    message["Subject"] = subject
    message.attach(MIMEText(body, "html"))

    # Secure Connection and Send
    context = ssl.create_default_context()
    try:
        server = smtplib.SMTP(smtp_server, port)
        server.starttls(context=context)
        server.login(sender_email, password)
        server.sendmail(sender_email, user_email, message.as_string())
        print("Email sent successfully")
    except Exception as e:
        print(f"Error: {e}")
    finally:
        server.quit()

@auth.route("/reset-password/<reset_token>", methods=["GET", "POST"])
def reset_password(reset_token):
    """
    This url is unique and generated each time a user wants to reset a
    password; that token is saved within the user db and will be replaced
    after each call; 
    RETURNS : renders the reset_password.html 
    if the reset passes, then it will update the databsae with new user
    data!
    """
    error = None
    if request.method == 'POST':
        password = request.form.get('password', '')
        confirm_password = request.form.get('confirm_password', '')
        action = request.form.get('action', 'reset_pw')
        if action == 'reset_pw':
            if confirm_password == password:
                reset_password_function(reset_token, password)
                return redirect(url_for("auth.login"))
            else:
                error = "Passwords did not match!"
    return render_template("reset_password.html", error=error, reset_token=reset_token) 



@auth.route('/debug')
def debug_email():
    # Mock some data
    reset_token = "test-token-123"
    reset_link = f"http://localhost:5000/reset-password/{reset_token}"
    
    # Render and return just the HTML
    return render_template('reset_pass_email.html', reset_link=reset_link)
