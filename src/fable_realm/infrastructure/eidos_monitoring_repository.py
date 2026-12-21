"""Deduplicate notifications across tabs and app restarts in a local SQLite ledger."""

from contextlib import closing
from hashlib import sha256
import sqlite3

from ..application.coauthor_monitoring import LEVELS
from . import eidos_reader


SCHEMA = """
CREATE TABLE IF NOT EXISTS monitoring_notices (
    workspace_id TEXT NOT NULL,
    recipient TEXT NOT NULL,
    notice_key TEXT NOT NULL,
    observed_at TEXT NOT NULL,
    severity INTEGER NOT NULL,
    message TEXT NOT NULL,
    threshold INTEGER NOT NULL,
    period_end TEXT,
    PRIMARY KEY (workspace_id, recipient, notice_key)
)
"""


def ledger_path(root):
    storage = eidos_reader.local_storage(root) / "eidos"
    eidos_reader.inspect_directory(storage)
    path = storage / "monitoring.db"
    metadata = eidos_reader.inspect(path)
    if metadata is not None and (not path.is_file() or metadata.st_nlink != 1):
        raise ValueError("Invalid monitoring database.")
    return path


def recipient_scope(root, user_id):
    return eidos_reader.repository_key(root), sha256(user_id.encode("utf-8")).hexdigest()


def claim_notices(root, user_id, notices):
    if not notices:
        return []
    path = ledger_path(root)
    path.parent.mkdir(parents=True, exist_ok=True)
    workspace_id, recipient = recipient_scope(root, user_id)
    claimed = []
    with closing(sqlite3.connect(path, timeout=1)) as db, db:
        db.execute("BEGIN IMMEDIATE")
        db.execute(SCHEMA)
        for notice in notices:
            result = db.execute(
                """INSERT INTO monitoring_notices VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                   ON CONFLICT(workspace_id, recipient, notice_key) DO UPDATE SET
                       observed_at=excluded.observed_at, severity=excluded.severity,
                       message=excluded.message, threshold=excluded.threshold, period_end=excluded.period_end
                   WHERE (
                       excluded.period_end = monitoring_notices.period_end
                       AND excluded.threshold > monitoring_notices.threshold
                       AND excluded.observed_at >= monitoring_notices.observed_at
                   ) OR (
                       excluded.period_end > monitoring_notices.period_end
                       AND excluded.observed_at >= monitoring_notices.period_end
                   )""",
                (
                    workspace_id, recipient, notice.key, notice.observed_at, LEVELS[notice.severity],
                    notice.message, notice.threshold, notice.period_end,
                ),
            )
            if result.rowcount:
                claimed.append(notice)
    return claimed


def recent_notices(root, user_id):
    path = ledger_path(root)
    if not path.exists():
        return []
    with closing(sqlite3.connect(path.as_uri() + "?mode=ro", uri=True, timeout=1)) as db:
        db.execute("PRAGMA query_only=ON")
        return db.execute(
            """SELECT severity, observed_at, message FROM monitoring_notices
               WHERE workspace_id=? AND recipient=?
               ORDER BY severity DESC, observed_at DESC, notice_key LIMIT 30""",
            recipient_scope(root, user_id),
        ).fetchall()
