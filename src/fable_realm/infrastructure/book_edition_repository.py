"""Store immutable book design revisions under their owning project."""
from uuid import UUID

from psycopg2.extras import Json

from .database_connection import get_connection


def book_editions(project_id, user_id, action=None):
    """List revisions and optionally save or read one in the same transaction."""
    connection = get_connection()
    try:
        with connection, connection.cursor() as cursor:
            cursor.execute(
                "SELECT id FROM story_projects WHERE id = %s AND user_id = %s FOR UPDATE",
                (str(project_id), user_id),
            )
            if cursor.fetchone() is None:
                raise ValueError("This project is unavailable.")

            cursor.execute("SELECT to_regclass('book_edition_revisions')")
            if cursor.fetchone()[0] is None:
                if not action or action["op"] != "save":
                    return [], None
                # Serialize the first migration across projects.
                cursor.execute("SELECT pg_advisory_xact_lock(615283929)")
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS book_edition_revisions (
                        project_id TEXT NOT NULL REFERENCES story_projects(id) ON DELETE CASCADE,
                        event_id UUID NOT NULL,
                        edition TEXT NOT NULL,
                        note TEXT NOT NULL,
                        snapshot JSONB NOT NULL,
                        created_at TIMESTAMPTZ NOT NULL DEFAULT clock_timestamp(),
                        PRIMARY KEY (project_id, event_id)
                    )
                """)
                cursor.execute("""
                    CREATE INDEX IF NOT EXISTS book_edition_revisions_recent
                    ON book_edition_revisions (project_id, created_at DESC)
                """)

            result = None
            if action and action["op"] == "save":
                cursor.execute("""
                    INSERT INTO book_edition_revisions (project_id,event_id,edition,note,snapshot)
                    VALUES (%s,%s,%s,%s,%s) ON CONFLICT (project_id,event_id) DO NOTHING
                """, (str(project_id), str(UUID(action["id"])), action["name"],
                      action["note"], Json(action["snapshot"])))
            elif action and action["op"] == "load":
                cursor.execute("""
                    SELECT edition,snapshot FROM book_edition_revisions
                    WHERE project_id = %s AND event_id = %s
                """, (str(project_id), str(UUID(action["revision"]))))
                row = cursor.fetchone()
                if row is None:
                    raise ValueError("This revision is unavailable.")
                result = {"name": row[0], "snapshot": row[1]}

            cursor.execute("""
                SELECT event_id::text, edition, note, created_at,
                       snapshot ? 'frozenBook' AS frozen
                FROM book_edition_revisions WHERE project_id = %s
                ORDER BY created_at DESC, event_id DESC
            """, (str(project_id),))
            revisions = []
            for identifier, name, note, timestamp, frozen in cursor.fetchall():
                revisions.append({
                    "id": identifier, "name": name, "note": note, "at": timestamp.isoformat(), "frozen": frozen,
                })
            return revisions, result
    finally:
        connection.close()


# MANUAL TESTS
# Save two revisions and load the first one. Open the project in another browser.
# Confirm the same project ID with a different user cannot list, save or load editions.
