import hashlib
import os
from models import db, Token
from your_app import app  # Replace with your Flask app import

def generate_tokens(n):
    with app.app_context():
        for _ in range(n):
            token_str = os.urandom(16).hex()  # 32-char random token
            token_hash = hashlib.sha256(token_str.encode()).hexdigest()

            token = Token(token_hash=token_hash, used=False)
            db.session.add(token)
            print(f"Token for voter: {token_str}")  # Show to admin
        db.session.commit()

if __name__ == "__main__":
    n = int(input("How many tokens to generate? "))
    generate_tokens(n)
