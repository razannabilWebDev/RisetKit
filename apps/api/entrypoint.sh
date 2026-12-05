#!/bin/sh
set -e

# Wait for PostgreSQL using the installed psycopg driver (no shell secret echo).
python - <<'PY'
import os
import time

from sqlalchemy import create_engine, text

url = os.environ["DATABASE_URL"]
engine = create_engine(url, pool_pre_ping=True)
for attempt in range(60):
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
        print("database ready")
        break
    except Exception:
        time.sleep(1)
else:
    raise SystemExit("database did not become ready in time")
PY

alembic upgrade head
exec "$@"
