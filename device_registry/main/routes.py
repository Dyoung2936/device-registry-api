from flask import Blueprint

main_bp = Blueprint("main", __name__)


@main_bp.route("/hello", methods=["GET"])
def hello():
    return "Device Registry API is running!"
