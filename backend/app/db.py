# FILE:        backend/app/db.py
# PURPOSE:     Connects to the SQLite database and hands each request its own database session.
# OWNER:       Maruf (board row T1)
# DEPENDS ON:  app/config.py (database address)
# USED BY:     app/models.py (Base), every route through the `get_db` dependency, app/seed.py, tests
# STATUS:      REAL
# DATA:        Synthetic only.
# AI NOTE:     A "session" here is a SQLAlchemy database session (a unit of work), not the login
#              session cookie. Each request gets a fresh one and it is always closed afterwards.

from collections.abc import Iterator

from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker


class Base(DeclarativeBase):
    """Parent class of every table in app/models.py."""


def normalize_url(url: str) -> str:
    """Make a hosted Postgres address usable by SQLAlchemy with the psycopg driver.

    Neon and Render hand out `postgresql://...` (or the older `postgres://...`). SQLAlchemy needs the driver
    named in the scheme, so those become `postgresql+psycopg://...`. SQLite and already-named URLs are unchanged.
    """
    for old in ("postgres://", "postgresql://"):
        if url.startswith(old):
            return "postgresql+psycopg://" + url[len(old):]
    return url


def make_engine(url: str) -> Engine:
    """Create the database engine.

    `check_same_thread=False` is needed for SQLite because FastAPI may handle one request on a
    different thread from the one that opened the connection. It is safe here because every
    request uses its own session.
    """
    url = normalize_url(url)
    if url.startswith("sqlite"):
        return create_engine(url, connect_args={"check_same_thread": False})
    # Postgres (hosted): pre-ping drops connections the host closed while the free service slept. No prepared
    # statements, because Neon's pooled address (pgbouncer) does not allow them.
    return create_engine(url, pool_pre_ping=True, connect_args={"prepare_threshold": None})


# Filled in by app/main.py when the app is created (and by tests with a temporary database).
SessionLocal: sessionmaker[Session] = sessionmaker(autoflush=False, expire_on_commit=False)


def get_db() -> Iterator[Session]:
    """FastAPI dependency: open a database session for one request, and always close it."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def database_reachable(db: Session) -> bool:
    """Check the database without exposing connection details to a caller."""
    try:
        db.execute(text("SELECT 1"))
        return True
    except Exception:
        return False
