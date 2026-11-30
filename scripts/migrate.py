import re
import sqlite3
from pathlib import Path

from api.db import database_path, open_connection

MIGRATIONS_DIR = Path(__file__).resolve().parent.parent / "migrations"
FILE_NAME = re.compile(r"^(\d{3})_[a-z0-9_]+\.sql$")


def discover(directory: Path = MIGRATIONS_DIR) -> list[tuple[int, Path]]:
    """Return (version, path) pairs, requiring versions 1..N with no gaps."""
    found = []
    for path in directory.glob("*.sql"):
        match = FILE_NAME.match(path.name)
        if match is None:
            raise ValueError(f"Bad migration file name: {path.name}")
        found.append((int(match.group(1)), path))
    found.sort()
    if [version for version, _ in found] != list(range(1, len(found) + 1)):
        raise ValueError("Migration numbers must run 1..N with no gaps")
    return found


def apply(conn: sqlite3.Connection, version: int, sql: str) -> None:
    """Run one migration and bump user_version in a single transaction."""
    try:
        conn.executescript(f"BEGIN;\n{sql}\nPRAGMA user_version = {version};\nCOMMIT;")
    except sqlite3.Error:
        conn.rollback()
        raise


def migrate(db_path: Path, directory: Path = MIGRATIONS_DIR) -> int:
    """Apply pending migrations and return the resulting schema version."""
    migrations = discover(directory)
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = open_connection(db_path)
    try:
        current = conn.execute("PRAGMA user_version").fetchone()[0]
        if current > len(migrations):
            raise RuntimeError(f"Database version {current} is newer than the code")
        for version, path in migrations[current:]:
            apply(conn, version, path.read_text(encoding="utf-8"))
            current = version
        return current
    finally:
        conn.close()


def main() -> None:
    version = migrate(database_path())
    print(f"Database at schema version {version}")


if __name__ == "__main__":
    main()
