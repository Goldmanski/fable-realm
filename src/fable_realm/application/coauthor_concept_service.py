
# ============================================================
# IMPORTS
# ============================================================

from ..ai.coauthor_concept_schema import (
    ConceptBlueprintUpdatesSchema, ConceptConflictCheckSchema, ConceptResponseSchema,
)
from ..domain.blueprint_section import BLUEPRINT_SECTIONS, format_value

# ============================================================
# CONCEPT AI SERVICE
# ============================================================

class ConceptAIService:

    # --------------------------------------------------------
    # INITIALIZATION
    # --------------------------------------------------------

    def __init__(
        self,
        ai_service,
        ai_usage_service,
    ):
        self.ai_service = ai_service
        self.ai_usage_service = ai_usage_service

    # --------------------------------------------------------
    # BUILD CONCEPT CONTEXT
    # --------------------------------------------------------

    def _build_concept_context(self, concept):

        sections = [
            ("Story Idea", concept.story_idea),
            ("Genre", concept.genre),
            ("World", concept.world),
            ("Main Characters", concept.main_characters),
            ("Atmosphere", concept.atmosphere),
            ("Main Conflict", concept.main_conflict),
            ("Story Direction", concept.story_direction),
        ]

        context = []

        for name, section in sections:

            if section.value:
                context.append(
                    f"{name}: {section.value} "
                    f"(Source: {section.source}, "
                    f"Accepted: {section.accepted})"
                )
            else:
                context.append(f"{name}: Not collected")

            section_name = name.lower().replace(" ", "_")
            proposal = concept.pending_changes.get(section_name)
            if proposal:
                context.append(f"{name} pending confirmation: {proposal['value']}")

        return "\n".join(context)

    # --------------------------------------------------------
    # GENERATE CONCEPT RESPONSE
    # --------------------------------------------------------

    def generate_response(
        self,
        concept,
        conversation_history,
        user_message,
        model,
        user_id,
        blueprint=None,
        proposal=None,
    ):

        if concept is None:
            raise ValueError("Concept cannot be None.")

        if user_message is not None and not user_message.strip():
            raise ValueError("User message cannot be empty.")

        if not model or not model.strip():
            raise ValueError("Model cannot be empty.")

        system_message = (
            "You are a creative writing assistant helping the user "
            "develop a story concept through conversation.\n\n"

            "Your task is to collect information about seven areas:\n"
            "1. Story Idea\n"
            "2. Genre\n"
            "3. World\n"
            "4. Main Characters\n"
            "5. Atmosphere\n"
            "6. Main Conflict\n"
            "7. Story Direction\n\n"

            "Follow these rules:\n"
            "- Preserve the user's creative intent.\n"
            "- Do not ask again about information already collected.\n"
            "- Ask questions about missing information.\n"
            "- Do not introduce unrelated ideas.\n"
            "- Clearly distinguish user information from AI proposals.\n"
            "- Use source='user' when the user provides new information "
            "or changes existing information.\n"
            "- Use source='ai' when the information originated as an "
            "AI proposal and the user confirms it without changes.\n"
            "- Never treat an AI proposal as accepted automatically.\n"
            "- Set accepted=True only when the user explicitly and "
            "unambiguously confirms an existing AI proposal.\n"
            "- When confirming an AI proposal, return its existing value "
            "and source='ai', with accepted=True.\n"
            "- The accepted flag above is for initial Concept drafts. For a saved "
            "pending revision of an already accepted section, use pending_change_decision. "
            "Resolve the latest user message against the pending revisions shown in "
            "CURRENT CONCEPT or BLUEPRINT PROPOSAL AWAITING CONFIRMATION and against "
            "the actual question in the conversation. "
            "Use confirm when the user clearly chooses to apply all pending revisions "
            "unchanged, even in natural phrasing such as 'Let's go with that version' "
            "or 'Brzmi dobrze, idźmy w tę stronę'. Use discard when they clearly "
            "want to keep the confirmed version and drop all pending revisions. "
            "For either decision leave all section updates empty. The app applies the "
            "exact saved proposal and reports the result. If the user agrees to only "
            "some of multiple pending revisions, ask whether to apply all proposals "
            "or revise the set. Leave the decision empty for a question, ambiguous "
            "reference, conditional agreement, requested edit, or no pending revision.\n"
            "- Questions, expressions of interest, uncertainty, "
            "or conditional agreement do not count as acceptance.\n"
            "- Set accepted=False for all other section updates.\n"
            "- For a change explicitly requested to an accepted section, return "
            "the exact replacement in its section update, with accepted=False. The app "
            "will ask the user to confirm it before applying it. Never claim it "
            "has already been applied. Apply this rule equally to all seven sections. "
            "For example, 'Change the world to a desert' requires a world update, "
            "and 'Make the atmosphere more hopeful' requires an atmosphere update. "
            "Include the replacement in the structured update even when you also "
            "mention it in your reply. Do not change accepted sections during "
            "brainstorming or questions. For a revision of a pending proposal, "
            "return the new proposal with accepted=False. For a question about "
            "a proposal, answer without returning a section update.\n"
            "- For every requested revision, check all Concept sections and the existing "
            "Blueprint below. Return complete replacement values for every affected section. "
            "For example, if Ada becomes Claire, update all references to that character "
            "in the story idea, cast, synopsis, plot beats, conflict, and direction wherever "
            "she appears. Preserve other people with the same name and unrelated details. "
            "Keep the matching Blueprint section in sync with a direct Concept edit, "
            "such as a new genre, while retaining compatible Blueprint details. "
            "For an explicit, unambiguous character rename, also return character_rename "
            "with the exact old and new names. Use the spelling from the story, for "
            "example Ada even if the request says 'Ady'. Omit character_rename if another "
            "character shares the old name or the old name has another meaning in "
            "this story, since the app checks whole-name matches across the draft. "
            "When the user gives both the old and new names, always set character_rename "
            "unless the old name is ambiguous. This includes requests to correct an earlier "
            "rename even if the Concept already uses the new name and only the Blueprint "
            "still contains the old one. For example, 'Ada is already Claire in the Concept, "
            "fix old mentions in the Blueprint' requires old_name='Ada', new_name='Claire'. "
            "Do not return character_rename for confirmation, rejection or brainstorming. "
            "Check downstream consequences of changed events, motivations, and world rules. "
            "Preserve the wording and structure of unaffected passages, including the "
            "order and content of unrelated outline beats. Keep elaborations the author added. "
            "Ask for clarification if needed to identify the entity or choose a creative "
            "consequence. An explicitly named genre such as horror is sufficient. "
            "Stage the new genre for approval without asking for a subgenre or tone. "
            "Preserve the rest of the story wherever compatible. "
            "A request to repair stale Blueprint references can produce "
            "Blueprint updates alone. Return no Blueprint updates for brainstorming, "
            "confirmation, or rejection. When revising a pending proposal, return the whole "
            "new batch, including any previously proposed replacements that still apply.\n"
            "- Return only section updates that are relevant to the "
            "current conversation.\n"
            "- Identify all sections that still lack sufficient information "
            "in missing_sections.\n"
            "- Do not consider a section complete solely because it contains "
            "an AI proposal.\n"
            "- A short but concrete piece of information provided by the user "
            "can be sufficient to complete a section.\n"
            "- Keep the conversation natural and adaptive.\n\n"

            "CURRENT CONCEPT:\n"
            f"{self._build_concept_context(concept)}"
        )

        if blueprint is not None:
            system_message += "\n\nCURRENT BLUEPRINT:"
            for name, label in BLUEPRINT_SECTIONS.items():
                section = getattr(blueprint, name)
                system_message += f"\n{label}: {format_value(section.value)}"

            pending_blueprint = concept.pending_changes.get("blueprint")
            if pending_blueprint:
                system_message += "\n\nBLUEPRINT PROPOSAL AWAITING CONFIRMATION:"
                for name, value in pending_blueprint["changes"].items():
                    system_message += f"\n{BLUEPRINT_SECTIONS[name]}: {format_value(value)}"

        if proposal is not None:
            system_message += (
                "\n\nFINAL PROPOSAL REVIEW:\n"
                "Review this candidate against the latest user request and the current story. "
                "Read every Concept and Blueprint section as it would look after applying "
                "the candidate. Any omitted field keeps its current value. Fix stale summaries, "
                "contradictions, and missing consequences. A revised main conflict must be "
                "represented in the synopsis and plot outline if those sections exist. "
                "For a Main Conflict revision, explicitly return both existing fields in "
                "blueprint_updates, even if a field already reflects the new conflict. Check "
                "the timing of major events across both documents. Preserve unrelated work. "
                "Return the entire corrected proposal, including still-valid candidate changes. "
                "Leave pending_change_decision empty. If a necessary creative choice cannot "
                "be inferred, set needs_clarification and use response to ask one focused "
                "question. A clearly named genre needs no further creative choice. "
                "Otherwise use response for at most two short sentences describing "
                "the verified changes and any significant creative assumption. Do not copy "
                "section text into response or claim the proposal was applied.\n"
                f"CANDIDATE PROPOSAL:\n{proposal.model_dump_json(exclude_none=True)}"
            )

        if user_message is None:
            system_message += (
                "\n\nThis is the beginning of a new conversation. "
                "Greet the user briefly and introduce yourself as "
                "their creative writing assistant. "
                "Invite the user to describe the story they would "
                "like to create. Ask one natural, open-ended question. "
                "Do not invent story details or fill any Concept sections "
                "before the user provides information."
            )

        messages = [
            {
                "role": "system",
                "content": system_message,
            }
        ]

        for message in conversation_history:
            messages.append({
                "role": message.role,
                "content": message.content,
            })

        if user_message is not None:
            messages.append({
                "role": "user",
                "content": user_message,
            })

        max_tokens = 1500
        temperature = 0.8
        if blueprint is not None:
            max_tokens = 10000
            temperature = 0.2

        if proposal is not None:
            max_tokens = 10000
            temperature = 0.1

        response = self.ai_service.generate(
            model=model,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
            response_model=ConceptResponseSchema,
        )

        operation = "generate_concept_response"
        if proposal is not None:
            operation = "review_concept_proposal"
        self.ai_usage_service.record_usage(
            response=response,
            operation=operation,
            user_id=user_id,
            project_id=concept.project_id,
        )

        if proposal is not None and blueprint is not None and not response.content.needs_clarification:
            self._check_conflict_summary(concept, blueprint, proposal, response.content, messages, model, user_id)

        return response

    def _check_conflict_summary(self, concept, blueprint, proposal, reviewed, messages, model, user_id):
        conflict = reviewed.main_conflict or proposal.main_conflict
        if conflict is None or conflict.value.strip() == concept.main_conflict.value:
            return

        changes = reviewed.blueprint_updates
        if changes is None:
            changes = ConceptBlueprintUpdatesSchema()
            reviewed.blueprint_updates = changes
        missing = []
        for name in ("synopsis", "plot_outline"):
            current = getattr(blueprint, name).value
            proposed = getattr(changes, name)
            if current and (proposed is None or proposed == current):
                missing.append(name)
        if not missing:
            return

        check_messages = messages + [{
            "role": "user",
            "content": (
                "Complete a focused consistency check of the reviewed Blueprint. "
                "Return the full synopsis and plot outline, reflecting the new central conflict "
                "while preserving the established cast, subplots and agreed timing. "
                "Explicitly name the new threat or central stakes in the synopsis. "
                "Use the setting specified by the user for this revision. "
                f"\nNEW CONFLICT:\n{conflict.value}"
                f"\nREVIEWED PROPOSAL:\n{reviewed.model_dump_json(exclude_none=True)}"
            ),
        }]
        check = self.ai_service.generate(
            model=model,
            messages=check_messages,
            temperature=0.1,
            max_tokens=5000,
            response_model=ConceptConflictCheckSchema,
        )
        self.ai_usage_service.record_usage(
            response=check,
            operation="review_concept_conflict_summary",
            user_id=user_id,
            project_id=concept.project_id,
        )
        for name in missing:
            setattr(changes, name, getattr(check.content, name))

# ============================================================
# MANUAL TESTS
# ============================================================

if __name__ == "__main__":
    import sys

    # These exercises use external services or write data to the test database.
    if "--integration-tests" not in sys.argv or "--local-tests" in sys.argv:
        print("Integration exercises skipped. Use --integration-tests with test credentials.")
        raise SystemExit(0)

    import streamlit as st

    from uuid import uuid4

    from .ai_service import AIService
    from .ai_usage_service import AIUsageService
    from ..ai.provider_factory import AIProviderFactory

    from ..domain.concept import Concept
    from ..domain.concept_message import ConceptMessage

    from ..infrastructure.ai_usage_repository import AIUsageRepository

    # --------------------------------------------------------
    # CREATE SERVICES
    # --------------------------------------------------------

    factory = AIProviderFactory()

    ai_service = AIService(
        provider_factory=factory,
        provider_name="openai",
        api_key=st.secrets["openai"]["api_key"],
    )

    repository = AIUsageRepository()
    ai_usage_service = AIUsageService(repository)

    service = ConceptAIService(
        ai_service=ai_service,
        ai_usage_service=ai_usage_service,
    )

    # --------------------------------------------------------
    # CREATE CONCEPT
    # --------------------------------------------------------

    concept = Concept(
        id=str(uuid4()),
        project_id=str(uuid4()),
    )

    concept.story_idea.value = (
        "A story about an exiled prince trying to reclaim his kingdom."
    )
    concept.story_idea.source = "user"

    concept.genre.value = "Fantasy"
    concept.genre.source = "user"

    concept.main_characters.value = "An exiled prince."
    concept.main_characters.source = "user"

    # --------------------------------------------------------
    # CREATE CONVERSATION HISTORY
    # --------------------------------------------------------

    conversation_history = [
        ConceptMessage(
            id=str(uuid4()),
            concept_id=concept.id,
            role="user",
            content=(
                "I want to create a fantasy story about "
                "an exiled prince trying to reclaim his kingdom."
            ),
        ),
        ConceptMessage(
            id=str(uuid4()),
            concept_id=concept.id,
            role="assistant",
            content=(
                "That sounds interesting. "
                "What kind of kingdom does he come from?"
            ),
        ),
    ]

    # --------------------------------------------------------
    # TEST 1: GENERATE CONCEPT RESPONSE
    # --------------------------------------------------------

    print("\n--- TEST 1: GENERATE CONCEPT RESPONSE ---")

    response = service.generate_response(
        concept=concept,
        conversation_history=conversation_history,
        user_message=(
            "The kingdom is located in a mountainous region "
            "and was ruled by an ancient royal family."
        ),
        model="gpt-4o",
        user_id="manual_test_user",
    )

    assert isinstance(response.content, ConceptResponseSchema)
    assert response.content.response
    assert isinstance(response.content.missing_sections, list)

    print("Response:", response.content.response)
    print("Model:", response.model)

    # --------------------------------------------------------
    # TEST 2: VERIFY SECTION UPDATES
    # --------------------------------------------------------

    print("\n--- TEST 2: VERIFY SECTION UPDATES ---")

    for section_name in [
        "story_idea",
        "genre",
        "world",
        "main_characters",
        "atmosphere",
        "main_conflict",
        "story_direction",
    ]:

        section = getattr(response.content, section_name)

        if section is not None:
            print(
                section_name,
                "|",
                section.value,
                "|",
                section.source,
            )

    print("Missing sections:", response.content.missing_sections)

    # --------------------------------------------------------
    # TEST 3: VERIFY AI USAGE
    # --------------------------------------------------------

    print("\n--- TEST 3: VERIFY AI USAGE ---")

    print("Usage:", response.usage)

    # --------------------------------------------------------
    # TEST 4: INVALID CONCEPT
    # --------------------------------------------------------

    print("\n--- TEST 4: INVALID CONCEPT ---")

    try:
        service.generate_response(
            concept=None,
            conversation_history=[],
            user_message="Test message.",
            model="gpt-4o",
            user_id="manual_test_user",
        )

    except ValueError:
        print("None Concept correctly rejected.")

    else:
        raise AssertionError("None Concept was accepted.")

    # --------------------------------------------------------
    # TEST 5: EMPTY USER MESSAGE
    # --------------------------------------------------------

    print("\n--- TEST 5: EMPTY USER MESSAGE ---")

    try:
        service.generate_response(
            concept=concept,
            conversation_history=[],
            user_message="   ",
            model="gpt-4o",
            user_id="manual_test_user",
        )

    except ValueError:
        print("Empty user message correctly rejected.")

    else:
        raise AssertionError("Empty user message was accepted.")

    # --------------------------------------------------------
    # TEST 6: INVALID MODEL
    # --------------------------------------------------------

    print("\n--- TEST 6: INVALID MODEL ---")

    try:
        service.generate_response(
            concept=concept,
            conversation_history=[],
            user_message="Test message.",
            model="",
            user_id="manual_test_user",
        )

    except ValueError:
        print("Empty model correctly rejected.")

    else:
        raise AssertionError("Empty model was accepted.")

    # --------------------------------------------------------
    # TEST SUMMARY
    # --------------------------------------------------------

    print("\n====================================")
    print("ALL CONCEPT AI SERVICE TESTS PASSED")
    print("====================================")
