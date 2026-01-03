#!/bin/sh
set -e

echo "Waiting for database..."
while ! python -c "from app.database import engine; engine.connect()" 2>/dev/null; do
    sleep 1
done
echo "Database is ready!"

echo "Running migrations..."
alembic upgrade head
echo "Migrations complete!"

echo "Seeding database..."
python -m scripts.seed_data || echo "Seeding skipped (no seed data or API key)"

echo "Starting application..."
exec uvicorn app.main:app --host 0.0.0.0 --port 8000
