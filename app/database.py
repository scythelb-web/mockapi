import sqlite3
import json
import threading
from datetime import datetime, timezone
from app.config import DATABASE_PATH

_local = threading.local()


def get_db() -> sqlite3.Connection:
    if not hasattr(_local, "conn") or _local.conn is None:
        _local.conn = sqlite3.connect(DATABASE_PATH)
        _local.conn.row_factory = sqlite3.Row
        _local.conn.execute("PRAGMA journal_mode=WAL")
    return _local.conn


def init_db():
    db = get_db()
    db.execute("""
        CREATE TABLE IF NOT EXISTS request_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            method TEXT NOT NULL,
            path TEXT NOT NULL,
            request_headers TEXT DEFAULT '{}',
            request_body TEXT DEFAULT '',
            response_status INTEGER DEFAULT 200,
            response_body TEXT DEFAULT '',
            created_at TEXT NOT NULL DEFAULT (datetime('now'))
        )
    """)
    db.execute("CREATE INDEX IF NOT EXISTS idx_log_created ON request_log(created_at DESC)")
    db.commit()


def log_request(method: str, path: str, headers: dict, body: str,
                status: int, response: str):
    db = get_db()
    db.execute(
        """INSERT INTO request_log (method, path, request_headers, request_body, response_status, response_body)
           VALUES (?, ?, ?, ?, ?, ?)""",
        (method, path, json.dumps(headers), body[:2000], status, response[:2000]),
    )
    db.commit()


def get_logs(limit: int = 50, offset: int = 0) -> list[dict]:
    db = get_db()
    rows = db.execute(
        "SELECT * FROM request_log ORDER BY created_at DESC LIMIT ? OFFSET ?",
        (limit, offset),
    ).fetchall()
    return [dict(r) for r in rows]


def clear_logs():
    db = get_db()
    db.execute("DELETE FROM request_log")
    db.commit()


def count_logs() -> int:
    db = get_db()
    row = db.execute("SELECT COUNT(*) as cnt FROM request_log").fetchone()
    return row["cnt"]
