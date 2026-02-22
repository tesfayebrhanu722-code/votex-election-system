# create_admin.py
from models import db, User
from app import create_app
import bcrypt
import getpass

app = create_app()

with app.app_context():
    admin_user = User.query.filter_by(student_id="admin").first()

    # Prompt for admin email (only if creating a new admin)
    if not admin_user:
        admin_email = input("Enter admin email: ").strip()
        if not admin_email:
            print("Email cannot be empty!")
            exit(1)

    # Prompt for a secure password without echoing
    password_str = getpass.getpass("Enter admin password: ")
    confirm_password = getpass.getpass("Confirm admin password: ")

    if password_str != confirm_password:
        print("Passwords do not match!")
        exit(1)

    password_bytes = password_str.encode()
    hashed = bcrypt.hashpw(password_bytes, bcrypt.gensalt())

    if admin_user:
        # Update existing admin password
        admin_user.password_hash = hashed
        admin_user.role = "admin"
        db.session.commit()
        print("Admin password updated successfully!")
    else:
        # Create new admin
        admin_user = User(
            student_id="admin",
            email=admin_email,
            password_hash=hashed,
            role="admin",
            email_verified=True
        )
        db.session.add(admin_user)
        db.session.commit()
        print("Admin user created successfully!")
