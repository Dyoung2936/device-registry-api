# Device Registry API

A Flask backend application for managing personal technology device inventories.

Users will be able to register, authenticate, and manage their own device records.

## Project Status

The project is currently in its initial development stage.

The current foundation includes:
- Flask application factory and configuration.
- Environment-based settings.
- SQLAlchemy database extension.
- Flask-Migrate integration.
- Main application blueprint.

Authentication, device management endpoints, and database models are planned development tasks.

## Requirements

- Python 3.11 or newer
- Git
- A terminal

## Setup

### 1. Clone the repository

    git clone https://github.com/Dyoung2936/device-registry-api.git
    cd device-registry-api

### 2. Create and activate a virtual environment

    python3 -m venv .venv
    source .venv/bin/activate

### 3. Install dependencies

    python -m pip install --upgrade pip
    pip install -r requirements.txt

### 4. Create the environment file

    cp .env.example .env

Configure the environment variables as described below.

### 5. Run the development server

    flask --app 'device_registry:create_app("development")' run

The development server will be available at:

http://127.0.0.1:5000

To verify that the application is responding, visit:

http://127.0.0.1:5000/hello

## Environment Variables

The application uses environment variables for secrets and database configuration.

Copy the example template:

    cp .env.example .env

Configure these variables in your local .env file:

| Variable | Description |
|---|---|
| JWT_SECRET | Secret reserved for signing and verifying JWT authentication tokens. |
| SECRET_KEY | Flask application secret key. |
| DATABASE_URL | SQLAlchemy database connection URL. |

### Generating local secrets

Generate two separate random secrets:

    python -c "import secrets; print('JWT_SECRET=' + secrets.token_urlsafe(48)); print('SECRET_KEY=' + secrets.token_urlsafe(48))"

Copy the generated values into .env, replacing the example placeholders.

### Development database

For local development, leave DATABASE_URL blank:

    DATABASE_URL=

The development configuration will use its default SQLite database.

For other environments, provide an appropriate SQLAlchemy database connection URL.

**Security:** Never commit .env or share its secret values. The .env.example file contains placeholders and is safe to include in Git.

## Database Migrations

Flask-Migrate is installed and initialized in the application factory.

The migration repository has not yet been initialized, and no migration files have been created at this stage.

Database models and migration instructions will be added as development progresses.

## Development Notes

- Work on feature branches rather than directly on main.
- Use focused commits with clear descriptive messages.
- Keep environment secrets and local database files out of Git.
- Update this README as new functionality is implemented.

Docker and Docker Compose instructions will be added when containerization is implemented.
