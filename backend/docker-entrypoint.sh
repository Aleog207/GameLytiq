#!/bin/sh
set -e

echo "Running database migrations..."
alembic upgrade head

echo "Seeding admin user..."
python -m app.scripts.seed_user

echo "Starting server..."
exec uvicorn app.main:app --host 0.0.0.0 --port 8000
