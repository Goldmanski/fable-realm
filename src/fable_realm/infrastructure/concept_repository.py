# ============================================================
# IMPORTS
# ============================================================

from psycopg2.extras import Json

from .database_ids import restore_id
from ..domain.story_origin import BLUEPRINT_FIELDS, CONCEPT_FIELDS
from ..domain.blueprint_section import LIST_SECTIONS, validate_section_value
from ..domain.concept import Concept
from ..domain.concept_section import ConceptSection

from .database_connection import get_connection

# ============================================================
# CONCEPT REPOSITORY
# ============================================================

class ConceptRepository:

    # --------------------------------------------------------
    # SAVE
    # --------------------------------------------------------

    def ensure_pending_change_storage(self):
        # Upgrade existing databases before opening the Concept write transaction.
        connection = get_connection()
        try:
            with connection, connection.cursor() as cursor:
                cursor.execute("""
                    SELECT EXISTS (
                        SELECT 1 FROM pg_attribute
                        WHERE attrelid = 'concepts'::regclass
                          AND attname = 'pending_changes' AND NOT attisdropped
                    )
                """)
                if not cursor.fetchone()[0]:
                    cursor.execute("""
                        ALTER TABLE concepts ADD COLUMN IF NOT EXISTS
                            pending_changes jsonb NOT NULL DEFAULT '{}'::jsonb
                    """)
        finally:
            connection.close()

    def save(self, concept, user_id, connection=None, blueprint_proposal=None):
        if connection is not None:
            return self._save(concept, user_id, connection, blueprint_proposal)

        connection = get_connection()
        try:
            with connection:
                return self._save(concept, user_id, connection, blueprint_proposal)
        finally:
            connection.close()

    def _save(self, concept, user_id, connection, blueprint_proposal=None):
        with connection.cursor() as cursor:

            # VERIFY PROJECT OWNERSHIP

            cursor.execute(
                """
                SELECT id
                FROM story_projects
                WHERE id = %s AND user_id = %s
                AND story_id IS NULL FOR UPDATE
                """,
                (
                    str(concept.project_id),
                    user_id,
                ),
            )

            if cursor.fetchone() is None:
                raise ValueError("Project does not belong to this user")

            # Compare the seven creative decisions, ignoring chat-only changes.
            cursor.execute(
                """SELECT xmin::text, story_idea, genre, world, main_characters,
                          atmosphere, main_conflict, story_direction,
                          to_jsonb(concepts)->'pending_changes'
                   FROM concepts WHERE project_id = %s""",
                (str(concept.project_id),),
            )
            previous = cursor.fetchone()
            revision = None
            if previous:
                revision = previous[0]
            if revision != concept.revision:
                raise ValueError("Concept changed. Review the latest conversation and retry.")

            if previous:
                values = []
                for field in CONCEPT_FIELDS:
                    values.append(getattr(concept, field).value)
                if tuple(values) != previous[1:8] or blueprint_proposal is not None:
                    confirmed = {}
                    for field in CONCEPT_FIELDS:
                        section = getattr(concept, field)
                        if section.accepted:
                            confirmed[field] = section.value
                    self._sync_blueprint(cursor, concept.project_id, confirmed, blueprint_proposal)

            # SAVE CONCEPT

            cursor.execute(
                """
                INSERT INTO concepts (
                    id,
                    project_id,

                    story_idea,
                    story_idea_source,
                    story_idea_accepted,

                    genre,
                    genre_source,
                    genre_accepted,

                    world,
                    world_source,
                    world_accepted,

                    main_characters,
                    main_characters_source,
                    main_characters_accepted,

                    atmosphere,
                    atmosphere_source,
                    atmosphere_accepted,

                    main_conflict,
                    main_conflict_source,
                    main_conflict_accepted,

                    story_direction,
                    story_direction_source,
                    story_direction_accepted,

                    status
                )
                VALUES (
                    %s, %s,
                    %s, %s, %s,
                    %s, %s, %s,
                    %s, %s, %s,
                    %s, %s, %s,
                    %s, %s, %s,
                    %s, %s, %s,
                    %s, %s, %s,
                    %s
                )
                ON CONFLICT (id)
                DO UPDATE SET
                    story_idea = EXCLUDED.story_idea,
                    story_idea_source = EXCLUDED.story_idea_source,
                    story_idea_accepted = EXCLUDED.story_idea_accepted,

                    genre = EXCLUDED.genre,
                    genre_source = EXCLUDED.genre_source,
                    genre_accepted = EXCLUDED.genre_accepted,

                    world = EXCLUDED.world,
                    world_source = EXCLUDED.world_source,
                    world_accepted = EXCLUDED.world_accepted,

                    main_characters = EXCLUDED.main_characters,
                    main_characters_source = EXCLUDED.main_characters_source,
                    main_characters_accepted = EXCLUDED.main_characters_accepted,

                    atmosphere = EXCLUDED.atmosphere,
                    atmosphere_source = EXCLUDED.atmosphere_source,
                    atmosphere_accepted = EXCLUDED.atmosphere_accepted,

                    main_conflict = EXCLUDED.main_conflict,
                    main_conflict_source = EXCLUDED.main_conflict_source,
                    main_conflict_accepted = EXCLUDED.main_conflict_accepted,

                    story_direction = EXCLUDED.story_direction,
                    story_direction_source = EXCLUDED.story_direction_source,
                    story_direction_accepted = EXCLUDED.story_direction_accepted,

                    status = EXCLUDED.status

                WHERE concepts.project_id = EXCLUDED.project_id

                RETURNING xmin::text
                """,
                (
                    str(concept.id),
                    str(concept.project_id),

                    concept.story_idea.value,
                    concept.story_idea.source,
                    concept.story_idea.accepted,

                    concept.genre.value,
                    concept.genre.source,
                    concept.genre.accepted,

                    concept.world.value,
                    concept.world.source,
                    concept.world.accepted,

                    concept.main_characters.value,
                    concept.main_characters.source,
                    concept.main_characters.accepted,

                    concept.atmosphere.value,
                    concept.atmosphere.source,
                    concept.atmosphere.accepted,

                    concept.main_conflict.value,
                    concept.main_conflict.source,
                    concept.main_conflict.accepted,

                    concept.story_direction.value,
                    concept.story_direction.source,
                    concept.story_direction.accepted,

                    concept.status,
                ),
            )

            saved = cursor.fetchone()
            if saved is None:
                raise ValueError("Concept does not belong to this project")

            previous_changes = {}
            if previous:
                previous_changes = previous[8] or {}
            if previous_changes != concept.pending_changes:
                cursor.execute("""
                    UPDATE concepts SET pending_changes = %s
                    WHERE id = %s RETURNING xmin::text
                """, (Json(concept.pending_changes), str(concept.id)))
                saved = cursor.fetchone()

        concept.revision = saved[0]
        return concept

    # --------------------------------------------------------
    # SYNC CONFIRMED CONCEPT DECISIONS WITH THE BLUEPRINT
    # --------------------------------------------------------

    def reconcile_blueprint(self, project_id, user_id):
        # Repair existing drafts that still contain Concept sources from before a change.
        connection = get_connection()
        try:
            with connection, connection.cursor() as cursor:
                cursor.execute("""
                    SELECT p.id
                    FROM story_projects p
                    WHERE p.id = %s AND p.user_id = %s AND p.story_id IS NULL
                    FOR UPDATE OF p
                """, (str(project_id), user_id))
                row = cursor.fetchone()
                if row is None:
                    return
                # Read Concept again after locking the project. Its row may have changed
                # while the lock was held by a confirming session.
                cursor.execute("SELECT to_jsonb(c) FROM concepts c WHERE c.project_id = %s", (str(project_id),))
                row = cursor.fetchone()
                if row is None:
                    return
                concept = row[0]
                confirmed = {}
                for name in CONCEPT_FIELDS:
                    if concept[f"{name}_accepted"]:
                        confirmed[name] = concept[name]
                self._sync_blueprint(cursor, project_id, confirmed)
        finally:
            connection.close()

    def _sync_blueprint(self, cursor, project_id, confirmed, proposal=None):
        cursor.execute(
            "SELECT to_jsonb(b), b.xmin::text FROM story_blueprints b WHERE b.project_id = %s",
            (str(project_id),),
        )
        row = cursor.fetchone()
        if proposal is not None:
            # The project lock also protects Blueprint saves. Review a new proposal if it changed.
            if row is None or row[1] != proposal["revision"]:
                raise ValueError("The Blueprint changed. Ask TARS to review your change again.")

        if row is None:
            return

        blueprint = row[0]
        assignments = []
        values = []
        plot_source_changed = False
        for concept_name in CONCEPT_FIELDS:
            value = confirmed.get(concept_name)
            # Skip sections that have no confirmed Concept value.
            if not value:
                continue

            blueprint_name = concept_name
            if concept_name == "story_idea":
                blueprint_name = "synopsis"

            source_column = f"{blueprint_name}_source_value"
            value_column = f"{blueprint_name}_value"
            # Skip unchanged sources and legacy sections with no recorded source.
            old_source = blueprint[source_column]
            if old_source == value or (old_source is None and proposal is None):
                continue

            if concept_name in ("main_conflict", "story_direction"):
                plot_source_changed = True

            # These column names come only from the fixed Concept section list.
            assignments.append(f"{source_column} = %s")
            if blueprint_name == "main_characters":
                values.append(Json(value))
            else:
                values.append(value)

            # A reviewed proposal supplies the exact Blueprint text separately from its sources.
            if proposal is None:
                assignments.append(f"{value_column} = %s")
                if blueprint_name == "main_characters":
                    characters = []
                    for line in value.splitlines():
                        if line.strip():
                            characters.append(line.strip())
                    values.append(Json(characters))
                else:
                    values.append(value)

        if proposal is not None:
            for name in BLUEPRINT_FIELDS:
                if name in proposal["changes"]:
                    value = proposal["changes"][name]
                    validate_section_value(name, value)
                    assignments.append(f"{name}_value = %s")
                    if name in LIST_SECTIONS:
                        values.append(Json(value))
                    else:
                        values.append(value)

        if assignments:
            has_plot_sources = "main_conflict" in confirmed and "story_direction" in confirmed
            if plot_source_changed and has_plot_sources:
                # The outline stays intact. Its source is a JSON string, like in BlueprintRepository.
                plot_source = (
                    f"Main Conflict: {confirmed['main_conflict']}\n"
                    f"Story Direction: {confirmed['story_direction']}"
                )
                assignments.append("plot_outline_source_value = %s")
                values.append(Json(plot_source))
            for field in BLUEPRINT_FIELDS:
                assignments.append(f"{field}_accepted = FALSE")
            values.append(str(project_id))
            cursor.execute(
                f"UPDATE story_blueprints SET {', '.join(assignments)} WHERE project_id = %s",
                tuple(values),
            )

    # --------------------------------------------------------
    # GET BY PROJECT ID
    # --------------------------------------------------------

    def get_by_project_id(self, project_id, user_id):

        connection = get_connection()

        try:
            with connection:
                with connection.cursor() as cursor:

                    cursor.execute(
                        """
                        SELECT
                            concepts.id,
                            concepts.project_id,

                            concepts.story_idea,
                            concepts.story_idea_source,
                            concepts.story_idea_accepted,

                            concepts.genre,
                            concepts.genre_source,
                            concepts.genre_accepted,

                            concepts.world,
                            concepts.world_source,
                            concepts.world_accepted,

                            concepts.main_characters,
                            concepts.main_characters_source,
                            concepts.main_characters_accepted,

                            concepts.atmosphere,
                            concepts.atmosphere_source,
                            concepts.atmosphere_accepted,

                            concepts.main_conflict,
                            concepts.main_conflict_source,
                            concepts.main_conflict_accepted,

                            concepts.story_direction,
                            concepts.story_direction_source,
                            concepts.story_direction_accepted,

                            concepts.status,
                            concepts.xmin::text,
                            to_jsonb(concepts)->'pending_changes'

                        FROM concepts

                        JOIN story_projects
                            ON concepts.project_id = story_projects.id

                        WHERE concepts.project_id = %s
                        AND story_projects.user_id = %s
                        """,
                        (
                            str(project_id),
                            user_id,
                        ),
                    )

                    row = cursor.fetchone()

                    if row is None:
                        return None

                    concept = Concept(
                        id=restore_id(row[0]),
                        project_id=restore_id(row[1]),
                    )

                    concept.story_idea = ConceptSection(
                        value=row[2],
                        source=row[3],
                        accepted=row[4],
                    )

                    concept.genre = ConceptSection(
                        value=row[5],
                        source=row[6],
                        accepted=row[7],
                    )

                    concept.world = ConceptSection(
                        value=row[8],
                        source=row[9],
                        accepted=row[10],
                    )

                    concept.main_characters = ConceptSection(
                        value=row[11],
                        source=row[12],
                        accepted=row[13],
                    )

                    concept.atmosphere = ConceptSection(
                        value=row[14],
                        source=row[15],
                        accepted=row[16],
                    )

                    concept.main_conflict = ConceptSection(
                        value=row[17],
                        source=row[18],
                        accepted=row[19],
                    )

                    concept.story_direction = ConceptSection(
                        value=row[20],
                        source=row[21],
                        accepted=row[22],
                    )

                    concept.status = row[23]
                    concept.revision = row[24]
                    concept.pending_changes = row[25] or {}

                    return concept

        finally:
            connection.close()


# ============================================================
# MANUAL TESTS
# ============================================================

if __name__ == "__main__":
    import sys

    from unittest.mock import MagicMock

    # A chat-only save preserves approvals. A new creative decision resets them.
    repository = ConceptRepository()
    draft = Concept("concept", "project")
    draft.revision = "1"
    for change_world in (False, True):
        connection = MagicMock()
        cursor = connection.cursor.return_value.__enter__.return_value
        previous = (draft.revision, None, None, None, None, None, None, None, None)
        if change_world:
            sources = {}
            for name in BLUEPRINT_FIELDS:
                sources[f"{name}_source_value"] = None
            sources["world_source_value"] = "A fixed city."
            cursor.fetchone.side_effect = [("project",), previous, (sources,), ("2",)]
            draft.world.value = "The city moves every night."
            draft.world.accepted = True
        else:
            cursor.fetchone.side_effect = [("project",), previous, ("2",)]
        repository.save(draft, "user", connection)
        reset = False
        for call in cursor.execute.call_args_list:
            if "UPDATE story_blueprints" in call.args[0]:
                reset = True
                assert "world_source_value = %s" in call.args[0]
                assert "world_value = %s" in call.args[0]
                assert call.args[1] == (draft.world.value, draft.world.value, "project")
        print("World changed:", change_world, "Approvals reset:", reset)
        assert reset == change_world

    # A previous Concept change is carried into a draft on its next opening.
    cursor = MagicMock()
    cursor.fetchone.return_value = ({"genre_source_value": "Fantasy"},)
    repository._sync_blueprint(cursor, "project", {"genre": "Mystery"})
    sql, parameters = cursor.execute.call_args.args
    print("Synchronized Blueprint genre:", parameters)
    assert "genre_value = %s" in sql and "genre_accepted = FALSE" in sql
    assert "world_value =" not in sql
    assert parameters == ("Mystery", "Mystery", "project")

    cursor.reset_mock()
    cursor.fetchone.return_value = ({"genre_source_value": "Mystery"},)
    repository._sync_blueprint(cursor, "project", {"genre": "Mystery"})
    cursor.execute.assert_called_once()

    # Revisit a complete Concept. Only the two inputs to the plot affect its source.
    for changed_field in CONCEPT_FIELDS:
        confirmed = {}
        sources = {}
        for name in CONCEPT_FIELDS:
            confirmed[name] = "Original"
            column = name
            if name == "story_idea":
                column = "synopsis"
            sources[f"{column}_source_value"] = "Original"

        confirmed[changed_field] = 'A "secret"\nA second line'
        if changed_field == "genre":
            confirmed[changed_field] = "Horror"
        cursor = MagicMock()
        cursor.fetchone.return_value = (sources,)
        repository._sync_blueprint(cursor, "project", confirmed)
        sql, parameters = cursor.execute.call_args.args
        print("Changed section:", changed_field, "Blueprint update:", sql)
        assert "plot_outline_value =" not in sql
        if changed_field in ("main_conflict", "story_direction"):
            assert "plot_outline_source_value = %s" in sql
            expected = (
                f"Main Conflict: {confirmed['main_conflict']}\n"
                f"Story Direction: {confirmed['story_direction']}"
            )
            assert isinstance(parameters[2], Json)
            assert parameters[2].adapted == expected
        else:
            assert "plot_outline_source_value =" not in sql
        if changed_field == "genre":
            assert parameters == ("Horror", "Horror", "project")
        if changed_field == "main_characters":
            assert parameters[0].adapted == confirmed[changed_field]
            assert parameters[1].adapted == ['A "secret"', "A second line"]

    # Persist a proposal separately from the approved value.
    connection = MagicMock()
    cursor = connection.cursor.return_value.__enter__.return_value
    draft.pending_changes = {"world": {"value": "A fixed city.", "source": "user"}}
    previous = ("2", None, None, draft.world.value, None, None, None, None, {})
    cursor.fetchone.side_effect = [("project",), previous, ("3",), ("3",)]
    repository.save(draft, "user", connection)
    sql, parameters = cursor.execute.call_args.args
    print("Stored proposal:", parameters[0].adapted)
    assert "SET pending_changes" in sql
    assert parameters[0].adapted == draft.pending_changes

    cursor.fetchone.side_effect = [("project",), ("4",)]
    try:
        repository.save(draft, "user", connection)
    except ValueError as error:
        print("Concurrent Concept edit refused:", error)
        assert "changed" in str(error)
    else:
        raise AssertionError("An outdated Concept was saved.")

    # These exercises use external services or write data to the test database.
    if "--integration-tests" not in sys.argv or "--local-tests" in sys.argv:
        print("Integration exercises skipped. Use --integration-tests with test credentials.")
        raise SystemExit(0)

    from ..domain.story_project import StoryProject
    from .story_project_repository import StoryProjectRepository

    # --------------------------------------------------------
    # CREATE REPOSITORIES
    # --------------------------------------------------------

    repository = ConceptRepository()
    project_repository = StoryProjectRepository()

    user_id = "manual_test_user"

    # --------------------------------------------------------
    # CREATE PROJECT
    # --------------------------------------------------------

    project = StoryProject(
        id=999031,
        title="Concept Repository Test",
    )

    project_repository.save(
        project,
        user_id,
    )

    # --------------------------------------------------------
    # CREATE CONCEPT
    # --------------------------------------------------------

    concept = Concept(
        id=999032,
        project_id=project.id,
    )

    concept.story_idea.value = "A fantasy story."
    concept.story_idea.source = "user"
    concept.story_idea.accepted = True

    concept.genre.value = "Fantasy"
    concept.genre.source = "user"
    concept.genre.accepted = True

    concept.world.value = "A medieval world."
    concept.world.source = "ai"
    concept.world.accepted = True

    concept.main_characters.value = "A young hero."
    concept.main_characters.source = "user"
    concept.main_characters.accepted = True

    concept.atmosphere.value = "Dark and mysterious."
    concept.atmosphere.source = "ai"
    concept.atmosphere.accepted = False

    concept.main_conflict.value = "A kingdom faces destruction."
    concept.main_conflict.source = "user"
    concept.main_conflict.accepted = True

    concept.story_direction.value = "A journey of redemption."
    concept.story_direction.source = "user"
    concept.story_direction.accepted = True

    concept.update_status()

    # --------------------------------------------------------
    # SAVE CONCEPT
    # --------------------------------------------------------

    print("\n--- SAVE CONCEPT ---")

    saved_concept = repository.save(
        concept,
        user_id,
    )

    assert saved_concept.id == concept.id

    print("Concept saved successfully.")

    # --------------------------------------------------------
    # GET BY PROJECT ID
    # --------------------------------------------------------

    print("\n--- GET BY PROJECT ID ---")

    loaded_concept = repository.get_by_project_id(
        project.id,
        user_id,
    )

    if loaded_concept is None:
        raise Exception("Concept was not found.")

    assert loaded_concept.id == concept.id
    assert loaded_concept.project_id == project.id
    assert loaded_concept.status == "In Progress"

    assert loaded_concept.story_idea.value == "A fantasy story."
    assert loaded_concept.story_idea.source == "user"
    assert loaded_concept.story_idea.accepted is True

    assert loaded_concept.genre.value == "Fantasy"
    assert loaded_concept.genre.source == "user"
    assert loaded_concept.genre.accepted is True

    assert loaded_concept.world.value == "A medieval world."
    assert loaded_concept.world.source == "ai"
    assert loaded_concept.world.accepted is True

    assert loaded_concept.main_characters.value == "A young hero."
    assert loaded_concept.main_characters.source == "user"
    assert loaded_concept.main_characters.accepted is True

    assert loaded_concept.atmosphere.value == "Dark and mysterious."
    assert loaded_concept.atmosphere.source == "ai"
    assert loaded_concept.atmosphere.accepted is False

    assert loaded_concept.main_conflict.value == "A kingdom faces destruction."
    assert loaded_concept.main_conflict.source == "user"
    assert loaded_concept.main_conflict.accepted is True

    assert loaded_concept.story_direction.value == "A journey of redemption."
    assert loaded_concept.story_direction.source == "user"
    assert loaded_concept.story_direction.accepted is True

    print("Concept and all sections restored correctly.")

    # --------------------------------------------------------
    # UPDATE CONCEPT
    # --------------------------------------------------------

    print("\n--- UPDATE CONCEPT ---")

    loaded_concept.atmosphere.value = "Hopeful and mysterious."
    loaded_concept.atmosphere.source = "user"
    loaded_concept.atmosphere.accepted = True

    loaded_concept.update_status()

    repository.save(
        loaded_concept,
        user_id,
    )

    updated_concept = repository.get_by_project_id(
        project.id,
        user_id,
    )

    assert updated_concept.atmosphere.value == "Hopeful and mysterious."
    assert updated_concept.atmosphere.source == "user"
    assert updated_concept.atmosphere.accepted is True
    assert updated_concept.status == "Ready"

    print("Concept updated successfully.")

    # --------------------------------------------------------
    # VERIFY FOREIGN USER ACCESS
    # --------------------------------------------------------

    print("\n--- FOREIGN USER ACCESS ---")

    foreign_concept = repository.get_by_project_id(
        project.id,
        "another_test_user",
    )

    if foreign_concept is not None:
        raise Exception("Foreign user accessed the concept.")

    print("Foreign user access correctly denied.")

    # --------------------------------------------------------
    # VERIFY FOREIGN USER SAVE
    # --------------------------------------------------------

    print("\n--- FOREIGN USER SAVE ---")

    try:
        repository.save(
            concept,
            "another_test_user",
        )

    except ValueError:
        print("Foreign user save correctly rejected.")

    else:
        raise AssertionError("Foreign user saved the concept.")

    # --------------------------------------------------------
    # VERIFY NONEXISTENT PROJECT
    # --------------------------------------------------------

    print("\n--- NONEXISTENT PROJECT ---")

    missing_concept = repository.get_by_project_id(
        999999,
        user_id,
    )

    if missing_concept is not None:
        raise Exception("Nonexistent project test failed.")

    print("Nonexistent project correctly returned None.")

    # --------------------------------------------------------
    # TEST SUMMARY
    # --------------------------------------------------------

    print("\n====================================")
    print("ALL CONCEPT REPOSITORY TESTS PASSED")
    print("====================================")
