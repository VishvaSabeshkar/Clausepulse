import sqlite3
from pathlib import Path

import pytest

from api.db import connect
from scripts.migrate import migrate

TABLES = {"users", "sessions", "audit_log", "rate_limits"}
NOW = "2026-11-28T00:00:00Z"
UPSERT = """
INSERT INTO rate_limits (key, window_start, count) VALUES (?, ?, 1)
ON CONFLICT (key, window_start) DO UPDATE SET count = count + 1
RETURNING count
"""


@pytest.fixture
def db_path(tmp_path: Path) -> Path:
    path = tmp_path / "test.db"
    migrate(path)
    return path


def test_migrate_creates_all_tables(db_path: Path) -> None:
    with connect(db_path) as conn:
        rows = conn.execute("SELECT name FROM sqlite_schema WHERE type = 'table'")
        assert {row["name"] for row in rows} == TABLES


def test_migrate_is_idempotent(db_path: Path) -> None:
    assert migrate(db_path) == 1


def test_connection_pragmas(db_path: Path) -> None:
    with connect(db_path) as conn:
        assert conn.execute("PRAGMA foreign_keys").fetchone()[0] == 1
        assert conn.execute("PRAGMA journal_mode").fetchone()[0] == "wal"
        assert conn.execute("PRAGMA busy_timeout").fetchone()[0] == 5000


def test_foreign_keys_enforced(db_path: Path) -> None:
    with pytest.raises(sqlite3.IntegrityError), connect(db_path) as conn:
        conn.execute(
            "INSERT INTO sessions (id, user_id, family_id, token_hash, expires_at,"
            " created_at) VALUES ('s1', 'no-such-user', 'f1', 'h1', ?, ?)",
            (NOW, NOW),
        )


def test_strict_rejects_wrong_type(db_path: Path) -> None:
    with pytest.raises(sqlite3.IntegrityError), connect(db_path) as conn:
        conn.execute(UPSERT, ("login:ip:x", "not-a-number"))


def test_role_check_rejects_unknown_role(db_path: Path) -> None:
    with pytest.raises(sqlite3.IntegrityError), connect(db_path) as conn:
        conn.execute(
            "INSERT INTO users (id, email_lookup, email_enc, password_hash, role,"
            " created_at) VALUES ('u1', 'l1', 'e1', 'p1', 'superuser', ?)",
            (NOW,),
        )


def test_rate_limit_upsert_counts(db_path: Path) -> None:
    with connect(db_path) as conn:
        assert conn.execute(UPSERT, ("ask:user:u1", 100)).fetchone()[0] == 1
        assert conn.execute(UPSERT, ("ask:user:u1", 100)).fetchone()[0] == 2
