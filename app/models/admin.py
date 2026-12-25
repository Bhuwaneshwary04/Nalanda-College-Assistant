from datetime import datetime, timezone

from flask_login import UserMixin
from app.extensions import db


class Admin(UserMixin, db.Model):

    __tablename__ = "admin"

    # Primary Key
    admin_id = db.Column(
        db.Integer,
        primary_key=True
    )

    # Admin login details
    username = db.Column(
        db.String(80),
        unique=True,
        nullable=False
    )

    password_hash = db.Column(
        db.String(255),
        nullable=False
    )

    # Account creation date
    created_at = db.Column(
        db.DateTime,
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    # Flask-Login uses this to identify the admin
    def get_id(self):
        return str(self.admin_id)