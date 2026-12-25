import os
from dotenv import load_dotenv

# Load environment variables before defining configuration classes.
load_dotenv()


class Config:
    """Shared configuration for all environments."""

    SECRET_KEY = os.getenv("SECRET_KEY")
    JWT_SECRET_KEY = os.getenv("JWT_SECRET")

    JWT_ACCESS_TOKEN_LIFETIME_MINUTES = int(
        os.getenv("JWT_ACCESS_TOKEN_LIFETIME_MINUTES", "30")
    )

    SQLALCHEMY_TRACK_MODIFICATIONS = False


class DevelopmentConfig(Config):
    """Local development configuration."""

    DEBUG = True
    SQLALCHEMY_DATABASE_URI = (
        os.getenv("DATABASE_URL") or "sqlite:///dev.db"
    )


class TestingConfig(Config):
    """Testing configuration."""

    TESTING = True
    DEBUG = False
    SECRET_KEY = "testing-only-key"
    JWT_SECRET_KEY = "testing-only-jwt-secret-key-for-device-registry-tests"
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"


class ProductionConfig(Config):
    """Production configuration."""

    DEBUG = False
    SQLALCHEMY_DATABASE_URI = os.getenv("DATABASE_URL")


config_by_name = {
    "development": DevelopmentConfig,
    "testing": TestingConfig,
    "production": ProductionConfig,
}
