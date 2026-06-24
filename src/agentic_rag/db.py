"""SQLite helpers with read-only connection enforcement."""
from __future__ import annotations

import sqlite3
from pathlib import Path

from .config import DB_PATH


def connect_ro(db_path: Path = DB_PATH) -> sqlite3.Connection:
    """Open the demo DB strictly read-only (URI mode=ro)."""
    if not db_path.exists():
        raise FileNotFoundError(
            f"{db_path} not found. Run: python scripts/seed_db.py"
        )
    uri = f"file:{db_path}?mode=ro"
    conn = sqlite3.connect(uri, uri=True)
    conn.row_factory = sqlite3.Row
    return conn


def schema_text(db_path: Path = DB_PATH) -> str:
    """Return a compact text schema (tables + columns) for prompting."""
    conn = connect_ro(db_path)
    try:
        tables = [
            r[0]
            for r in conn.execute(
                "SELECT name FROM sqlite_master WHERE type='table' "
                "AND name NOT LIKE 'sqlite_%' ORDER BY name"
            )
        ]
        lines = []
        for t in tables:
            cols = conn.execute(f"PRAGMA table_info('{t}')").fetchall()
            col_desc = ", ".join(f"{c['name']} {c['type']}" for c in cols)
            lines.append(f"TABLE {t}({col_desc})")
        return "\n".join(lines)
    finally:
        conn.close()


def run_select(sql: str, params: dict | list | None = None,
               db_path: Path = DB_PATH) -> list[dict]:
    """Execute a validated SELECT and return rows as dicts."""
    conn = connect_ro(db_path)
    try:
        cur = conn.execute(sql, params or {})
        return [dict(r) for r in cur.fetchall()]
    finally:
        conn.close()
