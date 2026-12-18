# ============================================================
# IMPORTS
# ============================================================

from .database_ids import restore_id, optional_id
from ..domain.story import Story, StoryEditConflict
from ..domain.chapter import Chapter
from ..domain.scene import Scene, DialogueLine
from ..domain.character import Character
from ..domain.world import World
from ..domain.location import Location
from ..domain.artifact import Artifact
from ..domain.relationship import Relationship
from ..domain.illustration import Illustration
from ..domain.story_settings import StorySettings

from .database_connection import get_connection


# ============================================================
# STORY REPOSITORY
# ============================================================

class StoryRepository:

    # --------------------------------------------------------
    # SAVE
    # --------------------------------------------------------

    def save(self, story, connection=None):

        if connection is None:

            connection = get_connection()

            try:
                with connection:
                    self._save_story(story, connection)

            finally:
                connection.close()

        else:
            self._save_story(story, connection)

        return story

    # --------------------------------------------------------
    # GET EDIT REVISION
    # --------------------------------------------------------

    def get_edit_revision(self, story_id):

        connection = get_connection()

        try:
            with connection, connection.cursor() as cursor:

                # Get the current story revision using PostgreSQL xmin
                cursor.execute(
                    "SELECT xmin::text FROM stories WHERE id = %s",
                    (str(story_id),),
                )

                row = cursor.fetchone()

                # Return the first column if a row exists, otherwise return None.
                return row[0] if row else None

        finally:
            connection.close()

    # --------------------------------------------------------
    # SAVE STUDIO EDIT
    # --------------------------------------------------------

    def save_studio_edit(
        self,
        story,
        project_id,
        user_id,
        expected_revision,
    ):

        connection = get_connection()

        try:
            with connection, connection.cursor() as cursor:

                # Get the current revision and lock the story row
                cursor.execute(
                    "SELECT xmin::text FROM stories WHERE id = %s FOR UPDATE",
                    (str(story.id),),
                )

                revision = cursor.fetchone()

                # Verify project ownership and protect the project row
                cursor.execute(
                    """
                    SELECT id FROM story_projects
                    WHERE id = %s AND user_id = %s AND story_id = %s
                    FOR UPDATE
                    """,
                    (str(project_id), user_id, str(story.id)),
                )

                if cursor.fetchone() is None:
                    raise PermissionError(
                        "This story is unavailable for editing."
                    )

                # Check for concurrent modifications
                if revision is None or revision[0] != expected_revision:
                    raise StoryEditConflict()

                # Save the story within the same transaction
                self.save(story, connection)

                # CREATIVE DRAWER FIXED STATUS V1
                cursor.execute(
                    """
                    UPDATE story_projects
                    SET status = 'Draft'
                    WHERE id = %s AND user_id = %s AND story_id = %s
                      AND status = 'Completed'
                    """,
                    (str(project_id), user_id, str(story.id)),
                )

        finally:
            connection.close()

    # --------------------------------------------------------
    # SAVE STORY
    # --------------------------------------------------------

    def _save_elements(self, cursor, story):
        # ------------------------------------------------
        # SAVE WORLD
        # ------------------------------------------------

        if story.world is not None:

            cursor.execute(
                """
                INSERT INTO worlds (
                    id,
                    story_id,
                    name,
                    description,
                    source_library_item_id
                )
                VALUES (%s, %s, %s, %s, %s)
                """,
                (
                    str(story.world.id),
                    str(story.id),
                    story.world.name,
                    story.world.description,
                    (
                        optional_id(story.world.source_library_item_id)
                    ),
                ),
            )

        # ------------------------------------------------
        # SAVE CHARACTERS
        # ------------------------------------------------

        for character in story.characters:

            cursor.execute(
                """
                INSERT INTO characters (
                    id,
                    story_id,
                    name,
                    description,
                    role,
                    source_library_item_id
                )
                VALUES (%s, %s, %s, %s, %s, %s)
                """,
                (
                    str(character.id),
                    str(story.id),
                    character.name,
                    character.description,
                    character.role,
                    (
                        optional_id(character.source_library_item_id)
                    ),
                ),
            )

        # ------------------------------------------------
        # SAVE LOCATIONS
        # ------------------------------------------------

        for location in story.locations:

            cursor.execute(
                """
                INSERT INTO locations (
                    id,
                    story_id,
                    name,
                    description,
                    source_library_item_id
                )
                VALUES (%s, %s, %s, %s, %s)
                """,
                (
                    str(location.id),
                    str(story.id),
                    location.name,
                    location.description,
                    (
                        optional_id(location.source_library_item_id)
                    ),
                ),
            )

        # ------------------------------------------------
        # SAVE ARTIFACTS
        # ------------------------------------------------

        for artifact in story.artifacts:

            cursor.execute(
                """
                INSERT INTO artifacts (
                    id,
                    story_id,
                    name,
                    description,
                    source_library_item_id
                )
                VALUES (%s, %s, %s, %s, %s)
                """,
                (
                    str(artifact.id),
                    str(story.id),
                    artifact.name,
                    artifact.description,
                    (
                        optional_id(artifact.source_library_item_id)
                    ),
                ),
            )

        # ------------------------------------------------
        # SAVE ILLUSTRATIONS
        # ------------------------------------------------

        for illustration in story.illustrations:

            cursor.execute(
                """
                INSERT INTO illustrations (
                    id,
                    story_id,
                    storage_key,
                    content_type,
                    prompt,
                    created_at
                )
                VALUES (%s, %s, %s, %s, %s, %s)
                """,
                (
                    str(illustration.id),
                    str(story.id),
                    illustration.storage_key,
                    illustration.content_type,
                    illustration.prompt,
                    illustration.created_at,
                ),
            )


    def _save_structure(self, cursor, story):
        # ------------------------------------------------
        # SAVE CHAPTERS
        # ------------------------------------------------

        for chapter_position, chapter in enumerate(
            story.chapters,
            start=1,
        ):

            cursor.execute(
                """
                INSERT INTO chapters (
                    id,
                    story_id,
                    number,
                    title,
                    position
                )
                VALUES (%s, %s, %s, %s, %s)
                """,
                (
                    str(chapter.id),
                    str(story.id),
                    chapter.number,
                    chapter.title,
                    chapter_position,
                ),
            )

        # ------------------------------------------------
        # SAVE RELATIONSHIPS
        # ------------------------------------------------

        for relationship in story.relationships:

            cursor.execute(
                """
                INSERT INTO relationships (
                    id,
                    story_id,
                    character_id,
                    related_character_id,
                    relationship_type,
                    description
                )
                VALUES (%s, %s, %s, %s, %s, %s)
                """,
                (
                    str(relationship.id),
                    str(story.id),
                    str(relationship.character_id),
                    str(relationship.related_character_id),
                    relationship.relationship_type,
                    relationship.description,
                ),
            )


    def _load_elements(self, cursor, story, story_id):
        # ------------------------------------------------
        # GET CHARACTERS
        # ------------------------------------------------

        cursor.execute(
            """
            SELECT id, name, description, role, source_library_item_id
            FROM characters
            WHERE story_id = %s
            """,
            (str(story_id),),
        )

        for row in cursor.fetchall():

            story.add_character(
                Character(
                    id=restore_id(row[0]),
                    name=row[1],
                    description=row[2],
                    role=row[3],
                    source_library_item_id=restore_id(row[4]),
                )
            )

        # ------------------------------------------------
        # GET LOCATIONS
        # ------------------------------------------------

        cursor.execute(
            """
            SELECT id, name, description, source_library_item_id
            FROM locations
            WHERE story_id = %s
            """,
            (str(story_id),),
        )

        for row in cursor.fetchall():

            story.add_location(
                Location(
                    id=restore_id(row[0]),
                    name=row[1],
                    description=row[2],
                    source_library_item_id=restore_id(row[3]),
                )
            )

        # ------------------------------------------------
        # GET ARTIFACTS
        # ------------------------------------------------

        cursor.execute(
            """
            SELECT id, name, description, source_library_item_id
            FROM artifacts
            WHERE story_id = %s
            """,
            (str(story_id),),
        )

        for row in cursor.fetchall():

            story.add_artifact(
                Artifact(
                    id=restore_id(row[0]),
                    name=row[1],
                    description=row[2],
                    source_library_item_id=restore_id(row[3]),
                )
            )

        # ------------------------------------------------
        # GET ILLUSTRATIONS
        # ------------------------------------------------

        cursor.execute(
            """
            SELECT id, storage_key, content_type, prompt, created_at
            FROM illustrations
            WHERE story_id = %s
            """,
            (str(story_id),),
        )

        for row in cursor.fetchall():

            story.add_illustration(
                Illustration(
                    id=restore_id(row[0]),
                    storage_key=row[1],
                    content_type=row[2],
                    prompt=row[3],
                    created_at=row[4],
                )
            )

        # ------------------------------------------------
        # GET RELATIONSHIPS
        # ------------------------------------------------

        cursor.execute(
            """
            SELECT
                id,
                character_id,
                related_character_id,
                relationship_type,
                description
            FROM relationships
            WHERE story_id = %s
            """,
            (str(story_id),),
        )

        for row in cursor.fetchall():

            story.add_relationship(
                Relationship(
                    id=restore_id(row[0]),
                    character_id=restore_id(row[1]),
                    related_character_id=restore_id(row[2]),
                    relationship_type=row[3],
                    description=row[4],
                )
            )


    def _save_story(self, story, connection):

        with connection.cursor() as cursor:

            cursor.execute(
                """
                INSERT INTO stories (
                    id,
                    title,
                    genre,
                    tone,
                    length,
                    creativity
                )
                VALUES (%s, %s, %s, %s, %s, %s)
                ON CONFLICT (id)
                DO UPDATE SET
                    title = EXCLUDED.title,
                    genre = EXCLUDED.genre,
                    tone = EXCLUDED.tone,
                    length = EXCLUDED.length,
                    creativity = EXCLUDED.creativity
                """,
                (
                    str(story.id),
                    story.title,
                    story.settings.genre,
                    story.settings.tone,
                    story.settings.length,
                    story.settings.creativity,
                ),
            )

            # ------------------------------------------------
            # DELETE EXISTING ELEMENTS
            # ------------------------------------------------

            cursor.execute(
                "DELETE FROM chapters WHERE story_id = %s",
                (str(story.id),),
            )

            cursor.execute(
                "DELETE FROM relationships WHERE story_id = %s",
                (str(story.id),),
            )

            cursor.execute(
                "DELETE FROM illustrations WHERE story_id = %s",
                (str(story.id),),
            )

            cursor.execute(
                "DELETE FROM characters WHERE story_id = %s",
                (str(story.id),),
            )

            cursor.execute(
                "DELETE FROM locations WHERE story_id = %s",
                (str(story.id),),
            )

            cursor.execute(
                "DELETE FROM artifacts WHERE story_id = %s",
                (str(story.id),),
            )

            cursor.execute(
                "DELETE FROM worlds WHERE story_id = %s",
                (str(story.id),),
            )

            self._save_elements(cursor, story)

            self._save_structure(cursor, story)
            self._save_scenes(cursor, story)

    def _save_scenes(self, cursor, story):

        # ------------------------------------------------
        # SAVE SCENES
        # ------------------------------------------------

        for chapter in story.chapters:

            for scene_position, scene in enumerate(
                chapter.scenes,
                start=1,
            ):

                cursor.execute(
                    """
                    INSERT INTO scenes (
                        id,
                        chapter_id,
                        title,
                        content,
                        position,
                        location_id,
                        illustration_id
                    )
                    VALUES (%s, %s, %s, %s, %s, %s, %s)
                    """,
                    (
                        str(scene.id),
                        str(chapter.id),
                        scene.title,
                        scene.content,
                        scene_position,
                        (
                            optional_id(scene.location_id)
                        ),
                        (
                            optional_id(scene.illustration_id)
                        ),
                    ),
                )

                # --------------------------------------------
                # SAVE DIALOGUE LINES
                # --------------------------------------------

                for dialogue_position, line in enumerate(
                    scene.dialogue,
                    start=1,
                ):

                    cursor.execute(
                        """
                        INSERT INTO dialogue_lines (
                            id,
                            scene_id,
                            speaker_character_id,
                            text,
                            position
                        )
                        VALUES (%s, %s, %s, %s, %s)
                        """,
                        (
                            str(line.id),
                            str(scene.id),
                            str(line.speaker_character_id),
                            line.text,
                            dialogue_position,
                        ),
                    )

                # --------------------------------------------
                # SAVE SCENE CHARACTERS
                # --------------------------------------------

                for character_id in scene.character_ids:

                    cursor.execute(
                        """
                        INSERT INTO scene_characters (
                            scene_id,
                            character_id
                        )
                        VALUES (%s, %s)
                        """,
                        (
                            str(scene.id),
                            str(character_id),
                        ),
                    )

                # --------------------------------------------
                # SAVE SCENE ARTIFACTS
                # --------------------------------------------

                for artifact_id in scene.artifact_ids:

                    cursor.execute(
                        """
                        INSERT INTO scene_artifacts (
                            scene_id,
                            artifact_id
                        )
                        VALUES (%s, %s)
                        """,
                        (
                            str(scene.id),
                            str(artifact_id),
                        ),
                    )

                # --------------------------------------------
                # SAVE SCENE RELATIONSHIPS
                # --------------------------------------------

                for relationship_id in scene.relationship_ids:

                    cursor.execute(
                        """
                        INSERT INTO scene_relationships (
                            scene_id,
                            relationship_id
                        )
                        VALUES (%s, %s)
                        """,
                        (
                            str(scene.id),
                            str(relationship_id),
                        ),
                    )

    # --------------------------------------------------------
    # GET BY ID
    # --------------------------------------------------------

    def get_by_id(self, story_id, with_revision=False):

        connection = get_connection()

        try:
            with connection:
                with connection.cursor() as cursor:

                    # ------------------------------------------------
                    # Read the revision and all related rows from one snapshot.
                    cursor.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ")
                    # GET STORY
                    # ------------------------------------------------

                    cursor.execute(
                        """
                        SELECT id, title, genre, tone, length, creativity, xmin::text
                        FROM stories
                        WHERE id = %s
                        """,
                        (str(story_id),),
                    )

                    story_row = cursor.fetchone()

                    if story_row is None:
                        return None

                    settings = StorySettings(
                        genre=story_row[2],
                        tone=story_row[3],
                        length=story_row[4],
                        creativity=story_row[5],
                    )

                    # ------------------------------------------------
                    # GET WORLD
                    # ------------------------------------------------

                    cursor.execute(
                        """
                        SELECT id, name, description, source_library_item_id
                        FROM worlds
                        WHERE story_id = %s
                        """,
                        (str(story_id),),
                    )

                    world_row = cursor.fetchone()

                    world = None

                    if world_row is not None:
                        world = World(
                            id=restore_id(world_row[0]),
                            name=world_row[1],
                            description=world_row[2],
                            source_library_item_id=restore_id(world_row[3]),
                        )

                    story = Story(
                        id=restore_id(story_row[0]),
                        title=story_row[1],
                        settings=settings,
                        world=world,
                    )

                    self._load_elements(cursor, story, story_id)
                    self._load_chapters(cursor, story, story_id)
                    if with_revision:
                        return story, story_row[6]
                    return story

        finally:
            connection.close()


    def _load_chapters(self, cursor, story, story_id):

        # ------------------------------------------------
        # GET CHAPTERS
        # ------------------------------------------------

        cursor.execute(
            """
            SELECT id, number, title
            FROM chapters
            WHERE story_id = %s
            ORDER BY position
            """,
            (str(story_id),),
        )

        chapter_rows = cursor.fetchall()

        for row in chapter_rows:

            chapter = Chapter(
                id=restore_id(row[0]),
                number=row[1],
                title=row[2],
            )

            story.add_chapter(chapter)

            # ------------------------------------------------
            # GET SCENES
            # ------------------------------------------------

            cursor.execute(
                """
                SELECT
                    id,
                    title,
                    content,
                    location_id,
                    illustration_id
                FROM scenes
                WHERE chapter_id = %s
                ORDER BY position
                """,
                (str(row[0]),),
            )

            scene_rows = cursor.fetchall()

            for scene_row in scene_rows:

                scene = Scene(
                    id=restore_id(scene_row[0]),
                    title=scene_row[1],
                    content=scene_row[2],
                    location_id=restore_id(scene_row[3]),
                    illustration_id=restore_id(scene_row[4]),
                )

                chapter.add_scene(scene)

                # --------------------------------------------
                # GET DIALOGUE LINES
                # --------------------------------------------

                cursor.execute(
                    """
                    SELECT id, speaker_character_id, text
                    FROM dialogue_lines
                    WHERE scene_id = %s
                    ORDER BY position
                    """,
                    (str(scene_row[0]),),
                )

                for line_row in cursor.fetchall():

                    scene.add_dialogue_line(
                        DialogueLine(
                            id=restore_id(line_row[0]),
                            speaker_character_id=restore_id(line_row[1]),
                            text=line_row[2],
                        )
                    )

                # --------------------------------------------
                # GET SCENE CHARACTERS
                # --------------------------------------------

                cursor.execute(
                    """
                    SELECT character_id
                    FROM scene_characters
                    WHERE scene_id = %s
                    """,
                    (str(scene_row[0]),),
                )

                loaded_ids = []
                for item in cursor.fetchall():
                    loaded_ids.append(restore_id(item[0]))
                scene.character_ids = loaded_ids

                # --------------------------------------------
                # GET SCENE ARTIFACTS
                # --------------------------------------------

                cursor.execute(
                    """
                    SELECT artifact_id
                    FROM scene_artifacts
                    WHERE scene_id = %s
                    """,
                    (str(scene_row[0]),),
                )

                loaded_ids = []
                for item in cursor.fetchall():
                    loaded_ids.append(restore_id(item[0]))
                scene.artifact_ids = loaded_ids

                # --------------------------------------------
                # GET SCENE RELATIONSHIPS
                # --------------------------------------------

                cursor.execute(
                    """
                    SELECT relationship_id
                    FROM scene_relationships
                    WHERE scene_id = %s
                    """,
                    (str(scene_row[0]),),
                )

                loaded_ids = []
                for item in cursor.fetchall():
                    loaded_ids.append(restore_id(item[0]))
                scene.relationship_ids = loaded_ids

# ============================================================
# MANUAL TESTS
# ============================================================

if __name__ == "__main__":

    import sys
    from unittest.mock import MagicMock, patch

    # External services require an explicit integration run.
    run_integration_tests = "--integration-tests" in sys.argv and "--local-tests" not in sys.argv

    if run_integration_tests:
        from datetime import datetime

        # --------------------------------------------------------
        # CREATE REPOSITORY
        # --------------------------------------------------------

        repository = StoryRepository()

        # --------------------------------------------------------
        # CREATE STORY SETTINGS
        # --------------------------------------------------------

        settings = StorySettings(
            genre="Fantasy",
            tone="Dark",
            length="Medium",
            creativity=0.8,
        )

        # --------------------------------------------------------
        # CREATE WORLD
        # --------------------------------------------------------

        world = World(
            id=999101,
            name="Dark Kingdom",
            description="A mysterious kingdom.",
            source_library_item_id=501,
        )

        # --------------------------------------------------------
        # CREATE STORY
        # --------------------------------------------------------

        story = Story(
            id=999001,
            title="Repository Test",
            settings=settings,
            world=world,
        )

        # --------------------------------------------------------
        # CREATE CHARACTERS
        # --------------------------------------------------------

        character_1 = Character(
            id=999201,
            name="Elias",
            description="A young warrior.",
            role="protagonist",
            source_library_item_id=601,
        )

        character_2 = Character(
            id=999202,
            name="Marcus",
            description="An experienced knight.",
            role="supporting",
        )

        story.add_character(character_1)
        story.add_character(character_2)

        # --------------------------------------------------------
        # CREATE LOCATION
        # --------------------------------------------------------

        location = Location(
            id=999301,
            name="Dark Forest",
            description="A dangerous forest.",
            source_library_item_id=701,
        )

        story.add_location(location)

        # --------------------------------------------------------
        # CREATE ARTIFACT
        # --------------------------------------------------------

        artifact = Artifact(
            id=999401,
            name="Ancient Sword",
            description="A legendary sword.",
            source_library_item_id=801,
        )

        story.add_artifact(artifact)

        # --------------------------------------------------------
        # CREATE RELATIONSHIP
        # --------------------------------------------------------

        relationship = Relationship(
            id=999501,
            character_id=character_1.id,
            related_character_id=character_2.id,
            relationship_type="Friendship",
            description="They have known each other for years.",
        )

        story.add_relationship(relationship)

        # --------------------------------------------------------
        # CREATE ILLUSTRATION
        # --------------------------------------------------------

        illustration = Illustration(
            id=999601,
            storage_key="stories/999001/scenes/999701/illustration.png",
            content_type="image/png",
            prompt="A dark fantasy forest.",
            created_at=datetime(2026, 11, 21, 10, 0, 0),
        )

        story.add_illustration(illustration)

        # --------------------------------------------------------
        # CREATE CHAPTER
        # --------------------------------------------------------

        chapter = Chapter(
            id=999801,
            number=1,
            title="The Beginning",
        )

        story.add_chapter(chapter)

        # --------------------------------------------------------
        # CREATE SCENES
        # --------------------------------------------------------

        scene_1 = Scene(
            id=999701,
            title="The Encounter",
            content="Elias meets Marcus in the forest.",
            character_ids=[
                character_1.id,
                character_2.id,
            ],
            location_id=location.id,
            artifact_ids=[
                artifact.id,
            ],
            relationship_ids=[
                relationship.id,
            ],
            illustration_id=illustration.id,
        )

        scene_2 = Scene(
            id=999702,
            title="The Warning",
            content="Marcus warns Elias about the danger.",
            character_ids=[
                character_1.id,
                character_2.id,
            ],
        )

        chapter.add_scene(scene_1)
        chapter.add_scene(scene_2)

        # --------------------------------------------------------
        # CREATE DIALOGUE
        # --------------------------------------------------------

        scene_1.add_dialogue_line(
            DialogueLine(
                id=999901,
                speaker_character_id=character_1.id,
                text="Who are you?",
            )
        )

        scene_1.add_dialogue_line(
            DialogueLine(
                id=999902,
                speaker_character_id=character_2.id,
                text="Someone who can help you.",
            )
        )

        # --------------------------------------------------------
        # SAVE STORY
        # --------------------------------------------------------

        print("\n--- SAVE STORY ---")

        repository.save(story)

        print("Story saved.")

        # --------------------------------------------------------
        # GET STORY
        # --------------------------------------------------------

        print("\n--- GET STORY ---")

        loaded_story = repository.get_by_id(story.id)

        if loaded_story is None:
            raise Exception("Story was not found.")

        print("Story:", loaded_story.title)
        print("ID:", loaded_story.id)

        # --------------------------------------------------------
        # VERIFY STORY SETTINGS
        # --------------------------------------------------------

        print("\n--- VERIFY SETTINGS ---")

        if loaded_story.settings.genre != "Fantasy":
            raise Exception("Genre test failed.")

        if loaded_story.settings.creativity != 0.8:
            raise Exception("Creativity test failed.")

        # --------------------------------------------------------
        # VERIFY WORLD
        # --------------------------------------------------------

        print("\n--- VERIFY WORLD ---")

        if loaded_story.world is None:
            raise Exception("World was not loaded.")

        if loaded_story.world.name != "Dark Kingdom":
            raise Exception("World test failed.")

        if loaded_story.world.source_library_item_id != 501:
            raise Exception("World source ID test failed.")

        # --------------------------------------------------------
        # VERIFY CHARACTERS
        # --------------------------------------------------------

        print("\n--- VERIFY CHARACTERS ---")

        if len(loaded_story.characters) != 2:
            raise Exception("Characters count test failed.")

        if loaded_story.characters[0].name != "Elias":
            raise Exception("First character test failed.")

        if loaded_story.characters[0].source_library_item_id != 601:
            raise Exception("Character source ID test failed.")

        # --------------------------------------------------------
        # VERIFY LOCATION
        # --------------------------------------------------------

        print("\n--- VERIFY LOCATIONS ---")

        if len(loaded_story.locations) != 1:
            raise Exception("Locations count test failed.")

        if loaded_story.locations[0].name != "Dark Forest":
            raise Exception("Location test failed.")

        # --------------------------------------------------------
        # VERIFY ARTIFACT
        # --------------------------------------------------------

        print("\n--- VERIFY ARTIFACTS ---")

        if len(loaded_story.artifacts) != 1:
            raise Exception("Artifacts count test failed.")

        if loaded_story.artifacts[0].name != "Ancient Sword":
            raise Exception("Artifact test failed.")

        # --------------------------------------------------------
        # VERIFY RELATIONSHIP
        # --------------------------------------------------------

        print("\n--- VERIFY RELATIONSHIPS ---")

        if len(loaded_story.relationships) != 1:
            raise Exception("Relationships count test failed.")

        loaded_relationship = loaded_story.relationships[0]

        if loaded_relationship.character_id != character_1.id:
            raise Exception("Relationship character ID test failed.")

        if loaded_relationship.related_character_id != character_2.id:
            raise Exception("Relationship related character ID test failed.")

        # --------------------------------------------------------
        # VERIFY ILLUSTRATION
        # --------------------------------------------------------

        print("\n--- VERIFY ILLUSTRATIONS ---")

        if len(loaded_story.illustrations) != 1:
            raise Exception("Illustrations count test failed.")

        if loaded_story.illustrations[0].storage_key != illustration.storage_key:
            raise Exception("Illustration storage key test failed.")

        # --------------------------------------------------------
        # VERIFY CHAPTERS AND SCENES
        # --------------------------------------------------------

        print("\n--- VERIFY CHAPTERS AND SCENES ---")

        if len(loaded_story.chapters) != 1:
            raise Exception("Chapters count test failed.")

        loaded_chapter = loaded_story.chapters[0]

        if loaded_chapter.title != "The Beginning":
            raise Exception("Chapter title test failed.")

        if len(loaded_chapter.scenes) != 2:
            raise Exception("Scenes count test failed.")

        loaded_scene = loaded_chapter.scenes[0]

        if loaded_scene.title != "The Encounter":
            raise Exception("Scene title test failed.")

        # --------------------------------------------------------
        # VERIFY SCENE REFERENCES
        # --------------------------------------------------------

        print("\n--- VERIFY SCENE REFERENCES ---")

        if loaded_scene.character_ids != [999201, 999202]:
            raise Exception("Scene characters test failed.")

        if loaded_scene.location_id != 999301:
            raise Exception("Scene location test failed.")

        if loaded_scene.artifact_ids != [999401]:
            raise Exception("Scene artifacts test failed.")

        if loaded_scene.relationship_ids != [999501]:
            raise Exception("Scene relationships test failed.")

        if loaded_scene.illustration_id != 999601:
            raise Exception("Scene illustration test failed.")

        # --------------------------------------------------------
        # VERIFY DIALOGUE
        # --------------------------------------------------------

        print("\n--- VERIFY DIALOGUE ---")

        if len(loaded_scene.dialogue) != 2:
            raise Exception("Dialogue count test failed.")

        if loaded_scene.dialogue[0].text != "Who are you?":
            raise Exception("First dialogue test failed.")

        if loaded_scene.dialogue[1].text != "Someone who can help you.":
            raise Exception("Second dialogue test failed.")

        # --------------------------------------------------------
        # VERIFY ORDER
        # --------------------------------------------------------

        print("\n--- VERIFY ORDER ---")

        if loaded_chapter.scenes[0].id != 999701:
            raise Exception("First scene position test failed.")

        if loaded_chapter.scenes[1].id != 999702:
            raise Exception("Second scene position test failed.")

    # --------------------------------------------------------
    # TEST READ THE CURRENT REVISION
    # --------------------------------------------------------

    edit_repository = StoryRepository()
    edit_story = MagicMock(id="story")
    edit_repository.save = MagicMock()
    with patch("__main__.get_connection") as connect:
        connection = connect.return_value
        cursor = connection.cursor.return_value.__enter__.return_value
        cursor.fetchone.side_effect = [("7",), None]
        assert edit_repository.get_edit_revision(edit_story.id) == "7"
        assert edit_repository.get_edit_revision("missing") is None
        assert connection.close.call_count == 2

    print("READ THE CURRENT REVISION PASSED")

    # --------------------------------------------------------
    # TEST REJECT A STALE EDIT
    # --------------------------------------------------------

    with patch("__main__.get_connection") as connect:
        connection = connect.return_value
        cursor = connection.cursor.return_value.__enter__.return_value
        cursor.fetchone.side_effect = [("8",), ("project",)]
        try:
            edit_repository.save_studio_edit(edit_story, "project", "user", "7")
        except StoryEditConflict:
            edit_repository.save.assert_not_called()
        else:
            raise AssertionError("Stale revision accepted.")
        connection.close.assert_called_once()

    print("REJECT A STALE EDIT PASSED")

    # --------------------------------------------------------
    # TEST REJECT ACCESS TO ANOTHER PROJECT
    # --------------------------------------------------------

    with patch("__main__.get_connection") as connect:
        connection = connect.return_value
        cursor = connection.cursor.return_value.__enter__.return_value
        cursor.fetchone.side_effect = [("8",), None]
        try:
            edit_repository.save_studio_edit(edit_story, "project", "other", "8")
        except PermissionError:
            edit_repository.save.assert_not_called()
        else:
            raise AssertionError("Edit without ownership accepted.")
        connection.close.assert_called_once()

    print("REJECT ACCESS TO ANOTHER PROJECT PASSED")

    # --------------------------------------------------------
    # TEST SAVE WITH THE LOCKED CONNECTION
    # --------------------------------------------------------

    with patch("__main__.get_connection") as connect:
        connection = connect.return_value
        cursor = connection.cursor.return_value.__enter__.return_value
        cursor.fetchone.side_effect = [("8",), ("project",)]
        edit_repository.save_studio_edit(edit_story, "project", "user", "8")
        edit_repository.save.assert_called_once_with(edit_story, connection)
        connection.close.assert_called_once()

    print("SAVE WITH THE LOCKED CONNECTION PASSED")

    if run_integration_tests:
        # --------------------------------------------------------
        # TEST UPDATE AND SECOND SAVE
        # --------------------------------------------------------

        print("\n--- TEST UPDATE AND SECOND SAVE ---")

        loaded_story.rename("Updated Repository Test")

        loaded_story.settings.tone = "Epic"

        loaded_story.chapters[0].scenes[0].rename("Updated Encounter")

        repository.save(loaded_story)

        updated_story = repository.get_by_id(story.id)

        if updated_story is None:
            raise Exception("Updated story was not found.")

        if updated_story.title != "Updated Repository Test":
            raise Exception("Story update test failed.")

        if updated_story.settings.tone != "Epic":
            raise Exception("Settings update test failed.")

        if updated_story.chapters[0].scenes[0].title != "Updated Encounter":
            raise Exception("Scene update test failed.")

        # --------------------------------------------------------
        # VERIFY NO DUPLICATES AFTER SECOND SAVE
        # --------------------------------------------------------

        print("\n--- VERIFY NO DUPLICATES ---")

        if len(updated_story.characters) != 2:
            raise Exception("Duplicate characters detected.")

        if len(updated_story.chapters) != 1:
            raise Exception("Duplicate chapters detected.")

        if len(updated_story.chapters[0].scenes) != 2:
            raise Exception("Duplicate scenes detected.")

        if len(updated_story.relationships) != 1:
            raise Exception("Duplicate relationships detected.")

    # --------------------------------------------------------
    # TEST SUMMARY
    # --------------------------------------------------------

    if run_integration_tests:
        print("\n====================================")
        print("ALL STORY REPOSITORY TESTS PASSED")
        print("====================================")
    print("\n--- ALL TESTS PASSED ---")
