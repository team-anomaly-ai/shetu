# FILE:        backend/tests/test_db_url.py
# PURPOSE:     Tests that a hosted Postgres address (Neon) is turned into the form SQLAlchemy needs, and that
#              SQLite addresses are left alone.
# OWNER:       Maruf (board row T1)
# DEPENDS ON:  app/db.py
# USED BY:     CI
# STATUS:      REAL. It does not connect to Postgres; the first real connection is the hosted demo.
# DATA:        Synthetic only. The addresses below are fake.

import pytest

from app.db import normalize_url


@pytest.mark.parametrize(
    ("given", "expected"),
    [
        ("postgresql://u:p@host/db?sslmode=require", "postgresql+psycopg://u:p@host/db?sslmode=require"),
        ("postgres://u:p@host/db", "postgresql+psycopg://u:p@host/db"),
        ("postgresql+psycopg://u:p@host/db", "postgresql+psycopg://u:p@host/db"),
        ("sqlite:///./shetu.db", "sqlite:///./shetu.db"),
    ],
)
def test_normalize_url(given, expected):
    assert normalize_url(given) == expected
