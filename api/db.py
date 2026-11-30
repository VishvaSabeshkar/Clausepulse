import os
import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

DEFAULT_DATABASE_PATH = "data/clausepulse.db"


def database_path() -> Path:
    """DATABASE_PATH is config, not a secret, so it is read here."""
    return Path(os.environ.get("DATABASE_PATH", DEFAULT_DATABASE_PATH))


def open_connection(path: Path) -> sqlite3.Connection:
    """Open a connection with the PRAGMAs every connection must run."""
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    conn.execute("PRAGMA journal_mode = WAL")
    conn.execute("PRAGMA busy_timeout = 5000")
    return conn


@contextmanager
def connect(path: Path | None = None) -> Iterator[sqlite3.Connection]:
    """Commit on success, roll back on error, always close."""
    conn = open_connection(path or database_path())
    try:
        with conn:
            yield conn
    finally:
        conn.close()
