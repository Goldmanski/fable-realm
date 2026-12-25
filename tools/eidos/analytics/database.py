"""Shared database lifecycle for the local EIDOS analytics store."""
from contextlib import closing, contextmanager
import os
from pathlib import Path
import sqlite3

from ..storage import storage_root

APPLICATION_ID = 1162437715
DELIVERY_SCHEMA_VERSION = 2
TASK_SCHEMA_VERSION = 3
HISTORY_SCHEMA_VERSION = 4
CODEX_WORKSPACE_SCHEMA_VERSION = 5
SCHEMA_VERSION = CODEX_WORKSPACE_SCHEMA_VERSION
READABLE_SCHEMA_VERSIONS = (1, DELIVERY_SCHEMA_VERSION, TASK_SCHEMA_VERSION, HISTORY_SCHEMA_VERSION, SCHEMA_VERSION)


def database_path(root):
    path = (storage_root() / "eidos/analytics.db").resolve()
    if path.is_relative_to(root):
        raise ValueError("The analytics database must be outside the repository.")
    return path


def execute_schema(connection, filename):
    schema = Path(__file__).with_name(filename).read_text(encoding="utf-8")
    # Keep DDL inside the caller's transaction instead of using executescript.
    for statement in schema.split(";"):
        if statement.strip():
            connection.execute(statement)


def initialize(connection):
    app_id = connection.execute("PRAGMA application_id").fetchone()[0]
    version = connection.execute("PRAGMA user_version").fetchone()[0]
    if (app_id, version) == (APPLICATION_ID, SCHEMA_VERSION):
        return
    if (app_id, version) == (0, 0):
        objects = connection.execute("SELECT COUNT(*) FROM sqlite_schema").fetchone()[0]
        if objects:
            raise ValueError("Unsupported analytics database or schema version.")
        execute_schema(connection, "schema.sql")
        version = 1
    elif app_id != APPLICATION_ID or version not in READABLE_SCHEMA_VERSIONS:
        raise ValueError("Unsupported analytics database or schema version.")
    if version == 1:
        execute_schema(connection, "delivery_schema.sql")
    if version < TASK_SCHEMA_VERSION:
        execute_schema(connection, "task_schema.sql")
    if version < HISTORY_SCHEMA_VERSION:
        execute_schema(connection, "history_schema.sql")
    if version < CODEX_WORKSPACE_SCHEMA_VERSION:
        execute_schema(connection, "codex_workspace_schema.sql")
    connection.execute(f"PRAGMA user_version = {SCHEMA_VERSION}")


def codex_scope(connection, alias="s"):
    """SQL expression for a verified workspace ID; older schemas have no attribution."""
    if connection.execute("PRAGMA user_version").fetchone()[0] < CODEX_WORKSPACE_SCHEMA_VERSION:
        return "NULL"
    if alias not in ("s", "t"):
        raise ValueError("Invalid session alias.")
    return ("(SELECT workspace_id FROM analytics_codex_workspaces "
            f"WHERE session_id={alias}.session_id)")


def unverified_codex_sessions(connection, project):
    """Same-name legacy candidates, deliberately excluded from project totals."""
    return connection.execute(
        f"SELECT COUNT(*) FROM ai_sessions s WHERE s.project=? AND {codex_scope(connection)} IS NULL",
        (project,),
    ).fetchone()[0]


@contextmanager
def analytics_reader(path):
    """Open one read-only SQLite snapshot without initializing the store."""
    with closing(sqlite3.connect(path.as_uri() + "?mode=ro", uri=True, timeout=5)) as connection:
        connection.execute("PRAGMA query_only=ON")
        connection.execute("BEGIN")
        app_id = connection.execute("PRAGMA application_id").fetchone()[0]
        version = connection.execute("PRAGMA user_version").fetchone()[0]
        if app_id != APPLICATION_ID or version not in READABLE_SCHEMA_VERSIONS:
            raise ValueError("Unsupported analytics database or schema version.")
        yield connection, version


@contextmanager
def analytics_connection(root):
    path = database_path(root)
    path.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(path, timeout=5)) as connection, connection:
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys=ON")
        connection.execute("BEGIN IMMEDIATE")
        initialize(connection)
        yield path, connection



if __name__ == "__main__":
    from ..repository import workspace_root

    with analytics_connection(workspace_root()) as (path, connection):
        version = connection.execute("PRAGMA user_version").fetchone()[0]
    print(f"EIDOS Analytics schema {version} · {path}")
