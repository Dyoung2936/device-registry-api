"""Reusable authentication decorators."""

from functools import wraps

import jwt
from flask import current_app, g, jsonify, request


def token_required(view_function):
    """Require a valid JWT Bearer token before running a route."""

    @wraps(view_function)
    def wrapped_view(*args, **kwargs):

        # Read the Authorization header.
        auth_header = request.headers.get("Authorization", "")
        parts = auth_header.split()

        # Require the Bearer authentication scheme.
        if len(parts) != 2 or parts[0].lower() != "bearer":
            return jsonify({
                "code": "UNAUTHORIZED",
                "message": "A valid Bearer token is required.",
                "errors": {},
            }), 401

        token = parts[1]

        # Load the JWT signing secret.
        secret = current_app.config.get("JWT_SECRET_KEY")

        if not isinstance(secret, str) or not secret:
            return jsonify({
                "code": "UNAUTHORIZED",
                "message": "A valid Bearer token is required.",
                "errors": {},
            }), 401

        try:
            # Verify the signature, expiration, and required claims.
            payload = jwt.decode(
                token,
                secret,
                algorithms=["HS256"],
                options={"require": ["sub", "exp"]},
            )

            # Convert the subject into a positive integer user ID.
            user_id = int(payload["sub"])

            if user_id <= 0:
                raise ValueError("Invalid user ID.")

        except jwt.ExpiredSignatureError:
            return jsonify({
                "code": "UNAUTHORIZED",
                "message": "Access token has expired.",
                "errors": {},
            }), 401

        except (
            jwt.PyJWTError,
            TypeError,
            ValueError,
            KeyError,
            OverflowError,
        ):
            return jsonify({
                "code": "UNAUTHORIZED",
                "message": "A valid Bearer token is required.",
                "errors": {},
            }), 401

        # Make the verified identity available to the route.
        g.user_id = user_id

        # Only execute the route after successful authentication.
        return view_function(*args, **kwargs)

    return wrapped_view
