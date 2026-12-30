"""Authentication routes."""

import re
from datetime import datetime, timedelta, timezone

import jwt
from flask import Blueprint, current_app, g, jsonify, request
from werkzeug.security import (
    check_password_hash,
    generate_password_hash,
)

from device_registry.extensions import db
from device_registry.models import User
from .decorators import token_required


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
@auth_bp.route("/login", methods=["POST"])
def login():
    """Authenticate a user and issue a JWT."""

    data = request.get_json(silent=True)
    errors = {}

    # Validate the request body.
    if not isinstance(data, dict):
        errors["body"] = ["A JSON object is required."]
    else:
        email = data.get("email")
        password = data.get("password")

        if not isinstance(email, str) or not email.strip():
            errors["email"] = ["A valid email is required."]

        if not isinstance(password, str) or not password:
            errors["password"] = ["A password is required."]

    if errors:
        return jsonify({
            "code": "VALIDATION_ERROR",
            "message": "The login information is invalid.",
            "errors": errors,
        }), 400

    # Normalize the email and find the user.
    email = email.strip().lower()
    user = User.query.filter_by(email=email).first()

    # Return the same response for unknown email and wrong password.
    if user is None or not check_password_hash(
        user.password_hash,
        password,
    ):
        return jsonify({
            "code": "INVALID_CREDENTIALS",
            "message": "Email or password is incorrect.",
            "errors": {},
        }), 401

    # Load JWT configuration.
    secret = current_app.config["JWT_SECRET_KEY"]
    lifetime = current_app.config[
        "JWT_ACCESS_TOKEN_LIFETIME_MINUTES"
    ]

    # Calculate token expiration in UTC.
    now = datetime.now(timezone.utc)
    exp = now + timedelta(minutes=lifetime)

    # Build JWT claims.
    payload = {
        "sub": str(user.id),
        "role": user.role,
        "exp": exp,
    }

    # Sign the JWT using HS256.
    token = jwt.encode(
        payload,
        secret,
        algorithm="HS256",
    )

    return jsonify({
        "message": "Login successful.",
        "access_token": token,
        "token_type": "Bearer",
        "expires_in": lifetime * 60,
        "user": {
            "id": user.id,
            "email": user.email,
        },
    }), 200
@auth_bp.route("/me", methods=["GET"])
@token_required
def me():
    """Return information about the authenticated user."""

    user = db.session.get(User, g.user_id)

    if user is None:
        return jsonify({
            "code": "USER_NOT_FOUND",
            "message": "User account not found.",
            "errors": {},
        }), 404

    created_at = user.created_at

    if created_at is not None:
        if created_at.tzinfo is None:
            created_at = created_at.replace(tzinfo=timezone.utc)

        created_at = (
            created_at.astimezone(timezone.utc)
            .isoformat()
            .replace("+00:00", "Z")
        )

    return jsonify({
        "id": user.id,
        "email": user.email,
        "created_at": created_at,
    }), 200
@auth_bp.route("/me", methods=["PATCH"])
@token_required
def update_me():
    """Update the authenticated user's profile."""

    data = request.get_json(silent=True)
    errors = {}

    # Require a JSON object.
    if not isinstance(data, dict):
        errors["body"] = ["A JSON object is required."]

    elif not data:
        errors["body"] = ["At least one field must be provided."]

    else:
        # Only email is allowed to be updated.
        for field in data:
            if field != "email":
                errors[field] = ["This field cannot be updated."]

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

    # Return validation errors.
    if errors:
        return jsonify({
            "code": "VALIDATION_ERROR",
            "message": "The profile update is invalid.",
            "errors": errors,
        }), 400

    # Identify the user using the verified JWT identity.
    user = db.session.get(User, g.user_id)

    if user is None:
        return jsonify({
            "code": "USER_NOT_FOUND",
            "message": "User account not found.",
            "errors": {},
        }), 404

    # Check whether another user already owns this email.
    existing_user = User.query.filter(
        User.email == email,
        User.id != user.id,
    ).first()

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

    # Update only the authenticated user's email.
    user.email = email
    db.session.commit()

    # Format created_at as UTC.
    created_at = user.created_at

    if created_at.tzinfo is None:
        created_at = created_at.replace(tzinfo=timezone.utc)

    created_at = (
        created_at.astimezone(timezone.utc)
        .isoformat()
        .replace("+00:00", "Z")
    )

    # Return the public profile.
    return jsonify({
        "id": user.id,
        "email": user.email,
        "created_at": created_at,
    }), 200
@auth_bp.route("/admin/ping", methods=["GET"])
@token_required
def admin_ping():
    """Test endpoint restricted to administrators."""

    user = db.session.get(User, g.user_id)

    if user is None:
        return jsonify({
            "code": "UNAUTHORIZED",
            "message": "User account not found.",
            "errors": {},
        }), 401

    if user.role != "admin":
        return jsonify({
            "code": "FORBIDDEN",
            "message": "Administrator access is required.",
            "errors": {},
        }), 403

    return jsonify({
        "message": "Admin access granted.",
        "user": {
            "id": user.id,
            "email": user.email,
            "role": user.role,
        },
    }), 200
