import os
from flask_migrate import Migrate
from flask import Flask, redirect
from flask_login import LoginManager
from models import db, User, seed_candidates

def create_app():
    app = Flask(__name__, instance_relative_config=True)
    app.config['SECRET_KEY'] = 'CHANGE_THIS_SECRET'
    app.config['SQLALCHEMY_DATABASE_URI'] = \
        'sqlite:///' + os.path.join(app.instance_path, 'app.db')
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config["UPLOAD_FOLDER"] = "static/uploads"
    app.config["MAX_CONTENT_LENGTH"] = 2 * 1024 * 1024  # 2MB max

    # Ensure instance folder exists
    os.makedirs(app.instance_path, exist_ok=True)

    # Initialize extensions
    db.init_app(app)
    migrate = Migrate(app, db)

    login_manager = LoginManager()
    login_manager.login_view = "auth.login"
    login_manager.init_app(app)

    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    # Blueprints
    from auth import auth_bp
    from admin import admin_bp
    from vote import vote_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(admin_bp, url_prefix="/admin")
    app.register_blueprint(vote_bp)

    # Optional: Verify blueprint only if implemented
    try:
        from verify import verify_bp
        app.register_blueprint(verify_bp)
    except ImportError:
        pass  # Skip if verify blueprint doesn't exist

    @app.route("/")
    def home():
        return redirect("/login")

    # Create tables & seed candidates safely
    with app.app_context():
        db.create_all()
        try:
            seed_candidates()
        except Exception:
            pass  # Skip if already seeded or fails

    return app

