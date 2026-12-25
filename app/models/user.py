
from datetime import datetime, timezone

from app.extensions import db


class User(db.Model):

    __tablename__ = "users"

    # Primary Key
    user_id = db.Column(
        db.Integer,
        primary_key=True
    )

    # User details
    full_name = db.Column(
        db.String(120),
        nullable=True
    )

    email = db.Column(
        db.String(255),
        nullable=True
    )

    phone = db.Column(
        db.String(20),
        nullable=True
    )

    # Account creation date
    created_at = db.Column(
        db.DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    # Relationship with CHAT_SESSION
    chat_sessions = db.relationship(
        "ChatSession",
        back_populates="user",
        lazy=True
    )
