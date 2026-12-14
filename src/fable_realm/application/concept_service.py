# ============================================================
# IMPORTS
# ============================================================

from src.fable_realm.domain.story_origin import CONCEPT_FIELDS
from ..infrastructure.database_connection import get_connection
from uuid import uuid4
import re

from ..domain.blueprint_section import BLUEPRINT_SECTIONS, format_value, validate_section_value
from ..ai.coauthor_concept_schema import ConceptBlueprintUpdatesSchema, ConceptSectionUpdateSchema
from ..domain.concept import Concept
from ..domain.concept_message import ConceptMessage

from ..infrastructure.concept_repository import ConceptRepository
from ..infrastructure.concept_message_repository import ConceptMessageRepository
from ..infrastructure.story_project_repository import StoryProjectRepository

# ============================================================
# RECOGNIZE CONCEPT DECISIONS
# ============================================================

def concept_change_decision(message):
    """Recognize standalone decisions without interpreting a revision as consent."""
    command = re.sub(r"[.!]+$", "", message.strip().casefold()).strip()
    command = re.sub(r"[,\s]+", " ", command)
    confirmation = (
        r"(?:yes(?: please| go ahead)?|"
        r"(?:yes )?(?:i )?(?:accept|confirm|approve)(?: (?:it|this|the)?)?"
        r"(?: (?:change|changes|proposal|proposed changes))?|"
        r"(?:yes )?i agree(?: (?:with|to) (?:it|(?:this|the) (?:change|changes|proposal)))?|"
        r"(?:tak )?(?:potwierdzam|akceptuję|akceptuje|zatwierdzam)"
        r"(?: (?:tę zmianę|te zmiany|zmianę|zmiany|propozycję|propozycje|to))?|tak)"
    )
    if re.fullmatch(confirmation, command):
        return True
    if command in ("no", "no thanks", "discard", "reject", "nie", "odrzucam", "odrzuć"):
        return False
    return None


# ============================================================
# PROPOSAL PREVIEW
# ============================================================

def concept_proposal_preview(pending_changes):
    preview = []
    for name in CONCEPT_FIELDS:
        change = pending_changes.get(name)
        if change:
            label = name.replace("_", " ").title()
            preview.append((f"Concept · {label}", change.get("previous"), change["value"]))
    blueprint = pending_changes.get("blueprint")
    if blueprint:
        for name, value in blueprint["changes"].items():
            previous = blueprint.get("previous", {}).get(name)
            preview.append((f"Blueprint · {BLUEPRINT_SECTIONS[name]}", previous, format_value(value)))
    return preview


def concept_proposal_message(pending_changes, summary=""):
    preview = concept_proposal_preview(pending_changes)
    lines = []
    summary = " ".join(summary.split())
    if len(preview) > 1 and summary and len(summary) <= 400:
        lines.extend([summary, ""])
    for label, _, proposed in preview:
        if len(preview) <= 2 and len(proposed) <= 100 and "\n" not in proposed:
            lines.append(f"• {label} → {proposed}")
        else:
            lines.append(f"• {label}")
    lines.extend(["", "Review the proposed changes, then confirm or discard them."])
    return "\n".join(lines)


# ============================================================
# CONCEPT SERVICE
# ============================================================

class ConceptService:

    # --------------------------------------------------------
    # INITIALIZATION
    # --------------------------------------------------------

    def __init__(
        self,
        concept_repository,
        concept_message_repository,
        story_project_repository,
        concept_ai_service,
        blueprint_repository=None,
    ):
        self.concept_repository = concept_repository
        self.concept_message_repository = concept_message_repository
        self.story_project_repository = story_project_repository
        self.concept_ai_service = concept_ai_service
        self.blueprint_repository = blueprint_repository

    # --------------------------------------------------------
    # CREATE CONCEPT
    # --------------------------------------------------------

    def insert_concept(self, project_id, user_id, connection):
        concept = Concept(id=str(uuid4()), project_id=project_id)
        return self.concept_repository.save(concept, user_id, connection)

    def create_concept(self, project_id, user_id):

        project = self.story_project_repository.get_by_id_for_user(
            project_id=project_id,
            user_id=user_id,
        )

        if project is None:
            raise ValueError(
                "Project not found or does not belong to this user"
            )

        concept = self.concept_repository.get_by_project_id(
            project_id=project_id,
            user_id=user_id,
        )

        if concept is not None:
            return concept

        concept = Concept(
            id=str(uuid4()),
            project_id=project.id,
        )

        self.concept_repository.save(
            concept=concept,
            user_id=user_id,
        )

        return concept

    # --------------------------------------------------------
    # GET CONCEPT WITH MESSAGES
    # --------------------------------------------------------

    def reconcile_blueprint(self, project_id, user_id):
        self.concept_repository.reconcile_blueprint(project_id, user_id)

    def get_concept(self, project_id, user_id):

        concept = self.concept_repository.get_by_project_id(
            project_id=project_id,
            user_id=user_id,
        )

        if concept is None:
            return None, []

        messages = self.concept_message_repository.get_by_concept_id(
            concept_id=concept.id,
            user_id=user_id,
        )

        return concept, messages

    # --------------------------------------------------------
    # ADD MESSAGE
    # --------------------------------------------------------

    def add_message(self, concept_id, role, content, user_id, connection=None):

        if not content or not content.strip():
            raise ValueError("Message content cannot be empty.")

        message = ConceptMessage(
            id=str(uuid4()),
            concept_id=concept_id,
            role=role,
            content=content,
        )

        self.concept_message_repository.save(
            message=message,
            connection=connection,
            user_id=user_id,
        )

        return message

    # --------------------------------------------------------
    # UPDATE CONCEPT SECTIONS
    # --------------------------------------------------------

    def _complete_character_rename(self, concept, blueprint, content):
        rename = content.character_rename
        if rename is None or content.pending_change_decision is not None:
            return

        old_name = rename.old_name.strip()
        new_name = rename.new_name.strip()
        if not old_name or not new_name or old_name == new_name:
            return

        # Whole-name matches preserve unrelated names such as Adaline.
        pattern = re.compile(r"(?<!\w)" + re.escape(old_name) + r"(?!\w)", re.IGNORECASE)
        for name in CONCEPT_FIELDS:
            original = getattr(concept, name).value
            update = getattr(content, name)
            if update is not None:
                update.value = pattern.sub(lambda match: new_name, update.value)
            elif original:
                value = pattern.sub(lambda match: new_name, original)
                if value != original:
                    setattr(content, name, ConceptSectionUpdateSchema(value=value, source="user"))

        if blueprint is None:
            return
        if content.blueprint_updates is None:
            content.blueprint_updates = ConceptBlueprintUpdatesSchema()
        for name in BLUEPRINT_SECTIONS:
            original = getattr(blueprint, name).value
            value = getattr(content.blueprint_updates, name)
            if value is None:
                value = original
            if isinstance(value, list):
                rewritten = []
                for item in value:
                    rewritten.append(pattern.sub(lambda match: new_name, item))
            elif isinstance(value, str):
                rewritten = pattern.sub(lambda match: new_name, value)
            else:
                rewritten = None
            if rewritten != original or rewritten != value:
                setattr(content.blueprint_updates, name, rewritten)

    def _update_concept_sections(self, concept, response_content):

        review_together = bool(concept.pending_changes)
        for name in CONCEPT_FIELDS:
            update = getattr(response_content, name)
            section = getattr(concept, name)
            if update and section.accepted and update.value.strip():
                if update.value.strip() != section.value:
                    review_together = True
                    break

        for section_name in CONCEPT_FIELDS:

            section_update = getattr(response_content, section_name)

            if section_update is not None:
                section = getattr(concept, section_name)
                new_value = section_update.value.strip()
                if (
                    review_together and new_value and new_value != section.value
                ):
                    concept.pending_changes[section_name] = {
                        "previous": section.value or "",
                        "value": new_value,
                        "source": section_update.source,
                    }
                elif not review_together and not section.accepted and new_value:
                    section.value = new_value
                    section.source = section_update.source
                    section.accepted = section_update.source == "user" or section_update.accepted

        concept.update_status()

    # --------------------------------------------------------
    # START CONVERSATION
    # --------------------------------------------------------

    def start_conversation(self, project_id, model, user_id):

        concept, messages = self.get_concept(
            project_id=project_id,
            user_id=user_id,
        )

        if concept is None:
            raise ValueError(
                "Concept not found or does not belong to this user."
            )

        # Do not start the conversation more than once.
        if messages:
            return None

        response = self.concept_ai_service.generate_response(
            concept=concept,
            conversation_history=messages,
            user_message=None,
            model=model,
            user_id=user_id,
        )

        self._update_concept_sections(
            concept=concept,
            response_content=response.content,
        )

        return self._save_exchange(concept, user_id, None, response.content.response)

    def _save_exchange(self, concept, user_id, question, answer, blueprint_proposal=None):
        # Keep network calls outside this transaction. A failed answer leaves no partial turn.
        connection = get_connection()
        try:
            with connection:
                if blueprint_proposal is None:
                    self.concept_repository.save(concept, user_id, connection)
                else:
                    self.concept_repository.save(
                        concept, user_id, connection, blueprint_proposal=blueprint_proposal
                    )
                if question is not None:
                    self.add_message(concept.id, "user", question, user_id, connection)
                return self.add_message(concept.id, "assistant", answer, user_id, connection)
        finally:
            connection.close()

    # --------------------------------------------------------
    # PROCESS MESSAGE
    # --------------------------------------------------------

    def process_message(self, project_id, user_message, model, user_id, visible_revision=None):

        concept, messages = self.get_concept(
            project_id=project_id,
            user_id=user_id,
        )

        if concept is None:
            raise ValueError("Concept not found or does not belong to this user.")

        if not user_message or not user_message.strip():
            raise ValueError("Message content cannot be empty.")

        if concept.pending_changes:
            decision = concept_change_decision(user_message)
            if decision is not None:
                self.resolve_pending_changes(
                    project_id, user_id, visible_revision, decision, user_message=user_message
                )
                return None

        blueprint = None
        if self.blueprint_repository is not None:
            blueprint = self.blueprint_repository.get_by_project_id(project_id, user_id)
        response = self.concept_ai_service.generate_response(
            concept=concept,
            conversation_history=messages,
            blueprint=blueprint,
            user_message=user_message,
            model=model,
            user_id=user_id,
        )

        content = response.content
        self._complete_character_rename(concept, blueprint, content)
        review_needed = False
        if blueprint is not None and content.blueprint_updates is not None:
            for name, value in content.blueprint_updates.model_dump(exclude_none=True).items():
                if value != getattr(blueprint, name).value:
                    review_needed = True
                    break
        for name in CONCEPT_FIELDS:
            update = getattr(content, name)
            section = getattr(concept, name)
            if update and (section.accepted or blueprint is not None):
                if update.value.strip() and update.value.strip() != section.value:
                    review_needed = True
                    break

        if review_needed and not content.needs_clarification:
            candidate = content
            response = self.concept_ai_service.generate_response(
                concept=concept,
                conversation_history=messages,
                blueprint=blueprint,
                user_message=user_message,
                model=model,
                user_id=user_id,
                proposal=candidate,
            )
            content = response.content
            conflict = content.main_conflict or candidate.main_conflict
            if blueprint is not None and conflict and not content.needs_clarification:
                if conflict.value.strip() != concept.main_conflict.value:
                    for name in ("synopsis", "plot_outline"):
                        if getattr(blueprint, name).value:
                            reviewed_value = None
                            if content.blueprint_updates:
                                reviewed_value = getattr(content.blueprint_updates, name)
                            if reviewed_value is None:
                                raise ValueError(
                                    f"The review omitted {BLUEPRINT_SECTIONS[name]}. "
                                    "Please try requesting the change again."
                                )
            # Preserve candidate edits the reviewer omitted. A returned field replaces its draft.
            for name in CONCEPT_FIELDS:
                if getattr(content, name) is None:
                    setattr(content, name, getattr(candidate, name))
            if candidate.blueprint_updates is not None:
                if content.blueprint_updates is None:
                    content.blueprint_updates = ConceptBlueprintUpdatesSchema()
                for name, value in candidate.blueprint_updates.model_dump(exclude_none=True).items():
                    if getattr(content.blueprint_updates, name) is None:
                        setattr(content.blueprint_updates, name, value)
            content.pending_change_decision = None
            content.character_rename = candidate.character_rename
            if not content.needs_clarification:
                self._complete_character_rename(concept, blueprint, content)

        if content.needs_clarification:
            # Supersede an earlier proposal so a reply to the question cannot approve it.
            concept.pending_changes.clear()
            concept.update_status()
            self._save_exchange(concept, user_id, user_message, content.response)
            return response

        blueprint_changes = {}
        if blueprint is not None and content.blueprint_updates is not None:
            for name, value in content.blueprint_updates.model_dump(exclude_none=True).items():
                validate_section_value(name, value)
                if value != getattr(blueprint, name).value:
                    blueprint_changes[name] = value

        decision = content.pending_change_decision
        if concept.pending_changes and decision in ("confirm", "discard"):
            # A turn that supplies new section text may be a revision or a conditional
            # agreement. Keep that content in the proposal flow for a separate decision.
            has_section_updates = False
            for name in CONCEPT_FIELDS:
                if getattr(content, name) is not None:
                    has_section_updates = True
                    break
            if not has_section_updates and not blueprint_changes:
                self.resolve_pending_changes(
                    project_id, user_id, visible_revision, decision == "confirm",
                    user_message=user_message,
                )
                return None

        previous_changes = concept.pending_changes.copy()
        if blueprint is None:
            self._update_concept_sections(concept, content)
        else:
            # Treat the Concept and Blueprint changes as one reviewable proposal.
            proposed = {}
            for name in CONCEPT_FIELDS:
                update = getattr(content, name)
                if update is not None:
                    value = update.value.strip()
                    if value and value != getattr(concept, name).value:
                        proposed[name] = {
                            "previous": getattr(concept, name).value or "",
                            "value": value,
                            "source": update.source,
                        }
            if proposed or blueprint_changes:
                previous_blueprint = {}
                for name in blueprint_changes:
                    previous_blueprint[name] = format_value(getattr(blueprint, name).value)
                proposed["blueprint"] = {
                    "revision": blueprint.revision,
                    "changes": blueprint_changes,
                    "previous": previous_blueprint,
                }
                concept.pending_changes = proposed
                concept.update_status()

        answer = response.content.response
        if concept.pending_changes and concept.pending_changes != previous_changes:
            answer = concept_proposal_message(concept.pending_changes, answer)
            self.concept_repository.ensure_pending_change_storage()

        response.content.response = answer
        self._save_exchange(concept, user_id, user_message, answer)
        return response

    def resolve_pending_changes(self, project_id, user_id, revision, confirmed, user_message=None):
        concept = self.concept_repository.get_by_project_id(project_id, user_id)
        if concept is None or concept.revision != revision or not concept.pending_changes:
            raise ValueError("The proposal changed. Review the current proposal first.")

        blueprint_proposal = None
        if confirmed:
            blueprint_proposal = concept.pending_changes.get("blueprint")
            for name in CONCEPT_FIELDS:
                change = concept.pending_changes.get(name)
                if change:
                    section = getattr(concept, name)
                    section.value = change["value"]
                    section.source = change["source"]
                    section.accepted = True
            question = "Confirm Concept changes"
            answer = "Confirmed. I applied the proposed changes to your Concept."
            if blueprint_proposal is not None:
                answer = "Confirmed. I applied the proposal and updated your Blueprint for review."
        else:
            question = "Discard Concept changes"
            answer = "I discarded the proposal and kept your confirmed Concept."

        concept.pending_changes.clear()
        concept.update_status()
        self._save_exchange(
            concept, user_id, user_message or question, answer, blueprint_proposal
        )

# ============================================================
# MANUAL TESTS
# ============================================================

if __name__ == "__main__":
    import sys

    from copy import deepcopy
    from types import SimpleNamespace
    from unittest.mock import MagicMock
    from ..ai.coauthor_concept_schema import ConceptResponseSchema
    from ..domain.blueprint_section import BlueprintSection
    from ..domain.story_origin import BLUEPRINT_FIELDS

    # A proposal survives a reload and keeps the accepted value until a decision.
    draft = Concept("concept", "project")
    for name in CONCEPT_FIELDS:
        section = getattr(draft, name)
        section.value = "Fantasy"
        section.source = "user"
        section.accepted = True
    draft.revision = "original"
    draft.update_status()

    repository = MagicMock()
    repository.get_by_project_id.return_value = draft
    coauthor = MagicMock()
    local_service = ConceptService(repository, MagicMock(), MagicMock(), coauthor)
    local_service._save_exchange = MagicMock()
    response = ConceptResponseSchema(
        response="A change to the genre.",
        genre=ConceptSectionUpdateSchema(
            value="Mystery", source="user", accepted=True
        ),
    )
    coauthor.generate_response.return_value = SimpleNamespace(content=response)
    local_service.process_message("project", "Change the genre to Mystery", "test", "user")
    print(response.response)
    assert "Concept · Genre → Mystery" in response.response
    assert "?" not in response.response
    assert "Fantasy" not in response.response
    assert draft.genre.value == "Fantasy"
    assert draft.status == "In Progress"

    # Each confirmed section uses the same proposal path, even if AI omits the flag.
    for name in CONCEPT_FIELDS:
        candidate = deepcopy(draft)
        candidate.pending_changes.clear()
        update = ConceptSectionUpdateSchema(value="New direction", source="ai")
        local_service._update_concept_sections(
            candidate, ConceptResponseSchema(response="Proposal", **{name: update})
        )
        print("Awaiting confirmation:", name)
        assert candidate.pending_changes[name]["value"] == "New direction"
        assert getattr(candidate, name).value == "Fantasy"

    reloaded = deepcopy(draft)
    reloaded.revision = "proposal"
    repository.get_by_project_id.return_value = reloaded
    try:
        local_service.resolve_pending_changes("project", "user", "original", True)
    except ValueError as error:
        print("Stale decision refused:", error)
    else:
        raise AssertionError("A stale decision was accepted.")

    response.genre.value = "Historical mystery"
    local_service.process_message("project", "Make it historical", "test", "user")
    assert reloaded.pending_changes["genre"]["value"] == "Historical mystery"
    assert reloaded.genre.value == "Fantasy"
    for message in ("Yes, I accept.", "I confirm the change.", "Tak, akceptuję tę zmianę!"):
        assert concept_change_decision(message) is True
    for message in ("Yes, but make it shorter", "I accept if the world stays the same"):
        assert concept_change_decision(message) is None
    local_service.process_message("project", "Yes, I accept.", "test", "user", "proposal")
    assert coauthor.generate_response.call_count == 4
    print("Confirmed genre:", reloaded.genre.value)
    assert reloaded.genre.value == "Historical mystery"
    assert reloaded.status == "Ready"
    assert not reloaded.pending_changes

    repository.get_by_project_id.return_value = draft
    local_service.resolve_pending_changes("project", "user", "original", False)
    print("Genre after discarding:", draft.genre.value)
    assert draft.genre.value == "Fantasy"
    assert draft.status == "Ready"
    assert not draft.pending_changes

    # Contextual language is classified by the co-author, then the service
    # applies only the saved proposal and preserves the actual user message.
    reloaded.pending_changes = {"genre": {"value": "Noir", "source": "ai"}}
    reloaded.update_status()
    repository.get_by_project_id.return_value = reloaded
    contextual_message = "Brzmi dobrze, idźmy w tę stronę."
    assert concept_change_decision(contextual_message) is None
    coauthor.generate_response.return_value = SimpleNamespace(
        content=ConceptResponseSchema(
            response="I will use the saved proposal.", pending_change_decision="confirm"
        )
    )
    local_service.process_message("project", contextual_message, "test", "user", "proposal")
    print("Contextually confirmed genre:", reloaded.genre.value)
    assert reloaded.genre.value == "Noir"
    assert reloaded.status == "Ready"
    assert local_service._save_exchange.call_args.args[2] == contextual_message

    reloaded.pending_changes = {"genre": {"value": "Thriller", "source": "ai"}}
    reloaded.update_status()
    coauthor.generate_response.return_value = SimpleNamespace(
        content=ConceptResponseSchema(
            response="A revision to the pending genre.",
            pending_change_decision="confirm",
            genre=ConceptSectionUpdateSchema(value="Legal thriller", source="user"),
        )
    )
    local_service.process_message("project", "Sounds good, but make it legal", "test", "user", "proposal")
    print("Conditional response leaves the proposal pending:", reloaded.pending_changes)
    assert reloaded.genre.value == "Noir"
    assert reloaded.pending_changes["genre"]["value"] == "Legal thriller"
    assert reloaded.status == "In Progress"

    coauthor.generate_response.return_value = SimpleNamespace(
        content=ConceptResponseSchema(response="Let us keep Noir.", pending_change_decision="discard")
    )
    local_service.process_message("project", "Zostańmy jednak przy Noir", "test", "user", "proposal")
    assert reloaded.genre.value == "Noir"
    assert not reloaded.pending_changes
    assert reloaded.status == "Ready"

    # A character rename is one proposal spanning the Concept and the saved Blueprint.
    blueprint = SimpleNamespace(revision="blueprint-original")
    for name in BLUEPRINT_FIELDS:
        setattr(blueprint, name, BlueprintSection())
    blueprint.main_characters.value = ["Ada, a detective", "Ivo, her brother"]
    blueprint.plot_outline.value = ["Ada follows the clue.", "Ivo opens the door."]
    blueprint.story_direction.value = "Ada solves the case."
    reloaded.main_characters.value = "Ada, a detective"
    reloaded.story_direction.value = "Ada solves the case."
    local_service.blueprint_repository = MagicMock()
    local_service.blueprint_repository.get_by_project_id.return_value = blueprint
    coauthor.generate_response.return_value = SimpleNamespace(content=ConceptResponseSchema(
        response="I propose renaming Ada to Claire.",
        character_rename={"old_name": "Ada", "new_name": "Claire"},
        main_characters=ConceptSectionUpdateSchema(value="Claire, a detective", source="user"),
    ))
    proposed = local_service.process_message("project", "Rename Ada to Claire", "test", "user")
    print("Combined rename proposal:", proposed.content.response)
    assert coauthor.generate_response.call_args.kwargs["blueprint"] is blueprint
    assert "Ada follows the clue" not in proposed.content.response
    preview = concept_proposal_preview(reloaded.pending_changes)
    assert ("Blueprint · Plot Outline", "Ada follows the clue.\nIvo opens the door.",
            "Claire follows the clue.\nIvo opens the door.") in preview
    assert "Blueprint · Plot Outline" in proposed.content.response
    assert reloaded.main_characters.value == "Ada, a detective"
    assert reloaded.status == "In Progress"

    local_service.resolve_pending_changes("project", "user", reloaded.revision, True)
    applied = local_service._save_exchange.call_args.args[4]
    assert applied["revision"] == "blueprint-original"
    assert applied["changes"]["plot_outline"] == ["Claire follows the clue.", "Ivo opens the door."]
    assert reloaded.story_direction.value == "Claire solves the case."
    assert reloaded.status == "Ready"

    # The first draft overlooks Synopsis. The independent review corrects it before approval.
    blueprint.synopsis.value = "Claire investigates a stolen map."
    proposed_conflict = ConceptSectionUpdateSchema(
        value="Claire seeks shelter during a zombie outbreak.", source="user",
    )
    candidate = ConceptResponseSchema(response="Draft", main_conflict=proposed_conflict)
    reviewed = ConceptResponseSchema(
        response="I propose that the outbreak has already started.",
        main_conflict=proposed_conflict,
        blueprint_updates=ConceptBlueprintUpdatesSchema(
            synopsis="Claire investigates a stolen map during a zombie outbreak.",
            plot_outline=["Claire finds the map during the outbreak.", "Ivo opens the door."],
        ),
    )
    coauthor.generate_response.side_effect = [
        SimpleNamespace(content=candidate), SimpleNamespace(content=reviewed)
    ]
    reviewed_response = local_service.process_message(
        "project", "Make the conflict a zombie outbreak", "test", "user"
    )
    assert coauthor.generate_response.call_args.kwargs["proposal"] is candidate
    assert "Blueprint · Synopsis" in reviewed_response.content.response
    assert "Claire investigates a stolen map" not in reviewed_response.content.response
    print("Reviewed Synopsis:", reloaded.pending_changes["blueprint"]["changes"]["synopsis"])
    assert blueprint.synopsis.value == "Claire investigates a stolen map."

    coauthor.generate_response.side_effect = [
        SimpleNamespace(content=candidate), SimpleNamespace(content=ConceptResponseSchema(
            response="Has the outbreak started?", needs_clarification=True
        ))
    ]
    clarification = local_service.process_message(
        "project", "Change when the outbreak starts", "test", "user"
    )
    assert clarification.content.response == "Has the outbreak started?"
    assert not reloaded.pending_changes

    # These exercises use external services or write data to the test database.
    if "--integration-tests" not in sys.argv or "--local-tests" in sys.argv:
        print("Integration exercises skipped. Use --integration-tests with test credentials.")
        raise SystemExit(0)

    from ..domain.story_project import StoryProject
    from ..application.coauthor_concept_service import ConceptAIService
    from ..application.ai_service import AIService
    from ..application.ai_usage_service import AIUsageService
    from ..ai.provider_factory import AIProviderFactory
    from ..infrastructure.ai_usage_repository import AIUsageRepository
    from ..ai.coauthor_concept_schema import (
        ConceptResponseSchema, 
        ConceptSectionUpdateSchema
    )
        
    import streamlit as st

    # --------------------------------------------------------
    # CREATE REPOSITORIES
    # --------------------------------------------------------

    concept_repository = ConceptRepository()
    concept_message_repository = ConceptMessageRepository()
    project_repository = StoryProjectRepository()

    factory = AIProviderFactory()
    
    ai_service = AIService(
        provider_factory=factory,
        provider_name="openai",
        api_key=st.secrets["openai"]["api_key"],
    )

    repository = AIUsageRepository()

    ai_usage_service = AIUsageService(
        repository = repository,
    )

    concept_ai_service = ConceptAIService(ai_service, ai_usage_service)

    service = ConceptService(
        concept_repository=concept_repository,
        concept_message_repository=concept_message_repository,
        story_project_repository=project_repository,
        concept_ai_service=concept_ai_service,
    )

    user_id = "concept_service_test_user"
    project_id = str(uuid4())

    # --------------------------------------------------------
    # CREATE PROJECT
    # --------------------------------------------------------

    project = StoryProject(
        id=project_id,
        title="Concept Service Test",
    )

    project_repository.save(project, user_id)

    # --------------------------------------------------------
    # TEST 1: CREATE CONCEPT
    # --------------------------------------------------------

    print("\n--- TEST 1: CREATE CONCEPT ---")

    concept = service.create_concept(
        project_id=project_id,
        user_id=user_id,
    )

    assert concept.project_id == project_id
    assert concept.status == "In Progress"

    saved_concept = concept_repository.get_by_project_id(
        project_id=project_id,
        user_id=user_id,
    )

    assert saved_concept is not None
    assert saved_concept.id == concept.id

    print("Concept successfully created.")

    # --------------------------------------------------------
    # TEST 2: PREVENT DUPLICATE CONCEPT
    # --------------------------------------------------------

    print("\n--- TEST 2: PREVENT DUPLICATE CONCEPT ---")

    existing_concept = service.create_concept(
        project_id=project_id,
        user_id=user_id,
    )

    assert existing_concept.id == concept.id

    print("Existing Concept returned. No duplicate created.")

    # --------------------------------------------------------
    # TEST 3: ADD MESSAGES
    # --------------------------------------------------------

    print("\n--- TEST 3: ADD MESSAGES ---")

    user_message = service.add_message(
        concept_id=concept.id,
        role="user",
        content="I want to create a fantasy story.",
        user_id=user_id,
    )

    assistant_message = service.add_message(
        concept_id=concept.id,
        role="assistant",
        content="Tell me more about the world.",
        user_id=user_id,
    )

    assert user_message.role == "user"
    assert assistant_message.role == "assistant"

    print("Messages successfully saved.")

    # --------------------------------------------------------
    # TEST 4: GET CONCEPT WITH MESSAGES
    # --------------------------------------------------------

    print("\n--- TEST 4: GET CONCEPT WITH MESSAGES ---")

    loaded_concept, messages = service.get_concept(
        project_id=project_id,
        user_id=user_id,
    )

    assert loaded_concept is not None
    assert loaded_concept.id == concept.id

    assert len(messages) == 2
    assert messages[0].id == user_message.id
    assert messages[1].id == assistant_message.id

    assert messages[0].content == user_message.content
    assert messages[1].content == assistant_message.content

    print("Concept and conversation history successfully retrieved.")

    # --------------------------------------------------------
    # TEST 5: FOREIGN USER ACCESS
    # --------------------------------------------------------

    print("\n--- TEST 5: FOREIGN USER ACCESS ---")

    foreign_concept, foreign_messages = service.get_concept(
        project_id=project_id,
        user_id="another_test_user",
    )

    assert foreign_concept is None
    assert foreign_messages == []

    try:
        service.create_concept(
            project_id=project_id,
            user_id="another_test_user",
        )

    except ValueError:
        print("Foreign project access correctly rejected.")

    else:
        raise AssertionError("Foreign project access was accepted.")

    try:
        service.add_message(
            concept_id=concept.id,
            role="user",
            content="Unauthorized message.",
            user_id="another_test_user",
        )

    except ValueError:
        print("Foreign message access correctly rejected.")

    else:
        raise AssertionError("Foreign message access was accepted.")

    # --------------------------------------------------------
    # TEST 6: INVALID INPUT
    # --------------------------------------------------------

    print("\n--- TEST 6: INVALID INPUT ---")

    try:
        service.add_message(
            concept_id=concept.id,
            role="user",
            content="   ",
            user_id=user_id,
        )

    except ValueError:
        print("Empty message correctly rejected.")

    else:
        raise AssertionError("Empty message was accepted.")

    try:
        service.add_message(
            concept_id=concept.id,
            role="invalid",
            content="Test message.",
            user_id=user_id,
        )

    except ValueError:
        print("Invalid message role correctly rejected.")

    else:
        raise AssertionError("Invalid message role was accepted.")

    # --------------------------------------------------------
    # TEST 7: NONEXISTENT PROJECT
    # --------------------------------------------------------

    print("\n--- TEST 7: NONEXISTENT PROJECT ---")

    missing_concept, missing_messages = service.get_concept(
        project_id=str(uuid4()),
        user_id=user_id,
    )

    assert missing_concept is None
    assert missing_messages == []

    print("Missing Concept correctly returned.")

    # --------------------------------------------------------
    # TEST 8: PROCESS MESSAGE
    # --------------------------------------------------------

    print("\n--- TEST 8: PROCESS MESSAGE ---")

    response = service.process_message(
        project_id=project_id,
        user_message=(
            "I want to create a fantasy story about "
            "an ancient kingdom hidden in the mountains."
        ),
        model="gpt-4o",
        user_id=user_id,
    )

    assert response.content.response
    assert isinstance(response.content.missing_sections, list)

    # Retrieve updated Concept and conversation history.
    updated_concept, messages = service.get_concept(
        project_id=project_id,
        user_id=user_id,
    )

    assert updated_concept is not None
    assert len(messages) == 4

    assert messages[0].role == "user"
    assert messages[1].role == "assistant"

    assert messages[-2].content == (
        "I want to create a fantasy story about "
        "an ancient kingdom hidden in the mountains."
    )

    assert messages[-1].content == response.content.response

    print("User and assistant messages successfully saved.")

    # Check Concept sections.
    assert updated_concept.story_idea.value is not None
    assert updated_concept.story_idea.source == "user"
    assert updated_concept.story_idea.accepted is True

    print("Concept sections successfully updated.")

    print("AI response:")
    print(response.content.response)

    print("Concept status:", updated_concept.status)

    # --------------------------------------------------------
    # TEST 9: SECOND CONVERSATION ITERATION
    # --------------------------------------------------------

    print("\n--- TEST 9: SECOND CONVERSATION ITERATION ---")

    second_response = service.process_message(
        project_id=project_id,
        user_message=(
            "The kingdom is ruled by an ancient royal family. "
            "Its people live in harmony with nature."
        ),
        model="gpt-4o",
        user_id=user_id,
    )

    assert second_response.content.response

    updated_concept, messages = service.get_concept(
        project_id=project_id,
        user_id=user_id,
    )

    assert len(messages) == 6

    assert messages[-2].role == "user"
    assert messages[-1].role == "assistant"

    assert messages[-2].content == (
        "The kingdom is ruled by an ancient royal family. "
        "Its people live in harmony with nature."
    )

    assert messages[-1].content == second_response.content.response

    assert updated_concept.story_idea.value is not None
    assert updated_concept.story_idea.accepted is True

    print("Second conversation iteration successfully completed.")
    print("Concept status:", updated_concept.status)

    # --------------------------------------------------------
    # TEST 10: PROTECT ACCEPTED SECTION
    # --------------------------------------------------------

    print("\n--- TEST 10: PROTECT ACCEPTED SECTION ---")

    updated_concept.world.value = "An ancient mountain kingdom."
    updated_concept.world.source = "user"
    updated_concept.world.accepted = True

    concept_repository.save(
        concept=updated_concept,
        user_id=user_id,
    )

    ai_response = ConceptResponseSchema(
        response="I suggest adding a magical barrier.",
        world=ConceptSectionUpdateSchema(
            value="A kingdom surrounded by a magical barrier.",
            source="ai",
        ),
    )

    service._update_concept_sections(
        concept=updated_concept,
        response_content=ai_response,
    )

    assert updated_concept.world.value == "An ancient mountain kingdom."
    assert updated_concept.world.source == "user"
    assert updated_concept.world.accepted is True

    print("Accepted section correctly protected from AI proposal.")
    assert "world" in updated_concept.pending_changes
    updated_concept.pending_changes.clear()
    updated_concept.update_status()

    # --------------------------------------------------------
    # TEST 11: CONCEPT READY
    # --------------------------------------------------------

    print("\n--- TEST 11: CONCEPT READY ---")

    complete_response = ConceptResponseSchema(
        response="Your story concept is complete!",
        story_idea=ConceptSectionUpdateSchema(
            value="A fantasy story about an ancient kingdom.",
            source="user",
        ),
        genre=ConceptSectionUpdateSchema(
            value="Fantasy",
            source="user",
        ),
        world=ConceptSectionUpdateSchema(
            value="An ancient mountain kingdom.",
            source="user",
        ),
        main_characters=ConceptSectionUpdateSchema(
            value="Members of an ancient royal family.",
            source="user",
        ),
        atmosphere=ConceptSectionUpdateSchema(
            value="Mysterious and peaceful.",
            source="user",
        ),
        main_conflict=ConceptSectionUpdateSchema(
            value="A threat to the kingdom.",
            source="user",
        ),
        story_direction=ConceptSectionUpdateSchema(
            value="The royal family must protect their kingdom.",
            source="user",
        ),
    )

    service._update_concept_sections(
        concept=updated_concept,
        response_content=complete_response,
    )

    assert updated_concept.status == "Ready"

    concept_repository.save(
        concept=updated_concept,
        user_id=user_id,
    )

    ready_concept = concept_repository.get_by_project_id(
        project_id=project_id,
        user_id=user_id,
    )

    assert ready_concept.status == "Ready"

    assert ready_concept.story_idea.accepted is True
    assert ready_concept.genre.accepted is True
    assert ready_concept.world.accepted is True
    assert ready_concept.main_characters.accepted is True
    assert ready_concept.atmosphere.accepted is True
    assert ready_concept.main_conflict.accepted is True
    assert ready_concept.story_direction.accepted is True

    print("All seven sections accepted.")
    print("Concept successfully reached Ready status.")

    # --------------------------------------------------------
    # TEST SUMMARY
    # --------------------------------------------------------

    print("\n====================================")
    print("ALL CONCEPT SERVICE TESTS PASSED")
    print("====================================")
