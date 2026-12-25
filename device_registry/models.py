"""Database models for the Device Registry API."""

from datetime import datetime, timezone

from .extensions import db


class User(db.Model):
    """A registered user account."""

    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)

    email = db.Column(
        db.String(255),
        unique=True,
        nullable=False,
    )

    password_hash = db.Column(
        db.String(255),
        nullable=False,
    )

    created_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
    )
    role = db.Column(
        db.String(20),
        nullable=False,
        default="user",
        server_default="user",
    )
