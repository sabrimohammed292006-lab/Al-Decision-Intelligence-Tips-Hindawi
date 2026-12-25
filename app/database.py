import json
import sqlite3
from datetime import datetime, timezone
from uuid import uuid4
from .config import DATABASE_PATH

def connect():
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with connect() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS decisions (
                id TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                question TEXT NOT NULL,
                goals TEXT NOT NULL,
                constraints TEXT NOT NULL,
                alternatives_json TEXT NOT NULL,
                criteria_json TEXT NOT NULL,
                analysis_json TEXT,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
        """)
        conn.commit()

def create_decision(payload: dict) -> dict:
    decision_id = str(uuid4())
    now = datetime.now(timezone.utc).isoformat()
    with connect() as conn:
        conn.execute("""
            INSERT INTO decisions
            (id, title, question, goals, constraints, alternatives_json,
             criteria_json, analysis_json, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, NULL, ?, ?)
        """, (
            decision_id, payload["title"], payload["question"],
            payload.get("goals", ""), payload.get("constraints", ""),
            json.dumps(payload["alternatives"], ensure_ascii=False),
            json.dumps(payload.get("criteria", []), ensure_ascii=False),
            now, now
        ))
        conn.commit()
    return get_decision(decision_id)

def save_analysis(decision_id: str, analysis: dict):
    now = datetime.now(timezone.utc).isoformat()
    with connect() as conn:
        conn.execute(
            "UPDATE decisions SET analysis_json=?, updated_at=? WHERE id=?",
            (json.dumps(analysis, ensure_ascii=False), now, decision_id)
        )
        conn.commit()

def row_to_dict(row):
    if row is None:
        return None
    item = dict(row)
    item["alternatives"] = json.loads(item.pop("alternatives_json"))
    item["criteria"] = json.loads(item.pop("criteria_json"))
    raw = item.pop("analysis_json")
    item["analysis"] = json.loads(raw) if raw else None
    return item

def get_decision(decision_id: str):
    with connect() as conn:
        row = conn.execute("SELECT * FROM decisions WHERE id=?", (decision_id,)).fetchone()
    return row_to_dict(row)

def list_decisions():
    with connect() as conn:
        rows = conn.execute(
            "SELECT * FROM decisions ORDER BY created_at DESC"
        ).fetchall()
    return [row_to_dict(row) for row in rows]

def delete_decision(decision_id: str) -> bool:
    with connect() as conn:
        cur = conn.execute("DELETE FROM decisions WHERE id=?", (decision_id,))
        conn.commit()
        return cur.rowcount > 0
