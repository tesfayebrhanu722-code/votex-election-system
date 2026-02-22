import os
import hashlib
from flask import Blueprint, request, redirect, url_for, flash, jsonify
from flask_login import login_required, current_user

from models import db, Vote, Token, Candidate
from crypto_utils import encrypt_vote

vote_bp = Blueprint("vote", __name__)

# ==========================================================
# HTML FORM BASED VOTING (CURRENT DASHBOARD FLOW)
# ==========================================================
@vote_bp.route("/vote", methods=["POST"])
@login_required
def cast_vote():
    # 1. Prevent double voting
    if current_user.has_voted:
        flash("You have already cast your ballot.", "warning")
        return redirect(url_for("auth.dashboard"))

    # 2. Get form data
    choice_id = request.form.get("choice")
    token_input = request.form.get("token_str")

    if not choice_id or not token_input:
        flash("Please select a candidate and provide a token.", "error")
        return redirect(url_for("auth.dashboard"))

    # 3. Verify token (user-specific & unused)
    token_hash = hashlib.sha256(token_input.encode()).hexdigest()
    token_record = Token.query.filter_by(
        user_id=current_user.id,
        token_hash=token_hash,
        used=False
    ).first()

    if not token_record:
        flash("Invalid or expired security token.", "error")
        return redirect(url_for("auth.dashboard"))

    # 4. Get candidate
    candidate = Candidate.query.get(int(choice_id))
    if not candidate:
        flash("Candidate not found.", "error")
        return redirect(url_for("auth.dashboard"))

    # 5. Encrypt vote (privacy preserved)
    encrypted_vote, encrypted_key, _ = encrypt_vote(candidate.name)

    # 6. Blockchain-style hash linking
    last_vote = Vote.query.order_by(Vote.id.desc()).first()
    prev_hash = last_vote.vote_hash if last_vote else "0" * 64

    vote_hash = hashlib.sha256(
        encrypted_vote + encrypted_key + prev_hash.encode()
    ).hexdigest()

    # 7. Store anonymous vote
    new_vote = Vote(
        candidate_id=candidate.id,
        encrypted_vote=encrypted_vote,
        encrypted_key=encrypted_key,
        vote_hash=vote_hash,
        prev_hash=prev_hash
    )

    try:
        db.session.add(new_vote)

        current_user.has_voted = True
        current_user.last_vote_hash = vote_hash
        token_record.used = True

        db.session.commit()
        flash("Vote cast successfully! Your privacy is protected.", "success")

    except Exception as e:
        db.session.rollback()
        flash("System error. Your vote was not recorded.", "error")
        print("DB ERROR:", e)

    return redirect(url_for("auth.dashboard"))


# ==========================================================
# API BASED VOTING (FOR REACT / FUTURE FRONTEND)
# ==========================================================
@vote_bp.route("/api/vote", methods=["POST"])
@login_required
def api_cast_vote():
    data = request.get_json()

    if not data or "choice" not in data:
        return jsonify({"error": "Missing candidate choice"}), 400

    if current_user.has_voted:
        return jsonify({"error": "You have already voted"}), 400

    # Find unused token for this user
    token_record = Token.query.filter_by(
        user_id=current_user.id,
        used=False
    ).first()

    if not token_record:
        return jsonify({"error": "No valid voting token"}), 400

    candidate = Candidate.query.get(int(data["choice"]))
    if not candidate:
        return jsonify({"error": "Candidate not found"}), 404

    # Encrypt vote
    encrypted_vote, encrypted_key, _ = encrypt_vote(candidate.name)

    # Blockchain hash
    last_vote = Vote.query.order_by(Vote.id.desc()).first()
    prev_hash = last_vote.vote_hash if last_vote else "0" * 64

    vote_hash = hashlib.sha256(
        encrypted_vote + encrypted_key + prev_hash.encode()
    ).hexdigest()

    new_vote = Vote(
        candidate_id=candidate.id,
        encrypted_vote=encrypted_vote,
        encrypted_key=encrypted_key,
        vote_hash=vote_hash,
        prev_hash=prev_hash
    )

    try:
        db.session.add(new_vote)

        current_user.has_voted = True
        current_user.last_vote_hash = vote_hash
        token_record.used = True

        db.session.commit()

        return jsonify({
            "message": "Vote cast successfully",
            "vote_hash": vote_hash
        }), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({"error": "Database error"}), 500
