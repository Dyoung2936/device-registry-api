from flask import Flask, jsonify

from .config import config_by_name


def create_app(config_name):
    app = Flask(__name__)

    # Select configuration
    if config_name not in config_by_name:
        raise ValueError(f"Unknown configuration: {config_name}")

    app.config.from_object(config_by_name[config_name])

    # Initialize extensions
    from .extensions import db, migrate

    db.init_app(app)
    migrate.init_app(app, db)

    # Import models so SQLAlchemy registers their tables
    from . import models

    # Register blueprints
    from .main.routes import main_bp
    from .auth.routes import auth_bp
    from .devices.routes import devices_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(devices_bp)


    @app.errorhandler(404)
    def handle_route_not_found(error):
        """Return a consistent JSON response for unknown routes."""
        return jsonify({
            "code": "ROUTE_NOT_FOUND",
            "message": "The requested URL was not found.",
            "errors": {},
        }), 404


    @app.errorhandler(405)
    def handle_method_not_allowed(error):
        """Return JSON when an HTTP method is not supported."""
        return jsonify({
            "code": "METHOD_NOT_ALLOWED",
            "message": "The requested method is not allowed on this URL.",
            "errors": {},
        }), 405

    @app.errorhandler(500)
    def handle_internal_server_error(error):
        """Return a safe JSON response for unexpected server errors."""
        return jsonify({
            "code": "INTERNAL_SERVER_ERROR",
            "message": "An unexpected error occurred on the server.",
            "errors": {},
        }), 500

    return app
