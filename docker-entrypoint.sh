#!/bin/sh
set -eu

PORT="${PORT:-8000}"
WEB_CONCURRENCY="${WEB_CONCURRENCY:-2}"

echo "========== APPLYING DATABASE MIGRATIONS =========="

python -m flask \
    --app 'device_registry:create_app("production")' \
    db upgrade

echo "========== STARTING GUNICORN =========="

exec gunicorn \
    --bind "0.0.0.0:${PORT}" \
    --workers "${WEB_CONCURRENCY}" \
    --no-control-socket \
    --access-logfile - \
    --error-logfile - \
    'device_registry:create_app("production")'
