# ============================================================
# IMPORTS
# ============================================================

from .database_ids import restore_id, optional_id
from ..domain.story_project import StoryProject

from .database_connection import get_connection


# ============================================================
# STORY PROJECT REPOSITORY
# ============================================================

class StoryProjectRepository:

    # --------------------------------------------------------
    # SAVE
    # --------------------------------------------------------

    def insert(self, project, user_id, connection):
        # A duplicate project identifier must abort the creation transaction.
        with connection.cursor() as cursor:
            cursor.execute(
                """INSERT INTO story_projects (id, title, status, story_id, user_id)
                   VALUES (%s, %s, %s, NULL, %s)""",
                (str(project.id), project.title, project.status, user_id),
            )

    def save(self, project, user_id, connection=None):

        if connection is None:

            connection = get_connection()

            try:
                with connection:
                    self._save_project(project, user_id, connection)

            finally:
                connection.close()

        else:
            self._save_project(project, user_id, connection)

        return project

    def _save_project(self, project, user_id, connection):

        with connection.cursor() as cursor:

            cursor.execute(
                """
                INSERT INTO story_projects (
                    id,
                    title,
                    status,
                    story_id,
                    user_id
                )
                VALUES (%s, %s, %s, %s, %s)
                ON CONFLICT (id)
                DO UPDATE SET
                    title = EXCLUDED.title,
                    status = EXCLUDED.status,
                    story_id = EXCLUDED.story_id
                WHERE story_projects.user_id = EXCLUDED.user_id
                  AND (story_projects.story_id IS NULL OR story_projects.story_id = EXCLUDED.story_id)
                RETURNING id
                """,
                (
                    str(project.id),
                    project.title,
                    project.status,
                    (
                        optional_id(project.story_id)
                    ),
                    user_id,
                ),
            )

            if cursor.fetchone() is None:
                raise ValueError("Project does not belong to this user")

    # --------------------------------------------------------
    # UPDATE PROJECT METADATA
    # --------------------------------------------------------

    def delete_project(self, project_id, user_id):
        """Delete an owned project and its story in one transaction."""
        if user_id is None:
            raise ValueError("This project is unavailable.")

        connection = get_connection()
        try:
            with connection:
                with connection.cursor() as cursor:
                    cursor.execute(
                        """SELECT story_id FROM story_projects
                           WHERE id = %s AND user_id = %s FOR UPDATE""",
                        (str(project_id), user_id),
                    )
                    row = cursor.fetchone()
                    if row is None:
                        raise ValueError("This project is unavailable.")
                    story_id = row[0]

                    # The project owns its concept, blueprint and activity.
                    cursor.execute(
                        "DELETE FROM story_projects WHERE id = %s AND user_id = %s",
                        (str(project_id), user_id),
                    )
                    if cursor.rowcount != 1:
                        raise ValueError("This project is unavailable.")

                    if story_id is not None:
                        # Delete chapters first: scenes restrict illustration deletion.
                        cursor.execute(
                            "DELETE FROM chapters WHERE story_id = %s",
                            (story_id,),
                        )
                        cursor.execute(
                            "DELETE FROM stories WHERE id = %s",
                            (story_id,),
                        )
                        if cursor.rowcount != 1:
                            raise ValueError("The linked story is unavailable.")
        finally:
            connection.close()


    def rename(self, project_id, user_id, title):
        self._update_metadata(
            # CREATIVE DRAWER FIXED STATUS V1
            """
            UPDATE story_projects
            SET status = CASE
                WHEN status = 'Completed' AND title IS DISTINCT FROM %s
                THEN 'Draft' ELSE status END,
                title = %s
            WHERE id = %s AND user_id = %s
            """,
            (title, title, str(project_id), user_id),
        )

    def mark_completed(self, project_id, user_id):
        self._update_metadata(
            """
            UPDATE story_projects SET status = 'Completed'
            WHERE id = %s AND user_id = %s AND story_id IS NOT NULL
            """,
            (str(project_id), user_id),
        )

    def _update_metadata(self, statement, parameters):
        connection = get_connection()
        try:
            with connection:
                with connection.cursor() as cursor:
                    cursor.execute(statement, parameters)
                    if cursor.rowcount != 1:
                        raise ValueError("This project is unavailable.")
        finally:
            connection.close()

    # --------------------------------------------------------
    # GET BY ID
    # --------------------------------------------------------

    def get_by_id(self, project_id):

        connection = get_connection()

        try:
            with connection:
                with connection.cursor() as cursor:

                    cursor.execute(
                        """
                        SELECT id, title, status, story_id
                        FROM story_projects
                        WHERE id = %s
                        """,
                        (str(project_id),),
                    )

                    row = cursor.fetchone()

                    if row is None:
                        return None

                    project = StoryProject(
                        id=restore_id(row[0]),
                        title=row[1],
                        status=row[2],
                        story_id=restore_id(row[3]),
                    )

                    return project

        finally:
            connection.close()

    # --------------------------------------------------------
    # GET BY ID FOR USER
    # --------------------------------------------------------

    def get_by_id_for_user(self, project_id, user_id, *, connection=None):
        if connection is not None:
            return self._get_by_id_for_user(project_id, user_id, connection)

        connection = get_connection()
        try:
            with connection:
                return self._get_by_id_for_user(project_id, user_id, connection)
        finally:
            connection.close()

    def _get_by_id_for_user(self, project_id, user_id, connection):
        with connection.cursor() as cursor:

            cursor.execute(
                """
                SELECT id, title, status, story_id
                FROM story_projects
                WHERE id = %s AND user_id = %s
                """,
                (str(project_id), user_id),
            )

            row = cursor.fetchone()

            if row is None:
                return None

            project = StoryProject(
                id=restore_id(row[0]),
                title=row[1],
                status=row[2],
                story_id=restore_id(row[3]),
            )

            return project

    # --------------------------------------------------------
    # GET BY USER
    # --------------------------------------------------------

    def get_by_user(self, user_id):

        connection = get_connection()

        try:
            with connection:
                with connection.cursor() as cursor:

                    cursor.execute(
                        """
                        SELECT id, title, status, story_id
                        FROM story_projects
                        WHERE user_id = %s
                        ORDER BY id
                        """,
                        (user_id,),
                    )

                    rows = cursor.fetchall()

                    projects = []

                    for row in rows:

                        project = StoryProject(
                            id=restore_id(row[0]),
                            title=row[1],
                            status=row[2],
                            story_id=restore_id(row[3]),
                        )

                        projects.append(project)

                    return projects

        finally:
            connection.close()


    # --------------------------------------------------------
    # CREATIVE STUDIO PREVIEWS
    # --------------------------------------------------------

    def list_previews(self, user_id):
        """Read only the metadata needed for owned project cards."""
        connection = get_connection()
        try:
            with connection:
                with connection.cursor() as cursor:
                    cursor.execute(
                        """
                        SELECT p.id, s.title, b.title_value,
                               opening.storage_keys
                        FROM story_projects p
                        LEFT JOIN stories s ON s.id = p.story_id
                        LEFT JOIN story_blueprints b ON b.project_id = p.id
                        LEFT JOIN LATERAL (
                            SELECT array_agg(DISTINCT i.storage_key) AS storage_keys
                            FROM chapters c
                            JOIN scenes sc ON sc.chapter_id = c.id
                            LEFT JOIN illustrations i
                                ON i.id = sc.illustration_id
                                AND i.story_id = s.id
                            WHERE c.story_id = s.id
                              AND i.storage_key IS NOT NULL
                        ) opening ON TRUE
                        WHERE p.user_id = %s
                        """,
                        (user_id,),
                    )
                    return {
                        restore_id(row[0]): (row[1], row[2], row[3])
                        for row in cursor.fetchall()
                    }
        finally:
            connection.close()


# ============================================================
# MANUAL TESTS
# ============================================================

if __name__ == "__main__":
    import sys

    # These exercises use external services or write data to the test database.
    if "--integration-tests" not in sys.argv or "--local-tests" in sys.argv:
        print("Integration exercises skipped. Use --integration-tests with test credentials.")
        raise SystemExit(0)

    from ..domain.story import Story
    from ..domain.story_settings import StorySettings

    from .story_repository import StoryRepository

    # --------------------------------------------------------
    # CREATE REPOSITORIES
    # --------------------------------------------------------

    repository = StoryProjectRepository()
    story_repository = StoryRepository()

    user_id = "manual_test_user"

    # --------------------------------------------------------
    # CREATE STORY
    # --------------------------------------------------------

    settings = StorySettings(
        genre="Fantasy",
        tone="Dark",
        length="Medium",
        creativity=0.8,
    )

    story = Story(
        id=999001,
        title="Project Repository Story",
        settings=settings,
        world=None,
    )

    story_repository.save(story)

    # --------------------------------------------------------
    # CREATE PROJECT
    # --------------------------------------------------------

    project = StoryProject(
        id=999011,
        title="Project Repository Test",
    )

    # --------------------------------------------------------
    # SAVE PROJECT WITHOUT STORY
    # --------------------------------------------------------

    print("\n--- SAVE PROJECT ---")

    saved_project = repository.save(
        project,
        user_id,
    )

    print("Project saved:", saved_project.title)

    # --------------------------------------------------------
    # GET PROJECT BY ID FOR USER
    # --------------------------------------------------------

    print("\n--- GET PROJECT BY ID FOR USER ---")

    loaded_project = repository.get_by_id_for_user(
        project_id=project.id,
        user_id=user_id,
    )

    if loaded_project is None:
        raise Exception("Get by ID for user test failed.")

    if loaded_project.id != project.id:
        raise Exception("Project ID test failed.")

    assert loaded_project.id == project.id

    if loaded_project.title != project.title:
        raise Exception("Project title test failed.")

    if loaded_project.status != "Draft":
        raise Exception("Project status test failed.")

    if loaded_project.story_id is not None:
        raise Exception("Project story ID should be None.")

    print("Own project successfully retrieved.")

    # --------------------------------------------------------
    # GET PROJECT BELONGING TO ANOTHER USER
    # --------------------------------------------------------

    print("\n--- GET PROJECT BELONGING TO ANOTHER USER ---")

    foreign_project = repository.get_by_id_for_user(
        project_id=project.id,
        user_id="another_test_user",
    )

    if foreign_project is not None:
        raise Exception("Foreign project access test failed.")

    print("Foreign project access correctly denied.")

    # --------------------------------------------------------
    # GET NONEXISTENT PROJECT FOR USER
    # --------------------------------------------------------

    print("\n--- GET NONEXISTENT PROJECT FOR USER ---")

    missing_project = repository.get_by_id_for_user(
        project_id=999999,
        user_id=user_id,
    )

    if missing_project is not None:
        raise Exception("Nonexistent project test failed.")

    print("Nonexistent project correctly returned None.")

    # --------------------------------------------------------
    # GET PROJECT BY ID
    # --------------------------------------------------------

    print("\n--- GET PROJECT BY ID ---")

    loaded_project = repository.get_by_id(project.id)

    if loaded_project is None:
        raise Exception("Project was not found.")

    if loaded_project.id != project.id:
        raise Exception("Project ID test failed.")

    if loaded_project.title != project.title:
        raise Exception("Project title test failed.")

    if loaded_project.status != "Draft":
        raise Exception("Project status test failed.")

    if loaded_project.story_id is not None:
        raise Exception("Project story ID should be None.")

    # --------------------------------------------------------
    # GET PROJECTS BY USER
    # --------------------------------------------------------

    print("\n--- GET PROJECTS BY USER ---")

    projects = repository.get_by_user(user_id)

    if not any(item.id == project.id for item in projects):
        raise Exception("Get by user test failed.")

    print("Projects found:", len(projects))

    # --------------------------------------------------------
    # ATTACH STORY AND UPDATE PROJECT
    # --------------------------------------------------------

    print("\n--- UPDATE PROJECT ---")

    loaded_project.rename("Updated Project")
    loaded_project.change_status("In Progress")
    loaded_project.attach_story(story.id)

    repository.save(
        loaded_project,
        user_id,
    )

    # --------------------------------------------------------
    # VERIFY UPDATED PROJECT
    # --------------------------------------------------------

    print("\n--- VERIFY UPDATED PROJECT ---")

    updated_project = repository.get_by_id(project.id)

    if updated_project is None:
        raise Exception("Updated project was not found.")

    if updated_project.title != "Updated Project":
        raise Exception("Project update test failed.")

    if updated_project.status != "In Progress":
        raise Exception("Project status update test failed.")

    if updated_project.story_id != story.id:
        raise Exception("Project story reference test failed.")

    # --------------------------------------------------------
    # VERIFY NO DUPLICATES
    # --------------------------------------------------------

    print("\n--- VERIFY NO DUPLICATES ---")

    projects = repository.get_by_user(user_id)

    matching_projects = [
        item for item in projects
        if item.id == project.id
    ]

    if len(matching_projects) != 1:
        raise Exception("Duplicate projects detected.")

    # --------------------------------------------------------
    # TEST NONEXISTENT PROJECT
    # --------------------------------------------------------

    print("\n--- NONEXISTENT PROJECT ---")

    missing_project = repository.get_by_id(999999)

    if missing_project is not None:
        raise Exception("Nonexistent project test failed.")

    # --------------------------------------------------------
    # TEST SUMMARY
    # --------------------------------------------------------

    print("\n====================================")
    print("ALL STORY PROJECT REPOSITORY TESTS PASSED")
    print("====================================")
