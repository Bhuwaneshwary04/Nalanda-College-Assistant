
from datetime import datetime, timezone

from app.extensions import db


class ChatMessage(db.Model):

    __tablename__ = "chat_messages"

    # Primary Key
    message_id = db.Column(
        db.Integer,
        primary_key=True
    )

    # Foreign Key: Chat session
    session_id = db.Column(
        db.Integer,
        db.ForeignKey("chat_sessions.session_id"),
        nullable=False
    )

    # Foreign Key: Matched FAQ (optional)
    matched_faq_id = db.Column(
        db.Integer,
        db.ForeignKey("faqs.faq_id"),
        nullable=True
    )

    # Message details
    sender = db.Column(
        db.String(10),
        nullable=False
    )

    message_text = db.Column(
        db.Text,
        nullable=False
    )

    is_answered = db.Column(
        db.Boolean,
        default=False,
        nullable=False
    )

    # Message creation date
    created_at = db.Column(
        db.DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    # Relationships
    session = db.relationship("ChatSession")
    matched_faq = db.relationship("FAQ")
