
from pydantic import BaseModel, Field
from typing import Literal
from .coauthor_interjections import InterjectionCue

# ============================================================
# CONCEPT SECTION UPDATE SCHEMA
# ============================================================

class ConceptSectionUpdateSchema(BaseModel):

    value: str = Field(
        description="Information collected or proposed for this section."
    )

    source: Literal["user", "ai"] = Field(
        description="Whether the information came from the user or is an AI proposal."
    )

    change_origin: Literal["requested", "adjustment"] | None = Field(
        default=None,
        description="For edits, requested means the author targeted this section, even if AI wrote "
                    "the wording. Use adjustment for downstream consistency edits. Null for collection."
    )

    accepted: bool = Field(
        default=False,
        description=(
            "True only when the user explicitly confirms "
            "an existing AI proposal. Otherwise False."
        ),
    )

# ============================================================
# CONCEPT RESPONSE SCHEMA
# ============================================================

class ConceptBlueprintUpdatesSchema(BaseModel):
    title: str | None = None
    synopsis: str | None = None
    genre: str | None = None
    world: str | None = None
    main_characters: list[str] | None = None
    atmosphere: str | None = None
    main_conflict: str | None = None
    plot_outline: list[str] | None = None
    story_direction: str | None = None


class ConceptConflictCheckSchema(BaseModel):
    synopsis: str
    plot_outline: list[str]


class ConceptCharacterRenameSchema(BaseModel):
    old_name: str
    new_name: str


class ConceptImpactSchema(BaseModel):
    section: str = Field(description="Exact key such as concept.world or blueprint.plot_outline")
    level: Literal["I", "II", "III"]
    depends_on: list[str] = Field(
        default_factory=list,
        description="Exact Concept or Blueprint section keys whose proposed changes directly cause this impact. "
                    "List all supported direct causes; leave empty when the link cannot be established.",
    )
    reason: str = Field(description="Name the new fact, the established context and the specific consequence or missing link.")
    dimension: Literal["origin", "universe", "technology", "magic", "era", "tone", "causality", "continuity"] | None = None
    open_question: str | None = Field(
        default=None,
        description="For a level I continuity advisory, ask about the missing connection. Omit a resolved advisory. Leave empty for change scope."
    )
    is_conflict: bool = Field(
        default=False,
        description="True only for a specific contradiction with an established story fact."
    )
    is_change_scope: bool = Field(
        default=False,
        description="True for the impact of an actual edit on established story facts, even if the proposal keeps them consistent.",
    )


class ResolutionDraftSchema(BaseModel):
    story_idea: str | None
    genre: str | None
    world: str | None
    main_characters: str | None
    atmosphere: str | None
    main_conflict: str | None
    story_direction: str | None
    blueprint_updates: ConceptBlueprintUpdatesSchema | None
    impacts: list[ConceptImpactSchema]
    question: str | None


class ResolutionCheckSchema(BaseModel):
    consistent: bool
    preserves_intent: bool
    explanation: str


class ConceptDeliveryCue(InterjectionCue):
    emotional: Literal["ordinary", "serious", "sensitive"] = "ordinary"


class ConceptResponseSchema(BaseModel):
    delivery: ConceptDeliveryCue | None = None
    focused_sections: list[Literal[
        "story_idea", "genre", "world", "main_characters", "atmosphere",
        "main_conflict", "story_direction"
    ]] = Field(default_factory=list, description="Concept fields the author is being asked about now.")
    impacts: list[ConceptImpactSchema] = Field(default_factory=list)
    discussion_only: bool = Field(
        default=False,
        description="The latest request is discussion, critique, comparison or recap without a requested edit or decision.",
    )
    review_action: Literal["inspect", "auto", "review", "apply", "revise", "skip", "back"] | None = None


    response: str = Field(
        description=(
            "TARS speaking directly to the author. On routine collection with gaps, "
            "ask ONE story-specific question containing a concrete detail from this turn. "
            "Test: if the question fits an unrelated story unchanged, rewrite it. "
            "No filing report, praise, outline inventory or menu. Answer direct requests first."
        )
    )

    pending_change_decision: Literal["confirm", "discard"] | None = Field(
        default=None,
        description=(
            "Decision about all saved pending revisions, inferred from the latest "
            "user message and conversation. Set only for an unambiguous decision "
            "with no requested edits or conditions."
        ),
    )

    story_idea: ConceptSectionUpdateSchema | None = None
    genre: ConceptSectionUpdateSchema | None = None
    world: ConceptSectionUpdateSchema | None = None
    main_characters: ConceptSectionUpdateSchema | None = None
    atmosphere: ConceptSectionUpdateSchema | None = None
    main_conflict: ConceptSectionUpdateSchema | None = None
    story_direction: ConceptSectionUpdateSchema | None = None

    character_rename: ConceptCharacterRenameSchema | None = Field(
        default=None,
        description="Old and new names for an explicit, unambiguous rename of one character."
    )

    blueprint_updates: ConceptBlueprintUpdatesSchema | None = Field(
        default=None,
        description="Full replacement text for affected sections of the existing Blueprint."
    )

    needs_clarification: bool = Field(
        default=False,
        description="A creative decision is required before this proposal can be prepared."
    )
    clarification_options: list[str] = Field(
        default_factory=list,
        description="Up to three short choices for the clarification question, phrased as author instructions.",
    )

    missing_sections: list[str] = Field(
        default_factory=list,
        description="Concept sections for which information is still missing."
    )

# ============================================================
# MANUAL TESTS
# ============================================================

if __name__ == "__main__":

    # --------------------------------------------------------
    # TEST 1: CREATE SECTION UPDATE
    # --------------------------------------------------------

    print("\n--- TEST 1: CREATE SECTION UPDATE ---")

    user_section = ConceptSectionUpdateSchema(
        value="A fantasy story about an exiled prince.",
        source="user",
    )

    ai_section = ConceptSectionUpdateSchema(
        value="A kingdom divided by an ancient conflict.",
        source="ai",
    )

    assert user_section.value == "A fantasy story about an exiled prince."
    assert user_section.source == "user"

    assert ai_section.value == "A kingdom divided by an ancient conflict."
    assert ai_section.source == "ai"

    print("User and AI section updates correctly created.")

    # --------------------------------------------------------
    # TEST 2: CREATE CONCEPT RESPONSE
    # --------------------------------------------------------

    print("\n--- TEST 2: CREATE CONCEPT RESPONSE ---")

    response = ConceptResponseSchema(
        response="Let's develop the world of your story.",
        story_idea=user_section,
        genre=ConceptSectionUpdateSchema(
            value="Fantasy",
            source="user",
        ),
        world=ai_section,
        missing_sections=[
            "main_characters",
            "atmosphere",
            "main_conflict",
            "story_direction",
        ],
    )

    assert response.response == "Let's develop the world of your story."
    assert response.story_idea.source == "user"
    assert response.genre.value == "Fantasy"
    assert response.world.source == "ai"

    assert response.main_characters is None
    assert response.atmosphere is None
    assert response.main_conflict is None
    assert response.story_direction is None

    assert len(response.missing_sections) == 4

    print("Concept response correctly created.")

    # --------------------------------------------------------
    # TEST 3: OPTIONAL SECTIONS
    # --------------------------------------------------------

    print("\n--- TEST 3: OPTIONAL SECTIONS ---")

    minimal_response = ConceptResponseSchema(
        response="Tell me more about your story."
    )

    assert minimal_response.story_idea is None
    assert minimal_response.genre is None
    assert minimal_response.world is None
    assert minimal_response.main_characters is None
    assert minimal_response.atmosphere is None
    assert minimal_response.main_conflict is None
    assert minimal_response.story_direction is None
    assert minimal_response.missing_sections == []

    print("Optional sections correctly default to None.")

    # --------------------------------------------------------
    # TEST 4: INVALID SOURCE
    # --------------------------------------------------------

    print("\n--- TEST 4: INVALID SOURCE ---")

    try:
        ConceptSectionUpdateSchema(
            value="A fantasy world.",
            source="system",
        )

    except ValueError:
        print("Invalid source correctly rejected.")

    else:
        raise AssertionError("Invalid source was accepted.")

    # --------------------------------------------------------
    # TEST 5: INDEPENDENT LISTS
    # --------------------------------------------------------

    print("\n--- TEST 5: INDEPENDENT LISTS ---")

    first_response = ConceptResponseSchema(
        response="First response."
    )

    second_response = ConceptResponseSchema(
        response="Second response."
    )

    impact = ConceptImpactSchema(section="concept.world", level="III", reason="Gravity changes.")
    first_response.impacts.append(impact)
    print("Structural impact", first_response.impacts)
    assert second_response.impacts == []

    first_response.missing_sections.append("genre")

    assert first_response.missing_sections == ["genre"]
    assert second_response.missing_sections == []

    print("Each response has its own independent list.")

    # --------------------------------------------------------
    # TEST SUMMARY
    # --------------------------------------------------------

    print("\n====================================")
    print("ALL CONCEPT RESPONSE SCHEMA TESTS PASSED")
    print("====================================")
