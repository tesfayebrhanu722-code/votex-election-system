from flask import Blueprint, render_template, request, redirect, flash, url_for
from flask_login import login_user, logout_user, login_required, current_user
from models import db, User, Candidate, Token, EmailOTP, Vote
import bcrypt, secrets, hashlib, re
from datetime import datetime, timedelta
import smtplib, ssl

auth_bp = Blueprint("auth", __name__)

# ---------------- UTILS ----------------

def send_email(to_email, otp_code):
    smtp_server = "smtp.gmail.com"
    port = 465
    sender_email = "tesfayebrhanu722@gmail.com"
    password = "cailwkcmlcqodvhr"
    message = f"Subject: Verify Your Email\n\nYour OTP code is: {otp_code}"
    context = ssl.create_default_context()
    try:
        with smtplib.SMTP_SSL(smtp_server, port, context=context) as server:
            server.login(sender_email, password)
            server.sendmail(sender_email, to_email, message)
    except Exception as e:
        print(f"Failed to send email: {e}")

def validate_password(password):
    return (
        len(password) >= 8
        and re.search(r'[A-Z]', password)
        and re.search(r'[a-z]', password)
        and re.search(r'[0-9]', password)
        and re.search(r'[\W_]', password)
    )

def validate_student_id(student_id):
    return re.fullmatch(r'1[56]\d{6}', student_id)

# ---------------- REGISTER ----------------

@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        sid = request.form["student_id"]
        email = request.form["email"]
        pwd = request.form["password"].encode()

        if not validate_student_id(sid):
            flash("Student ID must start with 15 or 16 and be 8 digits", "error")
            return redirect("/register")

        if not validate_password(pwd.decode()):
            flash("Password must be 8+ chars with uppercase, lowercase, number, symbol", "error")
            return redirect("/register")

        if User.query.filter((User.student_id==sid) | (User.email==email)).first():
            flash("Student ID or email already registered", "error")
            return redirect("/register")

        hashed = bcrypt.hashpw(pwd, bcrypt.gensalt())
        user = User(student_id=sid, email=email, password_hash=hashed)
        db.session.add(user)
        db.session.commit()

        # Generate OTP
        otp_code = f"{secrets.randbelow(1000000):06}"
        otp_entry = EmailOTP(
            user_id=user.id,
            otp=otp_code,
            expires_at=datetime.utcnow() + timedelta(minutes=2),
            purpose="register"
        )
        db.session.add(otp_entry)
        db.session.commit()

        send_email(email, otp_code)
        flash("OTP sent to your email. Please verify.", "info")
        return redirect(url_for("verify.verify_email", user_id=user.id))

    return render_template("register.html")

# ---------------- LOGIN ----------------
# auth.py

# --- UPDATED VOTER LOGIN ---
@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        sid = request.form["student_id"]
        pwd = request.form["password"].encode()
        # Ensure we ONLY find users with the 'voter' role here
        user = User.query.filter_by(student_id=sid, role="voter").first()

        if user and bcrypt.checkpw(pwd, user.password_hash):
            if not user.email_verified:
                flash("Please verify your email before logging in.", "error")
                return redirect("/login")
            login_user(user)
            return redirect(url_for("auth.dashboard"))

        flash("Invalid Voter Credentials", "error")
        return redirect("/login")
    return render_template("login.html")

# --- NEW ADMIN-ONLY LOGIN ROUTE ---
@auth_bp.route("/admin-portal", methods=["GET", "POST"])
def admin_login():
    if request.method == "POST":
        sid = request.form["student_id"]
        pwd = request.form["password"].encode()
        # Ensure we ONLY find users with the 'admin' role here
        user = User.query.filter_by(student_id=sid, role="admin").first()

        if user and bcrypt.checkpw(pwd, user.password_hash):
            login_user(user)
            return redirect(url_for("admin.dashboard"))

        flash("Unauthorized: Admin access only.", "error")
        return redirect(url_for("auth.admin_login"))
        
    return render_template("admin_login.html")

@auth_bp.route("/my-receipt")
@login_required
def view_receipt():
    if not current_user.has_voted:
        flash("You haven't voted yet!", "error")
        return redirect(url_for('auth.dashboard'))
    return render_template("receipt.html", vote_hash=current_user.last_vote_hash)

# ---------------- DASHBOARD ----------------

@auth_bp.route("/dashboard")
@login_required
def dashboard():
    candidates = Candidate.query.all()
    token_str = None
    tally = []
    vote_hash = current_user.last_vote_hash

    if not current_user.has_voted:
        # Check if an unused token already exists for this user
        existing_token = Token.query.filter_by(user_id=current_user.id, used=False).first()
        
        # If no token exists, or to ensure they always have a fresh one they can see:
        # We generate a new one. (In a production app, you might email this instead)
        token_str = secrets.token_urlsafe(16)
        token_hash = hashlib.sha256(token_str.encode()).hexdigest()
        
        if existing_token:
            # Update the existing unused token with a new hash
            existing_token.token_hash = token_hash
        else:
            # Create a brand new token record
            new_token = Token(token_hash=token_hash, user_id=current_user.id)
            db.session.add(new_token)
        
        db.session.commit()

        return render_template(
            "dashboard.html",
            student_id=current_user.student_id,
            has_voted=False,
            candidates=candidates,
            token=token_str,
            tally=[],
            vote_hash=None
        )

    for c in candidates:
        count = Vote.query.filter_by(candidate_id=c.id).count()
        tally.append((c, count))

    return render_template(
        "dashboard.html",
        student_id=current_user.student_id,
        has_voted=True,
        candidates=candidates,
        tally=tally,
        vote_hash=vote_hash
    )

# ---------------- LOGOUT ----------------

@auth_bp.route("/logout")
@login_required
def logout():
    logout_user()
    return redirect("/login")

# ---------------- FORGOT PASSWORD STUB ----------------

@auth_bp.route("/forgot-password", methods=["GET", "POST"])
def forgot_password():
    return "Forgot password page (to be implemented)"

