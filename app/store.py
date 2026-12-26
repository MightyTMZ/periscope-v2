"""SQLite persistence. Each investigation is one JSON document.

Loaded investigations are cached so that everything in the process (the running
pipeline, follow-up questions) mutates the same object rather than competing copies.
"""
import json
import os
import sqlite3
import time
from pathlib import Path

DB_PATH = Path(os.environ.get("PERISCOPE_DB", Path(__file__).parent.parent / "periscope.db"))
_live: dict[str, dict] = {}


def _connect() -> sqlite3.Connection:
    db = sqlite3.connect(DB_PATH)
    db.execute("CREATE TABLE IF NOT EXISTS investigations (id TEXT PRIMARY KEY, created REAL, doc TEXT)")
    return db


def save(inv: dict) -> None:
    inv["updated"] = time.time()
    _live[inv["id"]] = inv
    db = _connect()
    with db:
        db.execute(
            "INSERT INTO investigations VALUES (?, ?, ?) ON CONFLICT(id) DO UPDATE SET doc = excluded.doc",
            (inv["id"], inv["created"], json.dumps(inv)),
        )
    db.close()


def get(inv_id: str) -> dict | None:
    if inv_id in _live:
        return _live[inv_id]
    db = _connect()
    row = db.execute("SELECT doc FROM investigations WHERE id = ?", (inv_id,)).fetchone()
    db.close()
    if row is None:
        return None
    _live[inv_id] = json.loads(row[0])
    return _live[inv_id]


def all_investigations() -> list[dict]:
    db = _connect()
    rows = db.execute("SELECT doc FROM investigations ORDER BY created DESC").fetchall()
    db.close()
    return [json.loads(r[0]) for r in rows]


def mark_interrupted() -> None:
    """Runs don't survive a restart, so don't leave them claiming to be in progress."""
    for inv in all_investigations():
        if inv["status"] == "running":
            inv["status"] = "failed"
            inv["error"] = "The server stopped while this investigation was running."
            save(inv)
