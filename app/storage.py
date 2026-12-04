import hashlib
import json
import sqlite3
from contextlib import contextmanager
from pathlib import Path
from datetime import datetime, timezone
from .config import settings
from .news_intelligence import score_news_item

def connect():
    path = Path(settings.database_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(path, timeout=20)
    db.row_factory = sqlite3.Row
    return db

@contextmanager
def db_session():
    db = connect()
    try:
        yield db
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()

def init_db():
    with db_session() as db:
        db.execute("""CREATE TABLE IF NOT EXISTS drafts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            platform TEXT NOT NULL DEFAULT 'all',
            kind TEXT NOT NULL,
            caption TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'pending_review',
            created_at TEXT NOT NULL,
            reviewed_at TEXT
        )""")
        db.execute("""CREATE TABLE IF NOT EXISTS news_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            fingerprint TEXT NOT NULL UNIQUE,
            title TEXT NOT NULL,
            source TEXT NOT NULL,
            url TEXT NOT NULL DEFAULT '',
            published TEXT NOT NULL DEFAULT '',
            summary TEXT NOT NULL DEFAULT '',
            importance_score INTEGER NOT NULL DEFAULT 0,
            topics TEXT NOT NULL DEFAULT '[]',
            is_major INTEGER NOT NULL DEFAULT 0,
            draft_created INTEGER NOT NULL DEFAULT 0,
            first_seen_at TEXT NOT NULL
        )""")
        db.execute("CREATE INDEX IF NOT EXISTS idx_news_major_published ON news_items(is_major, published DESC)")

def create_draft(caption, kind='market', platform='all'):
    init_db()
    with db_session() as db:
        cur = db.execute("INSERT INTO drafts(platform,kind,caption,status,created_at) VALUES(?,?,?,'pending_review',?)",
                         (platform, kind, caption, datetime.now(timezone.utc).isoformat()))
        return cur.lastrowid

def list_drafts():
    init_db()
    with db_session() as db:
        rows = db.execute("SELECT * FROM drafts ORDER BY id DESC LIMIT 100").fetchall()
        return [dict(row) for row in rows]

def review_draft(draft_id, approve):
    init_db()
    status = 'approved' if approve else 'rejected'
    with db_session() as db:
        cur = db.execute("UPDATE drafts SET status=?, reviewed_at=? WHERE id=? AND status='pending_review'",
                         (status, datetime.now(timezone.utc).isoformat(), draft_id))
        return cur.rowcount == 1

def _fingerprint(item):
    url = (item.get("url") or "").strip().lower()
    title = " ".join((item.get("title") or "").strip().lower().split())
    basis = url if url else title
    return hashlib.sha256(basis.encode("utf-8")).hexdigest()

def ingest_news_items(items):
    init_db()
    inserted = []
    now = datetime.now(timezone.utc).isoformat()
    with db_session() as db:
        for raw in items:
            if raw.get("error") or not (raw.get("title") or "").strip():
                continue
            item = score_news_item(raw)
            cur = db.execute("""INSERT OR IGNORE INTO news_items
                (fingerprint,title,source,url,published,summary,importance_score,topics,is_major,first_seen_at)
                VALUES(?,?,?,?,?,?,?,?,?,?)""",
                (_fingerprint(item), item["title"], item.get("source", "Unknown"),
                 item.get("url", ""), item.get("published", ""), item.get("summary", ""),
                 item["importance_score"], json.dumps(item["topics"]), int(item["is_major"]), now))
            if cur.rowcount == 1:
                inserted.append(cur.lastrowid)
    return inserted

def _news_row(row):
    item = dict(row)
    item["topics"] = json.loads(item.pop("topics", "[]"))
    item["is_major"] = bool(item.get("is_major"))
    item["draft_created"] = bool(item.get("draft_created"))
    item["importance_label"] = "Major" if item.get("is_major") else "Routine"
    return item

def list_major_news(limit=None):
    init_db()
    with db_session() as db:
        rows = db.execute("SELECT * FROM news_items WHERE is_major=1 ORDER BY published DESC, id DESC LIMIT ?",
                          (limit or settings.news_max_items,)).fetchall()
        return [_news_row(row) for row in rows]

def get_news_item(news_id):
    init_db()
    with db_session() as db:
        row = db.execute("SELECT * FROM news_items WHERE id=?", (news_id,)).fetchone()
        return _news_row(row) if row else None

def create_news_draft_once(news_id, caption):
    init_db()
    with db_session() as db:
        cur = db.execute("UPDATE news_items SET draft_created=1 WHERE id=? AND draft_created=0", (news_id,))
        if cur.rowcount != 1:
            return None
        draft = db.execute("INSERT INTO drafts(platform,kind,caption,status,created_at) VALUES('all','news',?,'pending_review',?)",
                           (caption, datetime.now(timezone.utc).isoformat()))
        return draft.lastrowid
