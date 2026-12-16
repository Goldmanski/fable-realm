"""Persist the last opened page and scene for an owned project."""

from contextlib import closing

from .database_connection import get_connection


class ProjectActivityRepository:
    def list_recent(self, user_id):
        with closing(get_connection()) as connection, connection:
            with connection.cursor() as cursor:
                cursor.execute(
                    """
                    SELECT activity.project_id, activity.last_page,
                           activity.chapter_id, activity.scene_id
                    FROM project_activity AS activity
                    JOIN story_projects AS project ON project.id = activity.project_id
                    WHERE activity.user_id = %s AND project.user_id = activity.user_id
                    ORDER BY activity.last_opened_at DESC, activity.project_id
                    """,
                    (user_id,),
                )
                return cursor.fetchall()

    def save(self, user_id, project_id, page, chapter_id=None, scene_id=None):
        with closing(get_connection()) as connection, connection:
            with connection.cursor() as cursor:
                cursor.execute(
                    """
                    INSERT INTO project_activity
                        (user_id, project_id, last_page, chapter_id, scene_id)
                    SELECT project.user_id, project.id, %s, %s, %s
                    FROM story_projects AS project
                    WHERE project.id = %s AND project.user_id = %s
                    ON CONFLICT (user_id, project_id) DO UPDATE SET
                        last_page = EXCLUDED.last_page,
                        chapter_id = EXCLUDED.chapter_id,
                        scene_id = EXCLUDED.scene_id,
                        last_opened_at = CURRENT_TIMESTAMP
                    """,
                    (page, chapter_id, scene_id, str(project_id), user_id),
                )


# ============================================================
# MANUAL TESTS
# ============================================================
# In a test database, save two visits for one owner. The newer visit appears
# first. Saving a visit for an account that lacks ownership creates no row.
