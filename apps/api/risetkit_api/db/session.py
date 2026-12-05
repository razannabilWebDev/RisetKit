"""SQLAlchemy engine/session and a safe readiness probe.

SQLAlchemy is confined to infrastructure modules; domain/application code does
not import it.
"""

from __future__ import annotations

from collections.abc import Iterator

from risetkit_core.config import get_settings
from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session, sessionmaker

_settings = get_settings()

engine: Engine = create_engine(
    _settings.database_url,
    pool_pre_ping=True,
    future=True,
)

SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


def get_session() -> Iterator[Session]:
    """Yield a scoped database session for dependency injection."""
    with SessionLocal() as session:
        yield session


def check_database() -> bool:
    """Return True when PostgreSQL responds to a trivial query.

    Only a boolean is exposed to callers — connection strings (which contain
    credentials) are never returned or logged.
    """
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
    except Exception:
        return False
    return True
