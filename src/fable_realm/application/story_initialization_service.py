
# ============================================================
# IMPORTS
# ============================================================

from ..ai.initial_story_schema import InitialStorySchema

from uuid import uuid4
import logging

from ..domain.character import Character
from ..domain.location import Location
from ..domain.artifact import Artifact
from ..domain.relationship import Relationship
from ..domain.chapter import Chapter, chapter_title_without_number
from ..domain.scene import Scene, DialogueLine

# ============================================================
# GENERATED STORY VALIDATION ERROR
# ============================================================

class GeneratedStoryValidationError(ValueError):
    """Generated data is inconsistent. The story is still empty."""

    def __init__(self, message, *, reason="unspecified"):
        super().__init__(message)
        self.reason = reason


# ============================================================
# STORY INITIALIZATION SERVICE
# ============================================================

class StoryInitializationService:

    def initialize_story(self, story, initial_story, requirements=None):

        # ----------------------------------------------------
        # VALIDATE INPUT
        # ----------------------------------------------------

        if story is None:
            raise ValueError("Story cannot be None.")

        if not isinstance(initial_story, InitialStorySchema):
            raise TypeError("Initial story must be an InitialStorySchema.")

        if (
            story.chapters
            or story.characters
            or story.locations
            or story.artifacts
            or story.relationships
        ):
            raise ValueError("Story must be empty before initialization.")

        # Complete validation before adding anything to the reusable story.
        initial_story = self._normalize_generated_story(initial_story)
        ids = self._validate_and_map(initial_story, requirements)
        self._create_elements(story, initial_story, ids)
        self._create_chapters(story, initial_story, ids)
        return story

    def _normalize_generated_story(self, initial_story):
        """Repair unambiguous scene metadata without changing narrative content."""
        normalized = initial_story.model_copy(deep=True)
        known_characters = {character.name for character in normalized.characters}
        known_relationships = set()
        type_variants = {}
        global_pairs = set()
        for relation in normalized.relationships:
            first, second, kind = self._relationship_key(relation)
            known_relationships.add((first, second, kind))
            global_pairs.add(frozenset((first, second)))
            variant = (first, second, kind.strip().casefold())
            type_variants.setdefault(variant, set()).add(kind)

        # Inspect the entire opening before promoting a scene definition.
        # Agreeing occurrences may share one global entry.
        scene_definitions = {}
        for chapter in normalized.chapters:
            for scene in chapter.scenes:
                for relation in scene.relationships:
                    first, second, kind = self._relationship_key(relation)
                    pair = frozenset((first, second))
                    signature = (first, second, kind.strip().casefold(), relation.description.strip())
                    scene_definitions.setdefault(pair, set()).add(signature)

        for chapter in normalized.chapters:
            for scene in chapter.scenes:
                before = (list(scene.characters), list(scene.artifacts), list(scene.relationships))
                scene.characters = list(dict.fromkeys(scene.characters))
                scene.artifacts = list(dict.fromkeys(scene.artifacts))
                # Explicit dialogue provides evidence of a character's participation.
                for line in scene.dialogue:
                    if line.speaker in known_characters and line.speaker not in scene.characters:
                        scene.characters.append(line.speaker)
                relationships = []
                seen = set()
                for relationship in scene.relationships:
                    key = self._relationship_key(relationship)
                    if key not in known_relationships:
                        first, second, kind = key
                        variant = (first, second, kind.strip().casefold())
                        candidates = type_variants.get(variant, set())
                        pair = frozenset((first, second))
                        if len(candidates) == 1:
                            relationship.relationship_type = next(iter(candidates))
                            key = self._relationship_key(relationship)
                        elif (
                            first != second
                            and first in known_characters
                            and second in known_characters
                            and first in scene.characters
                            and second in scene.characters
                            and kind.strip()
                            and relationship.description.strip()
                            and pair not in global_pairs
                            and len(scene_definitions[pair]) == 1
                        ):
                            normalized.relationships.append(relationship.model_copy())
                            known_relationships.add(key)
                            type_variants[variant] = {kind}
                            global_pairs.add(pair)
                    if key in seen:
                        continue
                    seen.add(key)
                    relationships.append(relationship)
                scene.relationships = relationships
                if before != (scene.characters, scene.artifacts, scene.relationships):
                    logging.info("Normalized scene metadata in chapter %s.", chapter.number)
        return normalized

    @staticmethod
    def _relationship_key(relationship):
        return (relationship.character_name, relationship.related_character_name,
                relationship.relationship_type)

    def _validate_and_map(self, initial_story, requirements=None):
        # Reject empty AI output before the caller creates images or consumes the Blueprint.
        if not initial_story.chapters:
            raise GeneratedStoryValidationError(
                "Provide at least one chapter with a scene.",
                reason="missing_chapters",
            )

        if requirements is not None and len(initial_story.chapters) < requirements.chapters:
            raise GeneratedStoryValidationError(
                f"Provide at least {requirements.chapters} chapters.",
                reason="chapter_minimum",
            )

        # CREATE ID MAPPINGS
        # ----------------------------------------------------

        # Validate generated data before mutating the story so a retry can reuse it.
        character_ids = {}
        location_ids = {}
        artifact_ids = {}
        relationship_ids = {}

        for character in initial_story.characters:
            if not character.name.strip():
                raise GeneratedStoryValidationError(
                    "Provide a non-empty character name.",
                    reason="character_name",
                )
            if character.name in character_ids:
                raise GeneratedStoryValidationError(
                    f"Duplicate character name: {character.name}",
                    reason="duplicate_character",
                )

            character_ids[character.name] = str(uuid4())

        for location in initial_story.locations:
            if not location.name.strip():
                raise GeneratedStoryValidationError(
                    "Provide a non-empty location name.",
                    reason="location_name",
                )
            if location.name in location_ids:
                raise GeneratedStoryValidationError(
                    f"Duplicate location name: {location.name}",
                    reason="duplicate_location",
                )

            location_ids[location.name] = str(uuid4())

        for artifact in initial_story.artifacts:
            if not artifact.name.strip():
                raise GeneratedStoryValidationError(
                    "Provide a non-empty artifact name.",
                    reason="artifact_name",
                )
            if artifact.name in artifact_ids:
                raise GeneratedStoryValidationError(
                    f"Duplicate artifact name: {artifact.name}",
                    reason="duplicate_artifact",
                )

            artifact_ids[artifact.name] = str(uuid4())

        for relationship in initial_story.relationships:
            relationship_key = (
                relationship.character_name,
                relationship.related_character_name,
                relationship.relationship_type,
            )

            if relationship_key in relationship_ids:
                raise GeneratedStoryValidationError(
                    "Duplicate relationship definition.",
                    reason="duplicate_relationship",
                )

            relationship_ids[relationship_key] = str(uuid4())

        # ----------------------------------------------------
        # VALIDATE REFERENCES
        # ----------------------------------------------------

        for relationship in initial_story.relationships:

            if relationship.character_name not in character_ids:
                raise GeneratedStoryValidationError(
                    f"Unknown character: {relationship.character_name}",
                    reason="unknown_relationship_character",
                )

            if relationship.related_character_name not in character_ids:
                raise GeneratedStoryValidationError(
                    f"Unknown character: {relationship.related_character_name}",
                    reason="unknown_relationship_character",
                )

            if relationship.character_name == relationship.related_character_name:
                raise GeneratedStoryValidationError(
                    "A character cannot have a relationship with itself.",
                    reason="self_relationship",
                )

        chapter_numbers = []
        dialogue_shortfalls = []

        for chapter in initial_story.chapters:

            if chapter.number < 1 or not chapter.title.strip():
                raise GeneratedStoryValidationError(
                    "Give each chapter a positive number and a title.",
                    reason="invalid_chapter",
                )
            if not chapter.scenes:
                raise GeneratedStoryValidationError(
                    f"Chapter {chapter.number} needs a scene.",
                    reason="missing_scenes",
                )

            if chapter.number in chapter_numbers:
                raise GeneratedStoryValidationError(
                    f"Duplicate chapter number: {chapter.number}",
                    reason="duplicate_chapter",
                )

            chapter_numbers.append(chapter.number)

            if requirements is not None and len(chapter.scenes) < requirements.scenes_per_chapter:
                raise GeneratedStoryValidationError(
                    f"Chapter {chapter.number} needs at least {requirements.scenes_per_chapter} scenes.",
                    reason="scene_minimum",
                )

            for scene_index, scene in enumerate(chapter.scenes, start=1):
                if requirements is not None and len(scene.characters) >= 2:
                    current_lines = len(scene.dialogue)
                    if current_lines < requirements.dialogue_lines:
                        dialogue_shortfalls.append(
                            f"chapter {chapter.number}, scene {scene_index}: "
                            f"found {current_lines}, add {requirements.dialogue_lines - current_lines}"
                        )

                if not scene.title.strip() or not scene.narrative.strip():
                    raise GeneratedStoryValidationError(
                        f"Chapter {chapter.number} needs a scene title and narrative.",
                        reason="missing_scene_content",
                    )
                if len(set(scene.characters)) != len(scene.characters):
                    raise GeneratedStoryValidationError(
                        f"Repeated character in scene {scene.title}.",
                        reason="duplicate_scene_character",
                    )
                if len(set(scene.artifacts)) != len(scene.artifacts):
                    raise GeneratedStoryValidationError(
                        f"Repeated artifact in scene {scene.title}.",
                        reason="duplicate_scene_artifact",
                    )
                scene_relationships = set()
                if scene.location not in location_ids:
                    raise GeneratedStoryValidationError(
                        f"Unknown location: {scene.location}",
                        reason="unknown_scene_location",
                    )

                for character_name in scene.characters:
                    if character_name not in character_ids:
                        raise GeneratedStoryValidationError(
                            f"Unknown character in chapter {chapter.number}, scene {scene_index}: {character_name!r}. "
                            "Use a defined character name, or define the character if the scene requires them.",
                            reason="unknown_scene_character",
                        )

                for artifact_name in scene.artifacts:
                    if artifact_name not in artifact_ids:
                        raise GeneratedStoryValidationError(
                            f"Unknown artifact: {artifact_name}",
                            reason="unknown_scene_artifact",
                        )

                for relationship in scene.relationships:

                    relationship_key = (
                        relationship.character_name,
                        relationship.related_character_name,
                        relationship.relationship_type,
                    )

                    if relationship_key in scene_relationships:
                        raise GeneratedStoryValidationError(
                            f"Repeated relationship in scene {scene.title}.",
                            reason="duplicate_scene_relationship",
                        )
                    scene_relationships.add(relationship_key)
                    if relationship_key not in relationship_ids:
                        raise GeneratedStoryValidationError(
                            f"Unknown scene relationship in chapter {chapter.number}, scene {scene_index}: "
                            f"{relationship_key!r}. Use an exact top-level relationship entry with both "
                            "participants present. Define the relationship globally if the scene establishes it.",
                            reason="unknown_scene_relationship",
                        )

                    if (
                        relationship.character_name not in scene.characters
                        or relationship.related_character_name not in scene.characters
                    ):
                        raise GeneratedStoryValidationError(
                            f"Relationship {relationship_key!r} in chapter {chapter.number}, scene "
                            f"{scene_index} names a character absent from that scene. Keep the "
                            "relationship and correct its participants or scene placement.",
                            reason="absent_relationship_character",
                        )

                for dialogue_line in scene.dialogue:
                    if not dialogue_line.text.strip():
                        raise GeneratedStoryValidationError(
                            f"Empty dialogue in scene {scene.title}.",
                            reason="empty_dialogue",
                        )
                    if dialogue_line.speaker not in character_ids:
                        raise GeneratedStoryValidationError(
                            f"Unknown dialogue speaker: {dialogue_line.speaker}",
                            reason="unknown_speaker",
                        )
                    if dialogue_line.speaker not in scene.characters:
                        raise GeneratedStoryValidationError(
                            f"Include speaker {dialogue_line.speaker} in characters of scene {scene.title}.",
                            reason="absent_speaker",
                        )

        if dialogue_shortfalls:
            raise GeneratedStoryValidationError(
                f"Every scene with two or more characters needs at least "
                f"{requirements.dialogue_lines} dialogue entries. "
                + "; ".join(dialogue_shortfalls),
                reason="dialogue_minimum",
            )

        return character_ids, location_ids, artifact_ids, relationship_ids

    def _create_elements(self, story, initial_story, ids):
        character_ids, location_ids, artifact_ids, relationship_ids = ids

        # CREATE CHARACTERS
        # ----------------------------------------------------

        for character_data in initial_story.characters:

            character = Character(
                id=character_ids[character_data.name],
                name=character_data.name,
                description=character_data.description,
                role=character_data.role,
            )

            if not story.add_character(character):
                raise ValueError("Could not add character to story.")

        # ----------------------------------------------------
        # CREATE LOCATIONS
        # ----------------------------------------------------

        for location_data in initial_story.locations:

            location = Location(
                id=location_ids[location_data.name],
                name=location_data.name,
                description=location_data.description,
            )

            if not story.add_location(location):
                raise ValueError("Could not add location to story.")

        # ----------------------------------------------------
        # CREATE ARTIFACTS
        # ----------------------------------------------------

        for artifact_data in initial_story.artifacts:

            artifact = Artifact(
                id=artifact_ids[artifact_data.name],
                name=artifact_data.name,
                description=artifact_data.description,
            )

            if not story.add_artifact(artifact):
                raise ValueError("Could not add artifact to story.")

        # ----------------------------------------------------
        # CREATE RELATIONSHIPS
        # ----------------------------------------------------

        for relationship_data in initial_story.relationships:

            relationship_key = (
                relationship_data.character_name,
                relationship_data.related_character_name,
                relationship_data.relationship_type,
            )

            relationship = Relationship(
                id=relationship_ids[relationship_key],
                character_id=character_ids[relationship_data.character_name],
                related_character_id=character_ids[relationship_data.related_character_name],
                relationship_type=relationship_data.relationship_type,
                description=relationship_data.description,
            )

            if not story.add_relationship(relationship):
                raise ValueError("Could not add relationship to story.")

        # ----------------------------------------------------
    def _create_chapters(self, story, initial_story, ids):
        character_ids, location_ids, artifact_ids, relationship_ids = ids

        # CREATE CHAPTERS AND SCENES
        # ----------------------------------------------------

        for chapter_data in initial_story.chapters:

            chapter = Chapter(
                id=str(uuid4()),
                number=chapter_data.number,
                title=chapter_title_without_number(chapter_data.title),
            )

            for scene_data in chapter_data.scenes:

                dialogue = []

                for dialogue_data in scene_data.dialogue:

                    dialogue_line = DialogueLine(
                        id=str(uuid4()),
                        speaker_character_id=character_ids[dialogue_data.speaker],
                        text=dialogue_data.text,
                    )

                    dialogue.append(dialogue_line)

                scene_character_ids = []

                for character_name in scene_data.characters:
                    scene_character_ids.append(character_ids[character_name])

                scene_artifact_ids = []

                for artifact_name in scene_data.artifacts:
                    scene_artifact_ids.append(artifact_ids[artifact_name])

                scene_relationship_ids = []

                for relationship in scene_data.relationships:

                    relationship_key = (
                        relationship.character_name,
                        relationship.related_character_name,
                        relationship.relationship_type,
                    )

                    scene_relationship_ids.append(
                        relationship_ids[relationship_key]
                    )

                scene = Scene(
                    id=str(uuid4()),
                    title=scene_data.title,
                    content=scene_data.narrative,
                    dialogue=dialogue,
                    character_ids=scene_character_ids,
                    location_id=location_ids[scene_data.location],
                    artifact_ids=scene_artifact_ids,
                    relationship_ids=scene_relationship_ids,
                )

                if not chapter.add_scene(scene):
                    raise ValueError("Could not add scene to chapter.")

            if not story.add_chapter(chapter):
                raise ValueError("Could not add chapter to story.")


# ============================================================
# MANUAL TESTS
# ============================================================

if __name__ == "__main__":

    from ..domain.story import Story
    from ..domain.story_settings import StorySettings
    from ..domain.world import World

    from ..ai.initial_story_schema import (
        CharacterSchema,
        LocationSchema,
        ArtifactSchema,
        RelationshipSchema,
        DialogueLineSchema,
        SceneSchema,
        ChapterSchema,
    )

    # --------------------------------------------------------
    # CREATE INITIAL STORY DATA
    # --------------------------------------------------------

    initial_story = InitialStorySchema(
        characters=[
            CharacterSchema(
                name="Elias",
                description="A young engineer.",
                role="protagonist",
            ),
            CharacterSchema(
                name="Marcus",
                description="An experienced astronaut.",
                role="supporting",
            ),
        ],
        locations=[
            LocationSchema(
                name="Mars Research Station",
                description="A remote research station on Mars.",
            ),
        ],
        artifacts=[
            ArtifactSchema(
                name="Ancient Device",
                description="A mysterious alien object.",
            ),
        ],
        relationships=[
            RelationshipSchema(
                character_name="Elias",
                related_character_name="Marcus",
                relationship_type="Friendship",
                description="They have known each other since childhood.",
            ),
        ],
        chapters=[
            ChapterSchema(
                number=1,
                title="The Signal",
                scenes=[
                    SceneSchema(
                        title="The Arrival",
                        narrative="The spacecraft landed on Mars.",
                        dialogue=[
                            DialogueLineSchema(
                                speaker="Elias",
                                text="We finally made it.",
                            ),
                            DialogueLineSchema(
                                speaker="Marcus",
                                text="Something doesn't feel right.",
                            ),
                        ],
                        characters=["Elias", "Marcus"],
                        location="Mars Research Station",
                        artifacts=["Ancient Device"],
                        relationships=[
                            RelationshipSchema(
                                character_name="Elias",
                                related_character_name="Marcus",
                                relationship_type="Friendship",
                                description="They have known each other since childhood.",
                            ),
                        ],
                    ),
                ],
            ),
        ],
    )

    # --------------------------------------------------------
    # CREATE EMPTY STORY
    # --------------------------------------------------------

    settings = StorySettings(
        genre="Sci-Fi",
        tone="Balanced",
        length="Medium",
        creativity=0.5,
    )

    world = World(
        id=1,
        name="Mars Colony",
        description="A remote human colony on Mars.",
    )

    story = Story(
        id=1,
        title="The Last Signal",
        settings=settings,
        world=world,
    )

    # --------------------------------------------------------
    # INITIALIZE STORY
    # --------------------------------------------------------

    service = StoryInitializationService()

    initialized_story = service.initialize_story(
        story=story,
        initial_story=initial_story,
    )

    # --------------------------------------------------------
    # TEST CHARACTERS
    # --------------------------------------------------------

    print("\n--- CHARACTERS ---")

    character_1, character_2 = initialized_story.characters

    assert len(initialized_story.characters) == 2
    assert character_1.name == "Elias"
    assert character_2.name == "Marcus"

    print(initialized_story.characters[0].name)
    print(initialized_story.characters[1].name)

    # --------------------------------------------------------
    # TEST LOCATIONS AND ARTIFACTS
    # --------------------------------------------------------

    print("\n--- LOCATIONS AND ARTIFACTS ---")

    assert len(initialized_story.locations) == 1
    assert len(initialized_story.artifacts) == 1
    assert initialized_story.locations[0].name == "Mars Research Station"
    assert initialized_story.artifacts[0].name == "Ancient Device"

    print(initialized_story.locations[0].name)
    print(initialized_story.artifacts[0].name)

    # --------------------------------------------------------
    # TEST RELATIONSHIPS
    # --------------------------------------------------------

    print("\n--- RELATIONSHIPS ---")

    assert len(initialized_story.relationships) == 1

    relationship = initialized_story.relationships[0]

    assert relationship.character_id == character_1.id
    assert relationship.related_character_id == character_2.id

    print(relationship.relationship_type)
    print(relationship.character_id)
    print(relationship.related_character_id)

    # --------------------------------------------------------
    # TEST CHAPTERS AND SCENES
    # --------------------------------------------------------

    print("\n--- CHAPTERS AND SCENES ---")

    assert len(initialized_story.chapters) == 1

    chapter = initialized_story.chapters[0]

    assert chapter.title == "The Signal"
    assert len(chapter.scenes) == 1

    scene = chapter.scenes[0]

    assert scene.title == "The Arrival"
    assert scene.content == "The spacecraft landed on Mars."

    print(chapter.title)
    print(scene.title)
    print(scene.content)

    # --------------------------------------------------------
    # TEST SCENE REFERENCES
    # --------------------------------------------------------

    print("\n--- SCENE REFERENCES ---")

    assert scene.character_ids == [character_1.id, character_2.id]
    assert scene.location_id == initialized_story.locations[0].id
    assert scene.artifact_ids == [initialized_story.artifacts[0].id]
    assert scene.relationship_ids == [relationship.id]

    print(scene.character_ids)
    print(scene.location_id)
    print(scene.artifact_ids)

    # --------------------------------------------------------
    # TEST DIALOGUE
    # --------------------------------------------------------

    print("\n--- DIALOGUE ---")

    assert len(scene.dialogue) == 2

    assert scene.dialogue[0].speaker_character_id == character_1.id
    assert scene.dialogue[0].text == "We finally made it."

    assert scene.dialogue[1].speaker_character_id == character_2.id

    print(scene.dialogue[0].speaker_character_id)
    print(scene.dialogue[0].text)

    print(scene.dialogue[1].speaker_character_id)
    print(scene.dialogue[1].text)

    # --------------------------------------------------------
    # TEST INVALID REFERENCE
    # --------------------------------------------------------

    print("\n--- INVALID REFERENCE ---")

    invalid_story = InitialStorySchema(
        characters=[
            CharacterSchema(
                name="Elias",
                description="A young engineer.",
                role="protagonist",
            ),
        ],
        locations=[],
        artifacts=[],
        relationships=[],
        chapters=[
            ChapterSchema(
                number=1,
                title="The Signal",
                scenes=[
                    SceneSchema(
                        title="The Arrival",
                        narrative="The spacecraft landed on Mars.",
                        dialogue=[],
                        characters=["Elias"],
                        location="Unknown Location",
                        artifacts=[],
                    ),
                ],
            ),
        ],
    )

    empty_story = Story(
        id=2,
        title="Invalid Story",
        settings=settings,
        world=world,
    )

    try:
        service.initialize_story(empty_story, invalid_story)
    except GeneratedStoryValidationError as error:
        assert "Unknown location" in str(error)
    else:
        raise AssertionError("Unknown location accepted.")

    assert empty_story.characters == []
    assert empty_story.chapters == []

    # Fix the location first so validation reaches the dialogue speaker.
    scene = invalid_story.chapters[0].scenes[0]
    location = LocationSchema(name=scene.location, description="A landing site.")
    invalid_story.locations.append(location)
    scene.dialogue = [DialogueLineSchema(speaker="Unknown", text="Hello")]

    try:
        service.initialize_story(empty_story, invalid_story)
    except GeneratedStoryValidationError as error:
        assert "Unknown dialogue speaker" in str(error)
    else:
        raise AssertionError("Unknown speaker accepted.")

    assert empty_story.characters == []
    assert empty_story.locations == []
    assert empty_story.chapters == []

    print("INVALID REFERENCE TEST PASSED")

    # --------------------------------------------------------
    # TEST GENERATED STRUCTURE BEFORE MUTATION
    # --------------------------------------------------------
    missing_speaker = invalid_story.model_copy(deep=True)
    missing_speaker.chapters[0].scenes[0].characters = []
    missing_speaker.chapters[0].scenes[0].dialogue[0].speaker = "Elias"
    no_scenes = invalid_story.model_copy(deep=True)
    no_scenes.chapters[0].scenes = []
    no_chapters = invalid_story.model_copy(deep=True)
    no_chapters.chapters = []
    duplicate = initial_story.model_copy(deep=True)
    duplicate.chapters[0].scenes[0].characters.append("Elias")
    blank = initial_story.model_copy(deep=True)
    blank.chapters[0].scenes[0].narrative = " "
    negative = initial_story.model_copy(deep=True)
    negative.chapters[0].number = -1
    for invalid in (no_chapters, no_scenes, blank, negative):
        try:
            service.initialize_story(empty_story, invalid)
        except GeneratedStoryValidationError as error:
            print(error)
        else:
            raise AssertionError("Invalid generated structure accepted.")
        assert empty_story.chapters == []
        assert empty_story.characters == []

    # --------------------------------------------------------
    # CHECK AUTHOR MINIMUMS BEFORE GENERATING ILLUSTRATIONS
    # --------------------------------------------------------
    from ..domain.story_settings import OpeningRequirements

    for requirements in (
        OpeningRequirements(chapters=len(initial_story.chapters) + 1),
        OpeningRequirements(scenes_per_chapter=len(initial_story.chapters[0].scenes) + 1),
        OpeningRequirements(dialogue_lines=3),
    ):
        try:
            service.initialize_story(empty_story, initial_story, requirements)
        except GeneratedStoryValidationError as error:
            print("Opening rejected:", error)
            assert "at least" in str(error)
            assert not empty_story.chapters
        else:
            raise AssertionError("The opening was too short.")

    # --------------------------------------------------------
    # TEST SUMMARY
    # --------------------------------------------------------

    # --------------------------------------------------------
    # NORMALIZATION REGRESSION TESTS
    # --------------------------------------------------------
    repaired = initial_story.model_copy(deep=True)
    source_scene = repaired.chapters[0].scenes[0]
    source_scene.characters = ["Elias", "Elias"]
    source_scene.artifacts.append("Ancient Device")
    source_scene.relationships.append(source_scene.relationships[0])
    result = service._normalize_generated_story(repaired)
    fixed = result.chapters[0].scenes[0]
    assert fixed.characters == ["Elias", "Marcus"]
    assert fixed.artifacts == ["Ancient Device"]
    assert len(fixed.relationships) == 1
    assert source_scene.characters == ["Elias", "Elias"]
    assert fixed.dialogue == source_scene.dialogue
    assert fixed.narrative == source_scene.narrative
    assert service._normalize_generated_story(result) == result

    absent = initial_story.model_copy(deep=True)
    absent_scene = absent.chapters[0].scenes[0]
    absent_scene.characters = ["Elias"]
    absent_scene.dialogue = absent_scene.dialogue[:1]
    try:
        service.initialize_story(empty_story, absent)
    except GeneratedStoryValidationError as error:
        assert error.reason == "absent_relationship_character"
    else:
        raise AssertionError("Relationship with an absent participant accepted.")

    novel = initial_story.model_copy(deep=True)
    novel.relationships.clear()
    scene_tag = novel.chapters[0].scenes[0].relationships[0]
    target = Story(id=3, title="Promoted relationship", settings=settings, world=world)
    service.initialize_story(target, novel)
    assert len(target.relationships) == 1
    assert target.chapters[0].scenes[0].relationship_ids == [target.relationships[0].id]
    assert novel.relationships == []

    variant = initial_story.model_copy(deep=True)
    variant.chapters[0].scenes[0].relationships[0].relationship_type = " friendship "
    normalized = service._normalize_generated_story(variant)
    assert normalized.chapters[0].scenes[0].relationships[0].relationship_type == scene_tag.relationship_type
    assert len(normalized.relationships) == 1
    assert service._normalize_generated_story(normalized) == normalized

    unknown = initial_story.model_copy(deep=True)
    unknown.chapters[0].scenes[0].relationships[0].relationship_type = "Unknown"
    try:
        service.initialize_story(empty_story, unknown)
    except GeneratedStoryValidationError as error:
        assert "Unknown scene relationship" in str(error)
    else:
        raise AssertionError("Unknown relationship accepted.")
    assert not empty_story.chapters
    assert not empty_story.characters
    print("NORMALIZATION TESTS PASSED")

    print("\n--- ALL TESTS PASSED ---")
