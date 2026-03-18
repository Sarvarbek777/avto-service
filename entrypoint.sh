#!/bin/sh

echo "Waiting for postgres..."

# Keep checking until Postgres is ready
while ! nc -z db 5432; do
  sleep 1
done

echo "PostgreSQL started"

# Run migrations and start server
python manage.py migrate
python manage.py runserver 0.0.0.0:8000
