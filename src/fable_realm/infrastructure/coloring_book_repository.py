"""Persist coloring book drafts under the owning story project."""
from pathlib import Path

from psycopg2.extras import Json

from ..application.coloring_book_state import apply_coloring_action, new_coloring_state
from .database_connection import get_connection


def coloring_book_drafts(project_id, user_id, action=None, scene_titles=None):
    connection = get_connection()
    try:
        with connection, connection.cursor() as cursor:
            cursor.execute(
                "SELECT id FROM story_projects WHERE id = %s AND user_id = %s FOR UPDATE",
                (str(project_id), user_id),
            )
            if cursor.fetchone() is None:
                raise ValueError("This story project is unavailable.")

            cursor.execute("SELECT to_regclass('coloring_book_drafts')")
            if cursor.fetchone()[0] is None:
                if action is None:
                    return 0, new_coloring_state()
                cursor.execute("SELECT pg_advisory_xact_lock(615283930)")
                schema = Path(__file__).with_name("coloring_book_drafts.sql")
                cursor.execute(schema.read_text(encoding="utf-8"))

            cursor.execute("SELECT revision, state FROM coloring_book_drafts WHERE project_id = %s", (str(project_id),))
            record = cursor.fetchone()
            revision, state = record if record else (0, new_coloring_state())
            if action is None:
                return revision, state
            if action.get("revision") != revision:
                raise ValueError("This draft changed in another tab. The latest version has been opened.")
            state = apply_coloring_action(state, action, scene_titles)
            next_revision = revision + 1
            cursor.execute("""
                INSERT INTO coloring_book_drafts (project_id, revision, state)
                VALUES (%s, %s, %s)
                ON CONFLICT (project_id) DO UPDATE SET revision = EXCLUDED.revision, state = EXCLUDED.state
            """, (str(project_id), next_revision, Json(state)))
            return next_revision, state
    finally:
        connection.close()


# MANUAL TESTS
# Create a draft, restart Streamlit, and reopen the same project and page.
# Open two sessions, edit the draft in the first, then verify the stale edit is rejected in the second.
