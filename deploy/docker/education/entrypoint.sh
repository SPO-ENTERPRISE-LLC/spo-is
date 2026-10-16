#!/bin/sh
set -e

echo "Waiting for postgres at ${POSTGRES_HOST}:${POSTGRES_PORT}..."
until python -c "
import os, socket, sys
s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
s.settimeout(1)
try:
    s.connect((os.environ['POSTGRES_HOST'], int(os.environ['POSTGRES_PORT'])))
except Exception:
    sys.exit(1)
finally:
    s.close()
"; do
  sleep 1
done

echo "Postgres is up, running migrations..."
cd /app/services/education

PYTHONPATH=/app/services/education alembic upgrade head


echo "Starting education service..."
exec "$@"
