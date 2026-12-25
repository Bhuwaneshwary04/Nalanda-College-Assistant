
from datetime import datetime, timezone

from app.extensions import db


class FAQ(db.Model):

    __tablename__ = "faqs"

    # Primary Key
    faq_id = db.Column(
        db.Integer,
        primary_key=True
    )

    # Foreign Key: Admin who manages this FAQ
    admin_id = db.Column(
        db.Integer,
        db.ForeignKey("admin.admin_id"),
        nullable=False
    )

    # Main FAQ question
    question = db.Column(
        db.Text,
        nullable=False
    )

    # Alternative ways of asking the same question
    question_variants = db.Column(
        db.Text,
        nullable=True
    )

    # FAQ answer
    answer = db.Column(
        db.Text,
        nullable=False
    )

    # FAQ category
    category = db.Column(
        db.String(100),
        nullable=False
    )

    # Timestamps
    created_at = db.Column(
        db.DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    updated_at = db.Column(
        db.DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False
    )
