#!/usr/bin/env sh
set -e

# Wait for Postgres to accept connections. docker-compose's `depends_on`
# healthcheck condition already gates container start, but this loop is a
# defensive second layer (e.g. useful outside compose, or brief restarts).
if [ -n "$POSTGRES_HOST" ]; then
  echo "Waiting for database at $POSTGRES_HOST:${POSTGRES_PORT:-5432}..."
  attempt=0
  max_attempts=30
  until python -c "
import socket, sys, os
s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
s.settimeout(1)
try:
    s.connect((os.environ['POSTGRES_HOST'], int(os.environ.get('POSTGRES_PORT', 5432))))
    s.close()
except OSError:
    sys.exit(1)
" ; do
    attempt=$((attempt + 1))
    if [ "$attempt" -ge "$max_attempts" ]; then
      echo "Database did not become available in time." >&2
      exit 1
    fi
    sleep 1
  done
  echo "Database is up."
fi

echo "Applying database migrations..."
python manage.py migrate --noinput

echo "Seeding initial data (no-op if already seeded)..."
python manage.py seed_data

echo "Collecting static files..."
python manage.py collectstatic --noinput

echo "Starting application..."
exec "$@"
