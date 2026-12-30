# Device Registry API

A Flask backend API for managing personal technology device inventories.

Users can register, authenticate, and create, view, update, and delete their own device records. Each device belongs to one authenticated user.

## Project Status

The API currently includes:

- Flask application factory and environment-based configuration.
- User registration and password hashing.
- JWT authentication and protected routes.
- User profile read and update endpoints.
- Role-based authorization and admin functionality.
- Device creation, listing, retrieval, updating, and deletion.
- Device ownership enforcement.
- Request validation and consistent JSON error responses.
- Paginated device listings.
- SQLAlchemy models and Flask-Migrate database migrations.
- Docker and Docker Compose support with PostgreSQL.

The API is publicly deployed and has been verified with registration,
login, authenticated profile access, and database-backed device operations.

## Live Deployment

- **API base URL:** https://device-registry-api.onrender.com
- **Health check:** https://device-registry-api.onrender.com/health
- **Application host:** Render, using the repository Dockerfile.
- **Database:** Managed PostgreSQL hosted by Neon.

Render builds the Docker image from this repository. The
`docker-entrypoint.sh` startup script applies database migrations before
starting Gunicorn. The production database URL and application secrets are
configured as Render environment variables and are not stored in this
repository.

The free Render web service may spin down after inactivity. The first request
after an idle period can take longer while the service starts.

The API's health endpoint is `/health`. The root path `/` is not an API
endpoint.

### Deployment Verification

The hosted deployment was tested on December 30, 2026.

| Verification | Observed result |
|---|---|
| PostgreSQL connection and migrations | All three migrations applied |
| Gunicorn startup | Listening on Render port 10000 |
| `GET /health` | HTTP 200 |
| `POST /auth/register` | HTTP 201 |
| `POST /auth/login` | HTTP 200 |
| `GET /auth/me` with JWT | HTTP 200 |
| `POST /devices` with JWT | HTTP 201 |
| `GET /devices` with JWT | HTTP 200 |

The device creation test was followed by a device-list request that returned
the newly created database record.

## Requirements

For local development:

- Python 3.11 or newer
- Git
- A terminal

For Docker Compose:

- Docker Engine
- Docker Compose V2

## Clone the Repository

    git clone https://github.com/Dyoung2936/device-registry-api.git
    cd device-registry-api

## Local Development Setup

### 1. Create and activate a virtual environment

    python3 -m venv .venv
    source .venv/bin/activate

### 2. Install dependencies

    python -m pip install --upgrade pip
    pip install -r requirements.txt

### 3. Configure environment variables

    cp .env.example .env

Generate separate secrets:

    python -c "import secrets; print('JWT_SECRET=' + secrets.token_urlsafe(48)); print('SECRET_KEY=' + secrets.token_urlsafe(48))"

Copy the generated values into `.env`.

For local development, leave `DATABASE_URL` blank. The development configuration uses SQLite by default.

### 4. Apply database migrations

    flask --app 'device_registry:create_app("development")' db upgrade

### 5. Start the development server

    flask --app 'device_registry:create_app("development")' run

The development server runs at:

    http://127.0.0.1:5000

Verify the API:

    curl -i http://127.0.0.1:5000/health

## Running with Docker Compose

Docker Compose runs the Flask API and PostgreSQL database together.

### 1. Create the environment file

    cp .env.example .env

Edit `.env` and provide:

- A generated `JWT_SECRET`.
- A generated `SECRET_KEY`.
- `POSTGRES_DB=device_registry`.
- `POSTGRES_USER=device_registry_user`.
- A strong, unique `POSTGRES_PASSWORD`.

Generate a PostgreSQL password with:

    openssl rand -hex 32

Leave `DATABASE_URL` blank in the host `.env` file. Compose constructs the PostgreSQL connection URL for the Flask container using the `db` service hostname.

Never commit `.env` or share its secret values.

### 2. Validate the Compose configuration

    docker compose config --quiet

### 3. Build and start the application

    docker compose up --build -d

The stack contains:

- `web`: Flask API served by Gunicorn.
- `db`: PostgreSQL 16 database.

The API is published locally at:

    http://127.0.0.1:8001

The database is accessible internally to the Flask container at `db:5432`. PostgreSQL does not need a published host port.

### 4. Check service status and logs

    docker compose ps

    docker compose logs --tail=100 web

    docker compose logs --tail=100 db

The database health check must pass before the Flask service starts.

The web container automatically runs Flask-Migrate migrations before starting Gunicorn.

You do not need to run `flask db upgrade` manually for the normal Compose startup.

### 5. Verify the health endpoint

    curl -i http://127.0.0.1:8001/health

Expected result: HTTP 200 OK.

## Authentication and Device Smoke Test

The following commands provide a basic registration, login, and device-creation test. Run them in the same terminal from the project root.

Register a test user:

    curl -i -X POST http://127.0.0.1:8001/auth/register \
      -H "Content-Type: application/json" \
      -d '{"email":"developer@example.test","password":"change-this-password"}'

Log in and capture the access token:

    LOGIN_RESPONSE=$(curl -fsS -X POST http://127.0.0.1:8001/auth/login \
      -H "Content-Type: application/json" \
      -d '{"email":"developer@example.test","password":"change-this-password"}')

    TOKEN=$(printf '%s' "$LOGIN_RESPONSE" | python -c 'import json,sys; print(json.load(sys.stdin)["access_token"])')

Create a device:

    curl -i -X POST http://127.0.0.1:8001/devices \
      -H "Content-Type: application/json" \
      -H "Authorization: Bearer $TOKEN" \
      -d '{"name":"Development Laptop","device_type":"laptop","manufacturer":"HP","operating_system":"Linux"}'

List the authenticated user's devices:

    curl -i http://127.0.0.1:8001/devices \
      -H "Authorization: Bearer $TOKEN"

Clear the token when finished:

    unset TOKEN LOGIN_RESPONSE

Expected statuses:

- Registration: HTTP 201 Created.
- Login: HTTP 200 OK.
- Device creation: HTTP 201 Created.
- Device listing: HTTP 200 OK.

Use a fresh email address for each registration test.

## Database Migrations

Flask-Migrate and Alembic manage database schema changes.

The migration repository currently includes migrations for:

- Creating the users table.
- Adding the user role.
- Creating the devices table.

For local development, apply migrations with:

    flask --app 'device_registry:create_app("development")' db upgrade

For Docker Compose, migrations run automatically when the web container starts, before Gunicorn launches.

## Database Persistence

Docker Compose uses the named volume:

    device-registry-postgres-data

It stores PostgreSQL data independently of the database container.

Stop and remove the Compose containers while preserving database records:

    docker compose down

Start the stack again:

    docker compose up -d

The existing PostgreSQL data remains available.

**Warning:** `docker compose down -v` removes named volumes and deletes the persistent Compose database data. Only use it when intentionally resetting the database.

## Useful Docker Compose Commands

Check service status:

    docker compose ps

Follow Flask logs:

    docker compose logs -f web

Restart services:

    docker compose restart

Stop services while preserving database data:

    docker compose down

Rebuild and restart:

    docker compose up --build -d

## Environment Variables

| Variable | Purpose |
|---|---|
| `JWT_SECRET` | Signs and verifies JWT authentication tokens. |
| `SECRET_KEY` | Flask application secret. |
| `DATABASE_URL` | SQLAlchemy database connection URL. |
| `POSTGRES_DB` | PostgreSQL database name. |
| `POSTGRES_USER` | PostgreSQL database user. |
| `POSTGRES_PASSWORD` | PostgreSQL database password. |

**Security:** `.env` contains private values and must never be committed. `.env.example` contains placeholders and can safely be tracked in Git.

## Development and Git Practices

- Work on feature branches rather than directly on `main`.
- Use focused commits with descriptive messages.
- Keep secrets, virtual environments, and local database files out of Git.
- Create database migrations when model changes require schema changes.
- Verify the application and its database before publishing a release.
- Keep README instructions aligned with the exact version being deployed.
