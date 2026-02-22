from flask import Blueprint, render_template, request, redirect, flash, url_for
from models import Vote, db, User, EmailOTP
import hashlib
from datetime import datetime

verify_bp = Blueprint("verify", __name__)

# ---------------- VERIFY BLOCKCHAIN ----------------
def verify_chain():
    votes = Vote.query.order_by(Vote.id).all()
    prev_hash = "0" * 64

    for vote in votes:
        recalculated_hash = hashlib.sha256(
            vote.encrypted_vote +
            vote.encrypted_key +
            prev_hash.encode()
        ).hexdigest()

        if recalculated_hash != vote.vote_hash:
            return False

        prev_hash = vote.vote_hash

    return True

# ---------------- VERIFY VOTE BY HASH ----------------
@verify_bp.route("/verify", methods=["GET", "POST"])
def verify_vote():
    found = None
    vote_hash = None
    chain_ok = verify_chain()

    if request.method == "POST":
        vote_hash = request.form.get("vote_hash")
        if vote_hash:
            found = Vote.query.filter_by(vote_hash=vote_hash).first() is not None

    return render_template(
        "verify.html",
        found=found,
        vote_hash=vote_hash,
        chain_ok=chain_ok
    )

# ---------------- VERIFY EMAIL OTP ----------------
@verify_bp.route("/verify_email/<int:user_id>", methods=["GET", "POST"])
def verify_email(user_id):
    user = User.query.get_or_404(user_id)
    otp_entry = EmailOTP.query.filter_by(user_id=user.id, purpose="register", used=False).first()

    if request.method == "POST":
        otp_input = request.form.get("otp")
        if otp_entry and otp_input == otp_entry.otp and otp_entry.expires_at > datetime.utcnow():
            user.email_verified = True
            otp_entry.used = True
            db.session.commit()
            flash("Email verified successfully! You can now log in.", "success")
            return redirect("/login")
        else:
            flash("Invalid or expired OTP.", "error")
    otp_expires_at = otp_entry.expires_at if otp_entry else None

    return render_template("verify_email.html", user=user, otp_expires_at=otp_expires_at)
