"""Device management routes."""

from datetime import timezone

from flask import Blueprint, g, jsonify, request

from device_registry.auth.decorators import token_required
from device_registry.extensions import db
from device_registry.models import Device, User


devices_bp = Blueprint("devices", __name__)


def validation_error(errors):
    """Return the API's standard validation error response."""
    return jsonify({
        "code": "VALIDATION_ERROR",
        "message": "The device information is invalid.",
        "errors": errors,
    }), 400


def format_timestamp(value):
    """Format a database timestamp as UTC ISO 8601."""
    if value is None:
        return None

    if value.tzinfo is None:
        value = value.replace(tzinfo=timezone.utc)

    return (
        value.astimezone(timezone.utc)
        .isoformat()
        .replace("+00:00", "Z")
    )


def serialize_device(device):
    """Return the public representation of a device."""
    return {
        "id": device.id,
        "user_id": device.user_id,
        "name": device.name,
        "device_type": device.device_type,
        "manufacturer": device.manufacturer,
        "model": device.model,
        "serial_number": device.serial_number,
        "operating_system": device.operating_system,
        "created_at": format_timestamp(device.created_at),
        "updated_at": format_timestamp(device.updated_at),
    }




def get_owned_device_or_404(device_id):
    """Return a device only when it belongs to the authenticated user."""

    device = db.session.get(Device, device_id)

    if device is None or device.user_id != g.user_id:
        return None, (jsonify({
            "code": "DEVICE_NOT_FOUND",
            "message": "Device not found.",
            "errors": {},
        }), 404)

    return device, None

@devices_bp.route("/devices", methods=["POST"])
@token_required
def create_device():
    """Create a device owned by the authenticated user."""

    data = request.get_json(silent=True)
    errors = {}
    device_data = {}

    allowed_fields = {
        "name",
        "device_type",
        "manufacturer",
        "model",
        "serial_number",
        "operating_system",
    }

    required_fields = {
        "name": 120,
        "device_type": 50,
    }

    optional_fields = {
        "manufacturer": 100,
        "model": 100,
        "serial_number": 100,
        "operating_system": 100,
    }

    # Require a JSON object.
    if not isinstance(data, dict):
        errors["body"] = ["A JSON object is required."]

    else:
        # Reject fields that the client is not allowed to set.
        for field in data:
            if field not in allowed_fields:
                errors[field] = ["This field is not allowed."]

        # Validate required fields.
        for field, max_length in required_fields.items():
            if field not in data:
                errors[field] = ["This field is required."]

            elif not isinstance(data[field], str):
                errors[field] = ["This field must be a string."]

            else:
                value = data[field].strip()

                if not value:
                    errors[field] = ["This field cannot be empty."]
                elif len(value) > max_length:
                    errors[field] = [
                        f"This field cannot exceed {max_length} characters."
                    ]
                else:
                    device_data[field] = value

        # Validate optional fields.
        for field, max_length in optional_fields.items():
            if field not in data:
                continue

            value = data[field]

            if value is None:
                device_data[field] = None

            elif not isinstance(value, str):
                errors[field] = ["This field must be a string or null."]

            else:
                value = value.strip()

                if not value:
                    device_data[field] = None
                elif len(value) > max_length:
                    errors[field] = [
                        f"This field cannot exceed {max_length} characters."
                    ]
                else:
                    device_data[field] = value

    if errors:
        return validation_error(errors)

    # Confirm that the authenticated account still exists.
    user = db.session.get(User, g.user_id)

    if user is None:
        return jsonify({
            "code": "USER_NOT_FOUND",
            "message": "User account not found.",
            "errors": {},
        }), 404

    # Ownership always comes from the verified JWT identity.
    device = Device(
        user_id=user.id,
        **device_data,
    )

    db.session.add(device)
    db.session.commit()

    return jsonify({
        "message": "Device created successfully.",
        "device": serialize_device(device),
    }), 201


@devices_bp.route("/devices", methods=["GET"])
@token_required
def list_devices():
    """List the authenticated user's devices with pagination."""

    page_value = request.args.get("page", "1")
    per_page_value = request.args.get("per_page", "10")
    errors = {}

    # Validate page number.
    page_value = page_value.strip()

    if not page_value.isascii() or not page_value.isdecimal():
        errors["page"] = ["Page must be a positive integer."]
    else:
        page = int(page_value)
        if page <= 0:
            errors["page"] = ["Page must be a positive integer."]

    # Validate page size.
    per_page_value = per_page_value.strip()

    if not per_page_value.isascii() or not per_page_value.isdecimal():
        errors["per_page"] = ["Per-page must be a positive integer."]
    else:
        per_page = int(per_page_value)

        if per_page <= 0:
            errors["per_page"] = [
                "Per-page must be a positive integer."
            ]
        elif per_page > 50:
            errors["per_page"] = [
                "Per-page cannot exceed 50."
            ]

    if errors:
        return validation_error(errors)

    # Count only devices belonging to the authenticated user.
    total = db.session.scalar(
        db.select(db.func.count(Device.id))
        .where(Device.user_id == g.user_id)
    ) or 0

    # Calculate the offset for the requested page.
    offset = (page - 1) * per_page

    # Retrieve only this user's devices in stable ID order.
    devices = db.session.scalars(
        db.select(Device)
        .where(Device.user_id == g.user_id)
        .order_by(Device.id)
        .limit(per_page)
        .offset(offset)
    ).all()

    pages = (total + per_page - 1) // per_page

    return jsonify({
        "items": [
            serialize_device(device)
            for device in devices
        ],
        "page": page,
        "per_page": per_page,
        "total": total,
        "pages": pages,
    }), 200




@devices_bp.route("/devices/<int:device_id>", methods=["GET"])
@token_required
def get_device(device_id):
    """Retrieve a device owned by the authenticated user."""

    device, error = get_owned_device_or_404(device_id)

    if error is not None:
        return error

    return jsonify({
        "device": serialize_device(device),
    }), 200


@devices_bp.route("/devices/<int:device_id>", methods=["PATCH"])
@token_required
def update_device(device_id):
    """Update an existing device."""

    device, error = get_owned_device_or_404(device_id)

    if error is not None:
        return error

    data = request.get_json(silent=True)
    errors = {}
    updates = {}

    required_fields = {
        "name": 120,
        "device_type": 50,
    }

    optional_fields = {
        "manufacturer": 100,
        "model": 100,
        "serial_number": 100,
        "operating_system": 100,
    }

    allowed_fields = set(required_fields) | set(optional_fields)

    if not isinstance(data, dict):
        errors["body"] = ["A JSON object is required."]

    elif not data:
        errors["body"] = ["At least one field must be provided."]

    else:
        for field in data:
            if field not in allowed_fields:
                errors[field] = ["This field cannot be updated."]

        for field, max_length in required_fields.items():
            if field not in data:
                continue

            value = data[field]

            if not isinstance(value, str):
                errors[field] = ["This field must be a string."]
            else:
                value = value.strip()

                if not value:
                    errors[field] = ["This field cannot be empty."]
                elif len(value) > max_length:
                    errors[field] = [
                        f"This field cannot exceed {max_length} characters."
                    ]
                else:
                    updates[field] = value

        for field, max_length in optional_fields.items():
            if field not in data:
                continue

            value = data[field]

            if value is None:
                updates[field] = None

            elif not isinstance(value, str):
                errors[field] = [
                    "This field must be a string or null."
                ]

            else:
                value = value.strip()

                if not value:
                    updates[field] = None
                elif len(value) > max_length:
                    errors[field] = [
                        f"This field cannot exceed {max_length} characters."
                    ]
                else:
                    updates[field] = value

    if errors:
        return validation_error(errors)

    for field, value in updates.items():
        setattr(device, field, value)

    db.session.commit()

    return jsonify({
        "message": "Device updated successfully.",
        "device": serialize_device(device),
    }), 200


@devices_bp.route("/devices/<int:device_id>", methods=["DELETE"])
@token_required
def delete_device(device_id):
    """Delete a device by its primary key."""

    device, error = get_owned_device_or_404(device_id)

    if error is not None:
        return error

    db.session.delete(device)
    db.session.commit()

    return jsonify({
        "message": "Device deleted successfully.",
        "device_id": device_id,
    }), 200
