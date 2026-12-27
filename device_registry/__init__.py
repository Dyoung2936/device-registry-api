from flask import Flask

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

    return app
