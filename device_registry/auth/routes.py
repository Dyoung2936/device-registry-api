"""Authentication routes."""

import re
from datetime import timezone

from flask import Blueprint, jsonify, request
from werkzeug.security import generate_password_hash

from device_registry.extensions import db
from device_registry.models import User


auth_bp = Blueprint(
    "auth",
    __name__,
    url_prefix="/auth",
)


@auth_bp.route("/register", methods=["POST"])
def register():
    """Register a new user account."""

    data = request.get_json(silent=True)
    errors = {}

    # The request body must be a JSON object.
    if not isinstance(data, dict):
        errors["body"] = ["A JSON object is required."]

    else:
        # Validate email.
        if "email" not in data:
            errors["email"] = ["This field is required."]

        elif not isinstance(data["email"], str):
            errors["email"] = ["This field must be a string."]

        else:
            email = data["email"].strip().lower()

            if not email:
                errors.setdefault("email", []).append(
                    "Email cannot be empty."
                )
            else:
                if len(email) > 255:
                    errors.setdefault("email", []).append(
                        "Email cannot exceed 255 characters."
                    )

                if not re.fullmatch(
                    r"[^@\s]+@[^@\s]+\.[^@\s]+",
                    email,
                ):
                    errors.setdefault("email", []).append(
                        "A valid email address is required."
                    )

        # Validate password.
        if "password" not in data:
            errors["password"] = ["This field is required."]

        elif not isinstance(data["password"], str):
            errors["password"] = ["This field must be a string."]

        else:
            password = data["password"]

            if not password:
                errors.setdefault("password", []).append(
                    "Password cannot be empty."
                )

            if len(password) < 8:
                errors.setdefault("password", []).append(
                    "Password must be at least 8 characters."
                )

            if len(password) > 128:
                errors.setdefault("password", []).append(
                    "Password cannot exceed 128 characters."
                )

    # Return validation errors.
    if errors:
        return jsonify({
            "code": "VALIDATION_ERROR",
            "message": "The registration information is invalid.",
            "errors": errors,
        }), 400

    # Check whether this email is already registered.
    existing_user = User.query.filter_by(email=email).first()

    if existing_user:
        return jsonify({
            "code": "EMAIL_ALREADY_REGISTERED",
            "message": "An account with this email already exists.",
            "errors": {
                "email": [
                    "This email address is already registered."
                ]
            },
        }), 409

    # Hash the password before storing it.
    password_hash = generate_password_hash(password)

    # Create the new user.
    user = User(
        email=email,
        password_hash=password_hash,
    )

    db.session.add(user)
    db.session.commit()

    # Format the timestamp consistently as UTC.
    created_at = user.created_at

    if created_at.tzinfo is None:
        created_at = created_at.replace(tzinfo=timezone.utc)

    created_at = (
        created_at.astimezone(timezone.utc)
        .isoformat()
        .replace("+00:00", "Z")
    )

    # Return only safe user information.
    return jsonify({
        "message": "User registered successfully.",
        "user": {
            "id": user.id,
            "email": user.email,
            "created_at": created_at,
        },
    }), 201
