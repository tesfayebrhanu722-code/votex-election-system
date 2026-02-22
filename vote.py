import os
import hashlib
from flask import Blueprint, request, redirect, url_for, flash, render_template
from flask_login import login_required, current_user
from models import db, Vote, Token, Candidate
from crypto_utils import encrypt_vote  # Re-importing your crypto utility

vote_bp = Blueprint("vote", __name__)

@vote_bp.route("/vote", methods=["POST"])
@login_required
def cast_vote():
    # 1. Prevent double voting
    if current_user.has_voted:
        flash("You have already cast your ballot.", "warning")
        print("DEBUG: User has already voted flag is True")
        return redirect(url_for('auth.dashboard'))

    # 2. Get data from form
    choice_id = request.form.get("choice")
    token_input = request.form.get("token_str")

    print(f"DEBUG: Choice ID received: {choice_id}")
    print(f"DEBUG: Token received: {token_input}")

    if not choice_id or not token_input:
        flash("Please select a candidate and provide a token.", "error")
        print("DEBUG: Missing choice_id or token_input")
        return redirect(url_for('auth.dashboard'))

    # 3. Verify the Specific Token assigned to this User
    token_hash = hashlib.sha256(token_input.encode()).hexdigest()
    token_record = Token.query.filter_by(user_id=current_user.id, token_hash=token_hash, used=False).first()

    if not token_record:
        flash("Invalid or expired security token.", "error")
        print("DEBUG: Token record NOT found or already used")
        return redirect(url_for('auth.dashboard'))

    # 4. Find the Candidate
    candidate = Candidate.query.get(int(choice_id))
    print(f"DEBUG: Voting for Candidate: {candidate.name}")
    if not candidate:
        flash("Candidate not found.", "error")
        return redirect(url_for('auth.dashboard'))

    # 5. ACTUAL ENCRYPTION (Restored from your backup)
    # This ensures only the private key holder can see the actual vote content
    encrypted_vote, encrypted_key, _ = encrypt_vote(candidate.name)

    # 6. Blockchain-style Hash Link
    last_vote = Vote.query.order_by(Vote.id.desc()).first()
    prev_hash = last_vote.vote_hash if last_vote else "0" * 64
    

    vote_hash = hashlib.sha256(encrypted_vote + encrypted_key + prev_hash.encode()).hexdigest()

    # 7. Create the Vote (WITHOUT user_id for Anonymity)
    new_vote = Vote(
        candidate_id=candidate.id,
        encrypted_vote=encrypted_vote,
        encrypted_key=encrypted_key,
        vote_hash=vote_hash,
        prev_hash=prev_hash
    )

    try:
        db.session.add(new_vote)
        
        # Mark user as voted and SAVE the hash as their private receipt
        current_user.has_voted = True
        current_user.last_vote_hash = vote_hash
        
        # Mark token as used
        token_record.used = True
        
        db.session.commit()
        print("DEBUG: DATABASE COMMIT SUCCESSFUL")
        flash("Vote cast successfully! Your privacy is protected.", "success")
    except Exception as e:
        db.session.rollback()
        flash("System error. Your vote was not recorded.", "error")
        print(f"Database Error: {e}")

    return redirect(url_for('auth.dashboard'))
                                                
