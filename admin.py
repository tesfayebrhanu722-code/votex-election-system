import hashlib
from cryptography.fernet import Fernet
from flask import render_template, request, redirect, url_for
from werkzeug.utils import secure_filename
import os
from models import Candidate, db, Vote
from flask import Blueprint, abort
from flask_login import login_required, current_user
from functools import wraps
from cryptography.hazmat.primitives import serialization, hashes
from cryptography.hazmat.primitives.asymmetric import padding

admin_bp = Blueprint("admin", __name__)

# ---------------- ADMIN-ONLY DECORATOR ----------------
def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated:
            abort(401)
        if current_user.role != "admin":
            abort(403)
        return f(*args, **kwargs)
    return decorated_function

# ---------------- DECRYPT HELPER ----------------
def decrypt_vote(encrypted_vote, encrypted_key):
    with open("private_key.pem", "rb") as f:
        private_key = serialization.load_pem_private_key(f.read(), password=None)
    aes_key = private_key.decrypt(
        encrypted_key,
        padding.OAEP(
            mgf=padding.MGF1(algorithm=hashes.SHA256()),
            algorithm=hashes.SHA256(),
            label=None
        )
    )
    fernet = Fernet(aes_key)
    return fernet.decrypt(encrypted_vote).decode()

# ---------------- ADMIN DASHBOARD ----------------
@admin_bp.route("/dashboard")
@login_required
@admin_required
def dashboard():
    candidates = Candidate.query.all()
    return render_template("admin_dashboard.html", candidates=candidates)

# ---------------- ADD CANDIDATE ----------------
@admin_bp.route("/add_candidate", methods=["POST"])
@login_required
@admin_required
def add_candidate():
    name = request.form["name"]
    manifesto = request.form["manifesto"]
    image = request.files.get("image")

    filename = None
    if image and image.filename:
        filename = secure_filename(image.filename)
        image.save(os.path.join("static/uploads", filename))

    candidate = Candidate(name=name, manifesto=manifesto, image_filename=filename)
    db.session.add(candidate)
    db.session.commit()
    return redirect(url_for("admin.dashboard"))

# ---------------- DELETE CANDIDATE ----------------
@admin_bp.route("/delete_candidate/<int:id>")
@login_required
@admin_required
def delete_candidate(id):
    candidate = Candidate.query.get_or_404(id)
    if candidate.image_filename:
        try:
            os.remove(os.path.join("static/uploads", candidate.image_filename))
        except OSError:
            pass
    db.session.delete(candidate)
    db.session.commit()
    return redirect(url_for("admin.dashboard"))

# ---------------- ELECTION RESULTS ----------------
@admin_bp.route("/results")
@login_required
@admin_required
def results():
    votes = Vote.query.all()
    tally = {}

    # Decrypt votes
    for vote in votes:
        try:
            candidate_name = decrypt_vote(vote.encrypted_vote, vote.encrypted_key)
        except Exception:
            candidate_name = "Invalid / Corrupted Vote"
        tally[candidate_name] = tally.get(candidate_name, 0) + 1

    # Sort by vote count
    sorted_tally = sorted(tally.items(), key=lambda x: x[1], reverse=True)

    # Blockchain integrity check
    chain_intact = True
    for i in range(len(votes)):
        # 1. Recalculate what the hash SHOULD be based on the current data
        
        
        current_prev_hash = votes[i-1].vote_hash if i > 0 else "0" * 64
        
        # simulate the hashing logic used during the vote
        recalculated = hashlib.sha256(
            votes[i].encrypted_vote + 
            votes[i].encrypted_key + 
            current_prev_hash.encode()
        ).hexdigest()

        # 2. Compare it to the hash stored in the database
        if votes[i].vote_hash != recalculated:
            chain_intact = False
            break

    return render_template("admin_results.html", tally=sorted_tally, chain_intact=chain_intact)
