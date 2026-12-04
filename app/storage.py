import hashlib
import json
import sqlite3
from contextlib import contextmanager
from pathlib import Path
from datetime import datetime, timezone, timedelta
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
        draft_columns = {row['name'] for row in db.execute("PRAGMA table_info(drafts)").fetchall()}
        if 'news_id' not in draft_columns:
            db.execute("ALTER TABLE drafts ADD COLUMN news_id INTEGER")
        if 'payload_json' not in draft_columns:
            db.execute("ALTER TABLE drafts ADD COLUMN payload_json TEXT NOT NULL DEFAULT '{}'")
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
        db.execute("""CREATE TABLE IF NOT EXISTS publications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            draft_id INTEGER NOT NULL,
            platform TEXT NOT NULL,
            status TEXT NOT NULL,
            remote_id TEXT,
            error TEXT,
            created_at TEXT NOT NULL,
            completed_at TEXT,
            UNIQUE(draft_id, platform)
        )""")
        db.execute("CREATE INDEX IF NOT EXISTS idx_news_major_published ON news_items(is_major, published DESC)")
        db.execute("CREATE INDEX IF NOT EXISTS idx_drafts_status_created ON drafts(status, created_at)")

def create_draft(caption, kind='market', platform='all', payload=None):
    init_db()
    with db_session() as db:
        cur = db.execute("INSERT INTO drafts(platform,kind,caption,status,created_at,payload_json) VALUES(?,?,?,'pending_review',?,?)",
                         (platform, kind, caption, datetime.now(timezone.utc).isoformat(), json.dumps(payload or {})))
        return cur.lastrowid

def list_drafts():
    init_db()
    with db_session() as db:
        rows = db.execute("""SELECT d.*,
            pi.status AS instagram_status, pi.remote_id AS instagram_remote_id,
            py.status AS youtube_status, py.remote_id AS youtube_remote_id
            FROM drafts d
            LEFT JOIN publications pi ON pi.draft_id=d.id AND pi.platform='instagram'
            LEFT JOIN publications py ON py.draft_id=d.id AND py.platform='youtube'
            ORDER BY d.id DESC LIMIT 100""").fetchall()
        return [_draft_record(row, include_payload=False) for row in rows]

def _draft_record(row, include_payload=True):
    item = dict(row)
    raw = item.pop('payload_json', '{}')
    if include_payload:
        try:
            item['payload'] = json.loads(raw or '{}')
        except (ValueError, TypeError):
            item['payload'] = {}
    return item

def get_draft(draft_id):
    init_db()
    with db_session() as db:
        row = db.execute("SELECT * FROM drafts WHERE id=?", (draft_id,)).fetchone()
        return _draft_record(row) if row else None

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
        draft = db.execute("INSERT INTO drafts(platform,kind,caption,status,created_at,news_id) VALUES('all','news',?,'pending_review',?,?)",
                           (caption, datetime.now(timezone.utc).isoformat(), news_id))
        return draft.lastrowid

def begin_publication(draft_id, platform):
    init_db()
    with db_session() as db:
        draft = db.execute("SELECT status FROM drafts WHERE id=?", (draft_id,)).fetchone()
        if not draft or draft['status'] != 'approved':
            return None
        cur = db.execute("""INSERT OR IGNORE INTO publications
            (draft_id,platform,status,created_at) VALUES(?,?,'publishing',?)""",
            (draft_id, platform, datetime.now(timezone.utc).isoformat()))
        return cur.lastrowid if cur.rowcount == 1 else None

def finish_publication(publication_id, status, remote_id=None, error=None):
    with db_session() as db:
        db.execute("""UPDATE publications SET status=?,remote_id=?,error=?,completed_at=?
            WHERE id=? AND status='publishing'""",
            (status, remote_id, error, datetime.now(timezone.utc).isoformat(), publication_id))

def list_approved_unpublished_drafts(platform='instagram', limit=10):
    init_db()
    with db_session() as db:
        rows = db.execute("""SELECT d.* FROM drafts d
            LEFT JOIN publications p ON p.draft_id=d.id AND p.platform=?
            WHERE d.status='approved' AND p.id IS NULL
            ORDER BY d.id ASC LIMIT ?""", (platform, limit)).fetchall()
        return [_draft_record(row) for row in rows]

def count_recent_publications(platform='instagram'):
    init_db()
    since = (datetime.now(timezone.utc) - timedelta(days=1)).isoformat()
    with db_session() as db:
        row = db.execute("SELECT COUNT(*) AS total FROM publications WHERE platform=? AND status='published' AND completed_at>=?",
                         (platform, since)).fetchone()
        return int(row['total'])

def list_publications(limit=50):
    init_db()
    safe_limit = max(1, min(int(limit), 100))
    with db_session() as db:
        rows = db.execute("""SELECT p.id, p.draft_id, p.platform, p.status,
            p.remote_id, p.error, p.created_at, p.completed_at,
            d.kind AS draft_kind, d.caption AS draft_caption
            FROM publications p
            LEFT JOIN drafts d ON d.id=p.draft_id
            ORDER BY p.id DESC LIMIT ?""", (safe_limit,)).fetchall()
        return [dict(row) for row in rows]
