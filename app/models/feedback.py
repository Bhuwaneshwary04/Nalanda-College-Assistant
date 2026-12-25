
from datetime import datetime, timezone

from app.extensions import db


class Feedback(db.Model):

    __tablename__ = "feedback"

    # Primary Key
    feedback_id = db.Column(
        db.Integer,
        primary_key=True
    )

    # Foreign Key: Chatbot response receiving feedback
    message_id = db.Column(
        db.Integer,
        db.ForeignKey("chat_messages.message_id"),
        unique=True,
        nullable=False
    )

    # Student rating (1 to 5)
    rating = db.Column(
        db.Integer,
        nullable=False
    )

    # Optional feedback comment
    comment = db.Column(
        db.Text,
        nullable=True
    )

    # Feedback submission date
    submitted_at = db.Column(
        db.DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    # Relationship with CHAT_MESSAGE
    message = db.relationship("ChatMessage")

    # Validate rating between 1 and 5
    __table_args__ = (
        db.CheckConstraint(
            "rating >= 1 AND rating <= 5",
            name="check_feedback_rating"
        ),
    )
