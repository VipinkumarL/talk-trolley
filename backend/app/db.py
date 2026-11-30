"""Small SQLite store for catalogue and conversation sessions."""
import json
import os
import sqlite3
from pathlib import Path
from typing import Any

APP_DIR = Path(__file__).resolve().parent
DB_PATH = Path(os.getenv("TALKTROLLEY_DB_PATH", str(APP_DIR.parent / "data" / "talktrolley.db")))
CATALOGUE_PATH = APP_DIR / "data" / "catalogue.json"


def connect() -> sqlite3.Connection:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    with connect() as conn:
        conn.execute("CREATE TABLE IF NOT EXISTS sessions (session_id TEXT PRIMARY KEY, data TEXT NOT NULL, updated_at TEXT DEFAULT CURRENT_TIMESTAMP)")
        conn.execute("CREATE TABLE IF NOT EXISTS catalogue (sku TEXT PRIMARY KEY, data TEXT NOT NULL)")
        count = conn.execute("SELECT COUNT(*) AS n FROM catalogue").fetchone()["n"]
        if count == 0 and CATALOGUE_PATH.exists():
            records = json.loads(CATALOGUE_PATH.read_text(encoding="utf-8"))
            conn.executemany("INSERT OR REPLACE INTO catalogue(sku, data) VALUES (?, ?)", [(p["id"], json.dumps(p, ensure_ascii=False)) for p in records])


def load_session(session_id: str) -> dict[str, Any]:
    with connect() as conn:
        row = conn.execute("SELECT data FROM sessions WHERE session_id=?", (session_id,)).fetchone()
    if not row:
        return {"session_id": session_id, "items": [], "state": "collecting", "last_comparison": None, "selected_retailer": None}
    return json.loads(row["data"])


def save_session(session: dict[str, Any]) -> None:
    with connect() as conn:
        conn.execute(
            "INSERT INTO sessions(session_id, data, updated_at) VALUES (?, ?, CURRENT_TIMESTAMP) "
            "ON CONFLICT(session_id) DO UPDATE SET data=excluded.data, updated_at=CURRENT_TIMESTAMP",
            (session["session_id"], json.dumps(session, ensure_ascii=False)),
        )


def load_catalogue() -> list[dict[str, Any]]:
    with connect() as conn:
        rows = conn.execute("SELECT data FROM catalogue ORDER BY sku").fetchall()
    return [json.loads(row["data"]) for row in rows]
