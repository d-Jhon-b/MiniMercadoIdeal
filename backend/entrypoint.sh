#!/bin/sh
set -e

echo "Applying Alembic database migrations..."
alembic upgrade head

PORT_VALUE="${PORT:-8000}"
echo "Starting Uvicorn on 0.0.0.0:${PORT_VALUE}..."
exec uvicorn app.main:app --host 0.0.0.0 --port "${PORT_VALUE}"
