"""Store the original plan once, in the same transaction as the first story."""
from pathlib import Path
from psycopg2.extras import Json
from .database_connection import get_connection
from ..domain.story_origin import StoryOrigin


# ============================================================
# ORIGINAL PLAN
# ============================================================

class StoryOriginRepository:

    def prepare(self, project_id, user_id):
        # Check storage before starting a potentially expensive AI request.
        connection = get_connection()
        try:
            with connection, connection.cursor() as cursor:
                cursor.execute("SELECT to_regclass('story_origins')")
                if cursor.fetchone()[0] is None:
                    migration = Path(__file__).with_name("story_origins.sql")
                    cursor.execute(migration.read_text(encoding="utf-8"))
                return self._plan_revision(cursor, project_id, user_id)
        finally:
            connection.close()

    def _plan_revision(self, cursor, project_id, user_id):
        cursor.execute("""
            SELECT b.xmin::text, c.xmin::text
            FROM story_projects p
            JOIN story_blueprints b ON b.project_id = p.id
            LEFT JOIN concepts c ON c.project_id = p.id
            WHERE p.id = %s AND p.user_id = %s AND p.story_id IS NULL
              AND COALESCE(to_jsonb(c)->'pending_changes', '{}'::jsonb) = '{}'::jsonb
        """, (str(project_id), user_id))
        revision = cursor.fetchone()
        if revision is None:
            raise ValueError("This project is unavailable for initialization. Review your Concept and Blueprint.")
        return revision

    def save(self, connection, project_id, user_id, revision, origin):
        # All planning writes lock the project first. Recheck after generation.
        with connection.cursor() as cursor:
            cursor.execute("""
                SELECT id FROM story_projects
                WHERE id = %s AND user_id = %s AND story_id IS NULL FOR UPDATE
            """, (str(project_id), user_id))
            if cursor.fetchone() is None:
                raise ValueError("The project changed. Reopen Studio.")
            if self._plan_revision(cursor, project_id, user_id) != revision:
                raise ValueError("The plan changed. Review it before entering Studio.")
            cursor.execute("""
                INSERT INTO story_origins (project_id, concept, blueprint, created_at)
                VALUES (%s, %s, %s, %s)
            """, (str(project_id), Json(origin.concept), Json(origin.blueprint), origin.created_at))

    def load(self, project_id, user_id):
        connection = get_connection()
        try:
            with connection, connection.cursor() as cursor:
                cursor.execute("SELECT to_regclass('story_origins')")
                if cursor.fetchone()[0] is None:
                    return None
                cursor.execute("""
                    SELECT o.concept, o.blueprint, o.created_at
                    FROM story_origins o JOIN story_projects p ON p.id = o.project_id
                    WHERE p.id = %s AND p.user_id = %s AND p.story_id IS NOT NULL
                """, (str(project_id), user_id))
                row = cursor.fetchone()
                if row:
                    return StoryOrigin(*row)
                return None
        finally:
            connection.close()


# ============================================================
# MANUAL TESTS
# ============================================================

if __name__ == "__main__":
    from unittest.mock import MagicMock
    cursor = MagicMock()
    cursor.fetchone.return_value = ("12", "13")
    revision = StoryOriginRepository()._plan_revision(cursor, "project", "author")
    print("Blueprint and Concept revisions:", revision)
    assert revision == ("12", "13")
