"""Store resumable tool sessions for the local operating system account."""
from contextlib import closing, contextmanager
import os
from pathlib import Path
import re
import secrets
import sqlite3

CONTEXT_ID = re.compile(r"[A-Za-z0-9_-]{32}")


def session_directory():
    local = os.environ.get("LOCALAPPDATA")
    return (Path(local) if local else Path.home() / ".local" / "state") / "FableRealm" / "eidos-tool-sessions"


class ToolSessionStore:
    def __init__(self, directory, root, limit):
        directory.mkdir(mode=0o700, parents=True, exist_ok=True)
        self.database = directory / "sessions.sqlite3"
        self.workspace = os.path.normcase(str(root.resolve(strict=True)))
        self.limit = limit
        fd = os.open(self.database, os.O_CREAT | os.O_RDWR, 0o600)
        os.close(fd)
        with self.connection() as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS pairing (
                    workspace TEXT PRIMARY KEY, token TEXT NOT NULL
                )
            """)
            conn.execute("""
                CREATE TABLE IF NOT EXISTS snapshots (
                    sequence INTEGER PRIMARY KEY,
                    workspace TEXT NOT NULL,
                    context_id TEXT NOT NULL,
                    snapshot BLOB NOT NULL,
                    UNIQUE (workspace, context_id)
                )
            """)

    @contextmanager
    def connection(self):
        try:
            with closing(sqlite3.connect(self.database)) as connection, connection:
                yield connection
        except sqlite3.Error as error:
            raise OSError("Nie udało się odczytać lub zapisać lokalnej sesji EIDOS.") from error

    def token(self):
        with self.connection() as conn:
            conn.execute("INSERT OR IGNORE INTO pairing VALUES (?, ?)", (self.workspace, secrets.token_urlsafe(32)))
            row = conn.execute("SELECT token FROM pairing WHERE workspace = ?", (self.workspace,)).fetchone()
        return row[0]

    def save_snapshot(self, context_id, snapshot):
        with self.connection() as conn:
            conn.execute(
                "INSERT INTO snapshots (workspace, context_id, snapshot) VALUES (?, ?, ?)",
                (self.workspace, context_id, snapshot),
            )
            conn.execute("""
                DELETE FROM snapshots WHERE sequence IN (
                    SELECT sequence FROM snapshots WHERE workspace = ?
                    ORDER BY sequence DESC LIMIT -1 OFFSET ?
                )
            """, (self.workspace, self.limit))

    def load_snapshot(self, context_id):
        if not CONTEXT_ID.fullmatch(context_id):
            return None
        with self.connection() as conn:
            row = conn.execute(
                "SELECT snapshot FROM snapshots WHERE workspace = ? AND context_id = ?",
                (self.workspace, context_id),
            ).fetchone()
        return row[0] if row is not None else None
