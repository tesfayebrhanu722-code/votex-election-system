from app import create_app
from models import Vote
import hashlib

app = create_app()

with app.app_context():
    votes = Vote.query.order_by(Vote.id).all()
    valid = True

    for i in range(1, len(votes)):
        if votes[i].prev_hash != votes[i-1].vote_hash:
            print("❌ Chain broken at vote ID:", votes[i].id)
            valid = False
            break

    if valid:
        print("✅ Vote chain is intact. No tampering detected.")

