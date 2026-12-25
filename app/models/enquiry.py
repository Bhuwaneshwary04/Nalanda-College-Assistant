
from datetime import datetime, timezone

from app.extensions import db


class Enquiry(db.Model):

    __tablename__ = "enquiries"

    # Primary Key
    enquiry_id = db.Column(
        db.Integer,
        primary_key=True
    )

    # Foreign Key: User who submitted the enquiry
    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.user_id"),
        nullable=False
    )

    # Foreign Key: Admin handling the enquiry
    handled_by_admin_id = db.Column(
        db.Integer,
        db.ForeignKey("admin.admin_id"),
        nullable=True
    )

    # Enquiry details
    subject = db.Column(
        db.String(200),
        nullable=False
    )

    message = db.Column(
        db.Text,
        nullable=False
    )

    # Enquiry status
    status = db.Column(
        db.String(30),
        default="Pending",
        nullable=False
    )

    # Enquiry submission date
    created_at = db.Column(
        db.DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    # Relationships
    user = db.relationship("User")
    handled_by = db.relationship("Admin")
