import sqlite3
from pathlib import Path
from datetime import datetime, timezone
from .config import settings

def connect():
    path = Path(settings.database_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    return db

def init_db():
    with connect() as db:
        db.execute("""CREATE TABLE IF NOT EXISTS drafts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            platform TEXT NOT NULL DEFAULT 'all',
            kind TEXT NOT NULL,
            caption TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'pending_review',
            created_at TEXT NOT NULL,
            reviewed_at TEXT
        )""")

def create_draft(caption, kind='market', platform='all'):
    init_db()
    with connect() as db:
        cur = db.execute("INSERT INTO drafts(platform,kind,caption,status,created_at) VALUES(?,?,?,'pending_review',?)",
                         (platform, kind, caption, datetime.now(timezone.utc).isoformat()))
        return cur.lastrowid

def list_drafts():
    init_db()
    with connect() as db:
        rows = db.execute("SELECT * FROM drafts ORDER BY id DESC LIMIT 100").fetchall()
        return [dict(row) for row in rows]

def review_draft(draft_id, approve):
    init_db()
    status = 'approved' if approve else 'rejected'
    with connect() as db:
        cur = db.execute("UPDATE drafts SET status=?, reviewed_at=? WHERE id=? AND status='pending_review'",
                         (status, datetime.now(timezone.utc).isoformat(), draft_id))
        return cur.rowcount == 1
