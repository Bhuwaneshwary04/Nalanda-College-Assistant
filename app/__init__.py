
from pathlib import Path
from datetime import timezone, timedelta
from flask import Flask, redirect, url_for, render_template

from config import Config
from app.extensions import db, login_manager, migrate, csrf


# Load the logged-in admin from the database
@login_manager.user_loader
def load_admin(admin_id):

    from app.models.admin import Admin

    try:
        return db.session.get(Admin, int(admin_id))

    except (TypeError, ValueError):
        return None


def create_app():

    # Find the main project directory
    project_root = Path(__file__).resolve().parent.parent

    # Create the database instance directory
    instance_dir = project_root / "instance"
    instance_dir.mkdir(parents=True, exist_ok=True)

    # Create Flask application
    app = Flask(
        __name__,
        template_folder=str(project_root / "templates"),
        static_folder=str(project_root / "static"),
        static_url_path="/static",
        instance_path=str(instance_dir),
        instance_relative_config=True
    )

    # Load application settings
    app.config.from_object(Config)

    # Convert stored UTC timestamps to Indian Standard Time
    @app.template_filter("ist_datetime")
    def ist_datetime(value, fmt="%d %b %Y, %I:%M %p"):

        if value is None:
            return "-"

        if value.tzinfo is None:
            value = value.replace(tzinfo=timezone.utc)

        ist = timezone(timedelta(hours=5, minutes=30))

        return value.astimezone(ist).strftime(fmt)


    # Initialize Flask extensions
    db.init_app(app)
    login_manager.init_app(app)
    csrf.init_app(app)

    # Configure Admin Login
    login_manager.login_view = "admin.login"
    login_manager.login_message = "Please log in to access the admin area."
    login_manager.login_message_category = "warning"

    # Import database models
    from . import models

    # Initialize database migrations
    migrate.init_app(app, db)

    # Register Admin Blueprint
    from app.admin.routes import admin_bp
    app.register_blueprint(admin_bp, url_prefix="/admin")

    # Register Chatbot Blueprint
    from app.chatbot.routes import chatbot_bp
    app.register_blueprint(chatbot_bp)

          # College Homepage
    @app.route("/")
    def index():
        return render_template("user/index.html")

    # Student Chatbot Page
    @app.route("/chat.html")
    def chat_page():
        return redirect(url_for("index"))

    return app
