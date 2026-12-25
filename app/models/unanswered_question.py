
from datetime import datetime, timezone

from app.extensions import db


class UnansweredQuestion(db.Model):

    __tablename__ = "unanswered_questions"

    # Primary Key
    unanswered_id = db.Column(
        db.Integer,
        primary_key=True
    )

    # Foreign Key: Original unanswered chat message
    message_id = db.Column(
        db.Integer,
        db.ForeignKey("chat_messages.message_id"),
        unique=True,
        nullable=False
    )

    # Foreign Key: Admin who reviews the question
    reviewed_by_admin_id = db.Column(
        db.Integer,
        db.ForeignKey("admin.admin_id"),
        nullable=True
    )

    # Question review status
    status = db.Column(
        db.String(20),
        default="Pending",
        nullable=False
    )

    # Record creation date
    created_at = db.Column(
        db.DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    # Relationships
    message = db.relationship("ChatMessage")
    reviewed_by = db.relationship("Admin")
