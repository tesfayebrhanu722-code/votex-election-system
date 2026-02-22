from flask_login import UserMixin
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

# ---------------- USER ----------------
class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.String(8), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.LargeBinary, nullable=False)
    has_voted = db.Column(db.Boolean, default=False)
    role = db.Column(db.String(10), default="voter")  # admin or voter
    email_verified = db.Column(db.Boolean, default=False)
    
    # Optional: last vote info
    last_vote_hash = db.Column(db.String(64), nullable=True)

    # Relationships
    otps = db.relationship("EmailOTP", backref="user", lazy=True)
    tokens = db.relationship("Token", backref="user", lazy=True)

    def __repr__(self):
        return f"<User {self.student_id}>"

# ---------------- EMAIL OTP ----------------
class EmailOTP(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    otp = db.Column(db.String(6), nullable=False)
    expires_at = db.Column(db.DateTime, nullable=False)
    used = db.Column(db.Boolean, default=False, nullable=False)
    purpose = db.Column(db.String(20), nullable=False)  # 'register', 'reset_password', etc.

    def __repr__(self):
        return f"<EmailOTP {self.otp} for user {self.user_id}>"

# ---------------- TOKEN ----------------
class Token(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    token_hash = db.Column(db.String(64), unique=True, nullable=False)
    used = db.Column(db.Boolean, default=False, nullable=False)

    def __repr__(self):
        return f"<Token {self.token_hash} for user {self.user_id}>"

# ---------------- CANDIDATE ----------------
class Candidate(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    manifesto = db.Column(db.String(300))
    image_filename = db.Column(db.String(200), default="")
    vote_count = db.Column(db.Integer, default=0)

    votes = db.relationship("Vote", backref="candidate", lazy=True)

    def __repr__(self):
        return f"<Candidate {self.name}>"

# ---------------- VOTE ----------------
class Vote(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    candidate_id = db.Column(db.Integer, db.ForeignKey("candidate.id"), nullable=False)
    encrypted_vote = db.Column(db.LargeBinary, nullable=False)
    encrypted_key = db.Column(db.LargeBinary, nullable=False)
    vote_hash = db.Column(db.String(64), unique=True, nullable=False)
    prev_hash = db.Column(db.String(64), nullable=True)

    def __repr__(self):
        return f"<Vote {self.vote_hash} candidate {self.candidate_id}>"

# ---------------- SEED CANDIDATES ----------------
def seed_candidates():
    if Candidate.query.first():
        return  # Candidates already exist

    candidates = [
        ("Candidate A", "Improving student facilities"),
        ("Candidate B", "Transparency and fairness"),
        ("Candidate C", "Better academic resources"),
        ("Candidate D", "Student welfare and support"),
        ("Candidate E", "Technology-driven campus")
    ]

    for name, manifesto in candidates:
        db.session.add(Candidate(name=name, manifesto=manifesto, image_filename=""))

    db.session.commit()
