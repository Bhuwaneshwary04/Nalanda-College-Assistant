
from datetime import datetime, timezone

from app.extensions import db


class ChatSession(db.Model):

    __tablename__ = "chat_sessions"

    # Primary Key
    session_id = db.Column(
        db.Integer,
        primary_key=True
    )

    # Foreign Key: User who started the session
    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.user_id"),
        nullable=False
    )

    # Unique session identifier
    session_token = db.Column(
        db.String(100),
        unique=True,
        nullable=False
    )

    # Session timestamps
    started_at = db.Column(
        db.DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    ended_at = db.Column(
        db.DateTime(timezone=True),
        nullable=True
    )

    # Relationship with USER
    user = db.relationship(
        "User",
        back_populates="chat_sessions"
    )
