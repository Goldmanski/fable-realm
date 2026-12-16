# ============================================================
# IMPORTS
# ============================================================

from src.fable_realm.domain.story_origin import CONCEPT_FIELDS
from ..infrastructure.database_connection import get_connection
from uuid import uuid4
import re
import random
from copy import deepcopy
import logging
from contextlib import closing

from psycopg2 import OperationalError

from ..domain.blueprint_section import BLUEPRINT_SECTIONS, format_value, validate_section_value
from ..ai.coauthor_concept_schema import ConceptBlueprintUpdatesSchema, ConceptImpactSchema, ConceptSectionUpdateSchema, ConceptResponseSchema
from ..domain.concept import Concept
from ..ai.provider import AIResponse
from ..ai.coauthor_concept_focus import invited_topics
from ..ai.coauthor_concept_questions import collection_reply
from ..domain.concept_message import ConceptMessage

from ..infrastructure.concept_repository import ConceptRepository
from ..infrastructure.concept_message_repository import ConceptMessageRepository
from ..infrastructure.story_project_repository import StoryProjectRepository

# ============================================================
# RECOGNIZE CONCEPT DECISIONS
# ============================================================

def missing_fields(concept):
    missing = []
    for name in CONCEPT_FIELDS:
        if not (getattr(concept, name).value or "").strip():
            missing.append(name)
    return missing


def claims_completion(message):
    return bool(re.search(
        r"\b(?:concept|outline|story record)\b[^.!?\n]{0,100}\b(?:is|looks|seems|has been) (?:now )?(?:fully developed|complete|completed|ready)\b"
        r"|\ball (?:seven|7) (?:elements|sections) (?:are |have been )?(?:collected|confirmed|complete)"
        r"|\b(?:proceed|move on|continue) to (?:the )?blueprint\b",
        message, re.IGNORECASE,
    ))


def collection_guidance(concept, recover=False):
    missing = missing_fields(concept)
    if missing:
        labels = ", ".join(name.replace("_", " ").title() for name in missing)
        instruction = "Please provide the missing details."
        if recover:
            instruction = "Choose Recover missing drafts from last message to recheck what you sent, or enter the details below."
        return f"Coop, these sections are still empty in Story Record: {labels}. {instruction}"
    pending = []
    for name in CONCEPT_FIELDS:
        if not getattr(concept, name).accepted:
            pending.append(name.replace("_", " ").title())
    if pending:
        if len(pending) == len(CONCEPT_FIELDS):
            return (
                "All seven elements are collected and awaiting confirmation. "
                "Choose Confirm all pending elements to unlock Blueprint, or review them individually first."
            )
        return (
            "All seven elements are collected. Blueprint is locked until you confirm "
            f"the remaining {len(pending)}: " + ", ".join(pending) + ".\n\n"
            "Choose Confirm all pending elements, or open Review collected elements "
            "to check them individually."
        )
    return "All seven Concept elements are confirmed. Choose Continue to Blueprint."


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
    if command in ("no", "no thanks", "discard", "reject", "nie", "odrzucam", "odrzuć",
                   "discard all changes", "leave it as it was", "keep the original version",
                   "keep original version", "keep the original", "zachowaj oryginalną wersję", "odrzuć wszystkie zmiany"):
        return False
    if command in ("let's go with your suggestion", "let's go with that version",
                   "go with your suggestion", "brzmi dobrze idźmy w tę stronę"):
        return True
    return None


# Model prose can discuss a change. Only the application can report a completed decision.
_COMPLETED_DECISION = re.compile(
    r"\b(?:i(?:['’]ve|['’]ll| have)?|we(?:['’]ve|['’]ll| have)?|tars)\s+(?:successfully\s+|now\s+|will\s+)?"
    r"(?:saved|discarded|applied|approved|confirmed|rejected|kept|updated|keep|retain)\b"
    r"|\b(?:proposal|changes?|revision|version|draft|story|record)\s+"
    r"(?:(?:is|are|has been|have been|was|were|now|successfully)\s+)*"
    r"(?:saved|discarded|applied|approved|confirmed|rejected|retained)\b"
    r"|\b(?:is|are) now (?:part of|in|set to)\b|\bnow (?:allows?|features?)\b"
    r"|\b(?:zapisałem|odrzuciłem|zatwierdziłem|zachowałem)\b",
    re.IGNORECASE,
)


# Use complete requests so a mention in a critique or a multi-part recap
# cannot replace the actual answer with a single field.
_RECORD_LABELS = {
    "story_idea": ("story idea", "idea", "premise", "story premise", "pomysł na historię"),
    "genre": ("genre", "story genre", "gatunek"),
    "world": ("world", "setting", "story world", "location", "świat", "miejsce akcji"),
    "main_characters": ("main characters", "characters", "protagonists", "cast", "główni bohaterowie", "postacie"),
    "atmosphere": ("atmosphere", "mood", "tone", "klimat", "atmosfera"),
    "main_conflict": ("main conflict", "central conflict", "conflict", "główny konflikt"),
    "story_direction": ("story direction", "direction", "narrative direction", "kierunek historii"),
}


def requested_record_section(message):
    text = " ".join(message.casefold().strip().rstrip("?.!").split())
    if not text.startswith(("what", "which ", "who ", "where ", "remind ", "tell me ", "show me ",
                            "recall ", "can you ", "could you ", "please ", "coop", "tars",
                            "without changing anything", "przypomnij mi ", "pokaż mi ")):
        return None
    text = re.sub(r"^(?:(?:without changing anything|please|coop|tars)[, ]+)+", "", text)
    text = re.sub(r"^(?:can you |could you )?(?:remind me(?: of| about)?|tell me|show me|recall|przypomnij mi|pokaż mi) ", "", text)
    text = re.sub(r"^(?:what|which|who|where)(?: is| are| was| were|'s)? ", "", text)
    text = re.sub(r"^(?:the |our |my )?(?:current |confirmed |saved |original )?", "", text)
    text = re.sub(r" (?:for (?:the|our) story|in (?:the )?story record)$", "", text)
    text = re.sub(
        r" (?:did |have )?we (?:keep|kept|choose|chose|agree on|agreed on|settle on|"
        r"settled on|decide on|decided on|confirm|confirmed)$", "", text
    )
    for field, labels in _RECORD_LABELS.items():
        if text in labels:
            return field
    return None


def recall_section_text(concept, name):
    """Quote the record itself so a pending replacement cannot become a story fact."""
    section = getattr(concept, name)
    label = name.replace("_", " ").title()
    value = (section.value or "").strip()
    if not value:
        answer = f"{label} has no entry yet, COOP."
    elif section.accepted:
        answer = f"{label} · CONFIRMED\n{value}"
    else:
        answer = f"{label} · AWAITING CONFIRMATION\n{value}"
    if name in concept.pending_changes:
        answer += "\n\nA proposed change to this element is still pending."
    return answer


def review_reply_text(answer, pending):
    if answer.strip() and not _COMPLETED_DECISION.search(answer):
        return answer
    if pending:
        return "The proposal is still open, COOP. Use the review actions to decide what to keep."
    return "Check Story Record for the current state, COOP."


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
    if summary and len(summary) <= 320 and "?" not in summary:
        lines.extend([summary, ""])

    for label, _, proposed in preview:
        if len(preview) <= 2 and len(proposed) <= 100 and "\n" not in proposed:
            lines.append(f"• {label} → {proposed}")
        else:
            lines.append(f"• {label}")

    lines.extend(["", "Would you like to confirm these changes?"])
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
        *, read_connection_factory=get_connection,
    ):
        self.concept_repository = concept_repository
        self.concept_message_repository = concept_message_repository
        self.story_project_repository = story_project_repository
        self.read_connection_factory = read_connection_factory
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

    def _read_concept(self, project_id, user_id, *, include_project=False):
        for attempt in range(2):
            try:
                with closing(self.read_connection_factory()) as connection:
                    connection.set_session(readonly=True, isolation_level="REPEATABLE READ")
                    with connection:
                        project = None
                        if include_project:
                            project = self.story_project_repository.get_by_id_for_user(
                                project_id, user_id, connection=connection
                            )
                            if project is None:
                                raise ValueError("This project is unavailable.")
                            if project.story_id is not None:
                                return project, None, []
                        concept = self.concept_repository.get_by_project_id(
                            project_id, user_id, connection=connection
                        )
                        messages = []
                        if concept is not None:
                            messages = self.concept_message_repository.get_by_concept_id(
                                concept.id, user_id, connection=connection
                            )
                        return project, concept, messages
            except OperationalError as error:
                code = error.pgcode
                transient = code is None or code.startswith("08") or code in ("57P01", "57P02", "57P03")
                if attempt or not transient:
                    raise
                logging.getLogger(__name__).warning("Retrying Concept read after a database connection failure.")

    def get_concept(self, project_id, user_id):
        _, concept, messages = self._read_concept(project_id, user_id)
        return concept, messages

    def load_workspace(self, project_id, user_id):
        return self._read_concept(project_id, user_id, include_project=project_id is not None)

    # --------------------------------------------------------
    # ADD MESSAGE
    # --------------------------------------------------------

    def add_message(self, concept_id, role, content, user_id, connection=None, *, focused_sections=()):

        if not content or not content.strip():
            raise ValueError("Message content cannot be empty.")

        message = ConceptMessage(
            id=str(uuid4()),
            concept_id=concept_id,
            role=role,
            content=content,
            focused_sections=focused_sections,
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
                    origin = "adjustment"
                    if name == "main_characters":
                        origin = "requested"
                    setattr(content, name, ConceptSectionUpdateSchema(
                        value=value, source="user", change_origin=origin))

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

        review_together = bool(concept.pending_changes or response_content.impacts)
        for name in CONCEPT_FIELDS:
            update = getattr(response_content, name)
            section = getattr(concept, name)
            if update and section.value and update.value.strip():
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
                    was_collected = bool(section.value)
                    section.value = new_value
                    section.source = section_update.source
                    section.accepted = bool(was_collected and section_update.accepted)

        concept.update_status()

    # --------------------------------------------------------
    # START CONVERSATION
    # --------------------------------------------------------

    def start_conversation(self, project_id, model, user_id, *, include_focus=False):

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

        answer = response.content.response
        focus = invited_topics(answer.strip())
        focus.update(response.content.focused_sections)
        fields = sorted(focus)
        opening = self._save_exchange(concept, user_id, None, answer, focused_sections=fields)
        if include_focus:
            return opening, fields
        return opening

    def _save_exchange(self, concept, user_id, question, answer, blueprint_proposal=None, *, conversation_only=False, focused_sections=()):
        # Keep network calls outside this transaction. A failed answer leaves no partial turn.
        connection = get_connection()
        try:
            with connection:
                if not conversation_only:
                    if blueprint_proposal is None:
                        self.concept_repository.save(concept, user_id, connection)
                    else:
                        self.concept_repository.save(
                            concept, user_id, connection, blueprint_proposal=blueprint_proposal
                        )
                if question is not None:
                    self.add_message(concept.id, "user", question, user_id, connection)
                return self.add_message(
                    concept.id, "assistant", answer, user_id, connection,
                    focused_sections=focused_sections,
                )
        finally:
            connection.close()

    # --------------------------------------------------------
    # PROCESS MESSAGE
    # --------------------------------------------------------

    def keep_original_element(self, project_id, user_id, revision, key, model):
        """Keep the original in the draft and flag dependencies before approval."""
        concept = deepcopy(self.concept_repository.get_by_project_id(project_id, user_id))
        if not concept or concept.revision != revision or not concept.pending_changes:
            raise ValueError("The proposal changed. Review the current version first.")
        pending = concept.pending_changes
        blueprint = None
        if self.blueprint_repository is not None:
            blueprint = self.blueprint_repository.get_by_project_id(project_id, user_id)
        plan = pending.get("blueprint")
        if plan and (blueprint is None or plan["revision"] != blueprint.revision):
            raise ValueError("The Blueprint changed. Review the latest version first.")

        if key == "undo":
            if not pending.get("_undo_keep"):
                raise ValueError("This decision has already been superseded.")
            concept.pending_changes = pending["_undo_keep"]
            concept.update_status()
            note = "Previous proposal restored. Nothing has been applied."
            self._save_exchange(concept, user_id, "Undo my decision", note)
            return note
        if pending.get("_dependency"):
            raise ValueError("Resolve the current dependency before keeping another original.")
        previous = deepcopy(pending)
        previous.pop("_undo_keep", None)
        area, _, field = key.partition(".")
        if area == "concept" and field in CONCEPT_FIELDS and field in pending:
            del pending[field]
        elif area == "blueprint" and plan and field in plan["changes"]:
            # Preserve the revision even for an empty plan to prevent automatic mirroring.
            del plan["changes"][field]
            plan.get("previous", {}).pop(field, None)
        else:
            raise ValueError("This element is no longer pending.")
        if not any(name in pending for name in CONCEPT_FIELDS) and not (plan and plan["changes"]):
            raise ValueError("Use Keep original version to discard the last suggestion.")

        findings = [ConceptImpactSchema(**item) for item in pending.get("_impact", [])]
        pending["_impact"] = [item for item in pending.get("_impact", []) if item["section"] != key]
        if key in pending.get("_adjustments", []):
            pending["_adjustments"].remove(key)
        pending.setdefault("_kept", []).append(key)
        check = self.concept_ai_service.check_resolution(concept, blueprint, pending, findings, model, user_id)
        if not check.consistent or not check.preserves_intent:
            pending["_dependency"] = check.explanation or "Related elements need revision."
        pending["_undo_keep"] = previous
        concept.update_status()
        note = "Original kept for this element. The remaining proposal is still open."
        if pending.get("_dependency"):
            note += " Related elements need revision before approval."
        self._save_exchange(concept, user_id, "Keep original for " + key, note)
        return note

    def resolve_automatically(self, project_id, user_id, revision, model):
        """Prepare and verify a draft. Only an author decision can commit it."""
        concept = self.concept_repository.get_by_project_id(project_id, user_id)
        if not concept or concept.revision != revision or not concept.pending_changes:
            raise ValueError("The proposal changed. Review the current version first.")
        pending = concept.pending_changes
        blueprint = None
        if self.blueprint_repository is not None:
            blueprint = self.blueprint_repository.get_by_project_id(project_id, user_id)
        plan = pending.get("blueprint")
        if plan and (blueprint is None or plan["revision"] != blueprint.revision):
            raise ValueError("The Blueprint changed. Review the latest version first.")
        candidate = ConceptResponseSchema(response="", impacts=pending.get("_impact", []))
        if blueprint is None:
            candidate.impacts = [item for item in candidate.impacts if item.section.startswith("concept.")]
        for field in CONCEPT_FIELDS:
            if field in pending:
                origin = "requested"
                if "concept." + field in pending.get("_adjustments", []):
                    origin = "adjustment"
                setattr(candidate, field, ConceptSectionUpdateSchema(
                    change_origin=origin,
                    value=pending[field]["value"], source=pending[field].get("source", "ai")))
        if plan:
            candidate.blueprint_updates = ConceptBlueprintUpdatesSchema(**plan["changes"])
        result = self.concept_ai_service.repair_proposal(concept, blueprint, candidate, model, user_id)
        if result.question:
            return ("question", result.question, [])
        proposed = deepcopy(pending)
        proposed.pop("_dependency", None)
        proposed.pop("_undo_keep", None)
        kept = pending.get("_kept", [])
        for field in CONCEPT_FIELDS:
            if "concept." + field in kept:
                continue
            update = getattr(result, field)
            if update is None:
                continue
            value = update.strip()
            old = getattr(concept, field).value or ""
            if not old.strip() and field not in pending:
                continue
            if not value or (field in pending and value == old):
                raise ValueError("The revision dropped a requested change. Please clarify your intent.")
            if value != old and value != pending.get(field, {}).get("value"):
                proposed[field] = {"previous": old, "value": value, "source": "ai"}
                if field not in pending:
                    adjustments = proposed.setdefault("_adjustments", [])
                    key = "concept." + field
                    if key not in adjustments:
                        adjustments.append(key)
        if blueprint is not None:
            linked = proposed.setdefault("blueprint", {"revision": blueprint.revision, "previous": {}, "changes": {}})
            if result.blueprint_updates:
                for field, value in result.blueprint_updates.model_dump(exclude_none=True).items():
                    if "blueprint." + field in kept:
                        continue
                    old = getattr(blueprint, field).value
                    if not format_value(old).strip() and field not in linked["changes"]:
                        continue
                    validate_section_value(field, value)
                    if value == old and field in linked["changes"]:
                        raise ValueError("A requested Blueprint change was lost. Review the proposal.")
                    if value != old:
                        linked["changes"][field] = value
                        linked["previous"][field] = format_value(old)
            if not linked["changes"] and not plan:
                proposed.pop("blueprint")

        # Model suggestions cannot introduce a document that does not exist.
        findings = result.impacts
        if blueprint is None:
            findings = [item for item in findings if item.section.startswith("concept.")]
            proposed["_impact"] = [item.model_dump() for item in candidate.impacts]
        if not pending.get("_dependency") and concept_proposal_preview(proposed) == concept_proposal_preview(pending):
            for impact in candidate.impacts:
                if impact.is_conflict or impact.open_question:
                    return ("question", impact.open_question or impact.reason, [])
        check = self.concept_ai_service.check_resolution(concept, blueprint, proposed, findings, model, user_id)
        if not check.consistent or not check.preserves_intent:
            raise ValueError("The proposed fix needs further review. " + check.explanation)
        # The editor can repeat the original conflict even after correcting its text.
        # Only the independent audit of the merged draft can clear that finding.
        scope = ConceptResponseSchema(response="")
        self._ensure_world_impact(proposed, scope)
        impacts = candidate.impacts + findings + scope.impacts
        proposed["_impact"] = []
        levels = {}
        causes = {}
        for impact in impacts:
            area, _, field = impact.section.partition(".")
            if (area == "concept" and field in CONCEPT_FIELDS) or (
                blueprint is not None and area == "blueprint" and field in BLUEPRINT_SECTIONS
            ):
                levels[impact.section] = max(levels.get(impact.section, ""), impact.level)
                causes.setdefault(impact.section, []).extend(impact.depends_on)
        proposal_keys = set(levels)
        for field in CONCEPT_FIELDS:
            if field in proposed:
                proposal_keys.add("concept." + field)
        for field in proposed.get("blueprint", {}).get("changes", {}):
            proposal_keys.add("blueprint." + field)
        proposal_keys.difference_update(kept)
        for section, level in levels.items():
            sources = []
            for source in causes[section]:
                if source != section and source in proposal_keys and source not in sources:
                    sources.append(source)
            verified = ConceptImpactSchema(section=section, level=level, depends_on=sources,
                                           is_change_scope=True, reason=check.explanation)
            proposed["_impact"].append(verified.model_dump())
        concept.pending_changes = proposed
        concept.update_status()
        note = "I prepared a revised proposal. Nothing has been saved to Story Record, COOP."
        self._save_exchange(concept, user_id, "Resolve automatically", note)
        return ("resolved", note)

    def process_message(self, project_id, user_message, model, user_id, visible_revision=None, review_context=None, recover=False):

        concept, messages = self.get_concept(
            project_id=project_id,
            user_id=user_id,
        )

        if concept is None:
            raise ValueError("Concept not found or does not belong to this user.")

        if not user_message or not user_message.strip():
            raise ValueError("Message content cannot be empty.")

        if visible_revision is not None and visible_revision != concept.revision:
            raise ValueError("Your Concept changed. Check the latest version first.")

        # Navigation and selecting a suggestion never imply permission to save.
        can_commit = bool(review_context and review_context.startswith("ready."))
        structural = any(item.get("level") == "III" for item in concept.pending_changes.get("_impact", []))
        if not review_context and not structural:
            can_commit = True
        if concept.pending_changes:
            decision = concept_change_decision(user_message)
            # A named original can be kept when it is the one affected Concept section.
            if decision is None:
                changes = [name for name in CONCEPT_FIELDS if name in concept.pending_changes]
                if len(changes) == 1 and not concept.pending_changes.get("blueprint"):
                    current = getattr(concept, changes[0]).value or ""
                    normalized = user_message.strip().casefold().rstrip(".!")
                    if current and normalized == "zostańmy jednak przy " + current.casefold():
                        decision = False
            # A short reply answers the open creative question. The terminal translates
            # an explicit discard button into "discard" outside clarification mode.
            if review_context and review_context.startswith(("clarify.", "clarify ")):
                decision = None
            if decision and not can_commit:
                if review_context is None:
                    return "accept_all"
                if review_context.startswith("item "):
                    return "apply"
                if review_context.startswith("alert.") and "accept_all" not in review_context:
                    return "inspect"
                return "accept_all"
            if decision is not None:
                self.resolve_pending_changes(
                    project_id, user_id, visible_revision, decision, user_message=user_message, model=model
                )
                return None

        # Handle a read before interpreting generated prose as a decision or a new draft.
        field = requested_record_section(user_message)
        if field and not recover:
            answer = recall_section_text(concept, field)
            self._save_exchange(concept, user_id, user_message, answer, conversation_only=True)
            if concept.pending_changes:
                return ("review_reply", answer)
            content = ConceptResponseSchema(response=answer, discussion_only=True)
            return AIResponse(content=content, model=model)

        blueprint = None
        if self.blueprint_repository is not None:
            blueprint = self.blueprint_repository.get_by_project_id(project_id, user_id)
        response = self.concept_ai_service.generate_response(
            concept=concept,
            conversation_history=messages,
            blueprint=blueprint,
            review_context=review_context,
            user_message=user_message,
            model=model,
            user_id=user_id,
        )

        content = response.content
        if concept.pending_changes and content.discussion_only:
            answer = review_reply_text(content.response, pending=True)
            self._save_exchange(concept, user_id, user_message, answer, conversation_only=True)
            return ("review_reply", answer)

        # A model can supply a decision menu while omitting its boolean flag.
        if content.clarification_options:
            content.needs_clarification = True
        missing_before = missing_fields(concept)
        omitted = []
        if not concept.pending_changes and not content.needs_clarification:
            for name in missing_before:
                update = getattr(content, name)
                if update and update.value.strip():
                    continue
                label = name.replace("_", " ")
                heading = rf"(?im)^\s*(?:\d+[.)]\s*)?{label}\s*(?::|$)"
                if claims_completion(content.response) or re.search(heading, user_message):
                    omitted.append(name)
        retry = None
        if omitted and not recover:
            try:
                retry = self.concept_ai_service.generate_response(
                    concept=concept, conversation_history=messages, blueprint=blueprint,
                    user_message=user_message, model=model, user_id=user_id, retry_fields=omitted,
                )
            except Exception as error:
                # Preserve the original turn and any successfully extracted fields.
                logging.getLogger(__name__).warning("Draft retry failed (%s)", type(error).__name__)
        if retry is not None:
            for name in CONCEPT_FIELDS:
                update = getattr(retry.content, name)
                if name not in omitted or not update or not update.value.strip():
                    setattr(retry.content, name, getattr(content, name))
            retry.content.blueprint_updates = content.blueprint_updates
            retry.content.character_rename = content.character_rename
            if not retry.content.impacts:
                retry.content.impacts = content.impacts
            response = retry
            content = response.content
        # A level I advisory must identify a question the author still needs to answer.
        self._filter_advisories(content)
        fills_empty_sections = False
        changes_existing_section = False
        for name in CONCEPT_FIELDS:
            update = getattr(content, name)
            if update is not None and update.value.strip():
                section = getattr(concept, name)
                if section.value:
                    if update.value.strip() != section.value:
                        changes_existing_section = True
                else:
                    fills_empty_sections = True
        if fills_empty_sections and not changes_existing_section and not concept.pending_changes:
            conflicts = []
            for impact in content.impacts:
                if impact.is_conflict or (impact.dimension and impact.reason.strip()):
                    conflicts.append(impact)
            content.impacts = conflicts
        self._complete_character_rename(concept, blueprint, content)
        if review_context and content.review_action and not content.blueprint_updates and not content.needs_clarification:
            has_edits = False
            for name in CONCEPT_FIELDS:
                if getattr(content, name):
                    has_edits = True
            if not has_edits and content.review_action in ("inspect", "review"):
                return content.review_action

        review_needed = bool(content.impacts)
        if blueprint is not None and content.blueprint_updates is not None:
            for name, value in content.blueprint_updates.model_dump(exclude_none=True).items():
                if value != getattr(blueprint, name).value:
                    review_needed = True
                    break
        for name in CONCEPT_FIELDS:
            update = getattr(content, name)
            section = getattr(concept, name)
            if update and section.value:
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
            if content.clarification_options:
                content.needs_clarification = True
            # An explicit empty assessment clears a superseded warning.
            if "impacts" not in content.model_fields_set:
                content.impacts = candidate.impacts
            self._filter_advisories(content)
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
                draft = getattr(candidate, name)
                reviewed = getattr(content, name)
                if reviewed is None:
                    setattr(content, name, draft)
                elif draft is not None and draft.change_origin:
                    reviewed.change_origin = draft.change_origin
                elif draft is None and name not in concept.pending_changes and not reviewed.change_origin:
                    reviewed.change_origin = "adjustment"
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
            content.response = review_reply_text(content.response, bool(concept.pending_changes))
            if concept.pending_changes:
                # The author can continue discussing the existing draft while this choice is open.
                self._save_exchange(concept, user_id, user_message, content.response, conversation_only=True)
                return ("question", content.response, content.clarification_options[:3])
            concept.update_status()
            self._save_exchange(concept, user_id, user_message, content.response)
            return response

        blueprint_changes = {}
        if blueprint is not None and content.blueprint_updates is not None:
            for name, value in content.blueprint_updates.model_dump(exclude_none=True).items():
                validate_section_value(name, value)
                if value != getattr(blueprint, name).value:
                    blueprint_changes[name] = value

        previous_changes = self._stage_proposal(
            concept, blueprint, content, blueprint_changes, review_needed,
            recover, missing_before, model, user_id,
        )

        answer = response.content.response
        focused_sections = ()
        if previous_changes and concept.pending_changes == previous_changes:
            answer = review_reply_text(answer, pending=True)
            self._save_exchange(concept, user_id, user_message, answer, conversation_only=True)
            return ("review_reply", answer)
        if concept.pending_changes and concept.pending_changes != previous_changes:
            self._record_proposal_metadata(concept, content, previous_changes)
            answer = concept_proposal_message(concept.pending_changes, answer)
            self.concept_repository.ensure_pending_change_storage()
        elif not concept.pending_changes:
            missing_after = missing_fields(concept)
            if recover or (missing_before and not missing_after):
                answer = collection_guidance(concept)
            elif claims_completion(answer):
                answer = collection_guidance(concept)
            elif set(omitted).intersection(missing_after):
                # Only ask for entries that failed extraction, not every open topic.
                failed = []
                for field in omitted:
                    if field in missing_after:
                        failed.append(field)
                labels = ", ".join(field.replace("_", " ").title() for field in failed)
                answer = f"I couldn't capture {labels} in Story Record, COOP. Could you resend just that part?"
                response.content.focused_sections = failed
                focused_sections = failed
            elif not review_context and not previous_changes:
                added = []
                for field in missing_before:
                    if field not in missing_after:
                        added.append(field)
                answer = collection_reply(
                    response.content, messages, user_message, added, missing_after, rng=random,
                )
                if (added or answer != response.content.response) and missing_after and not response.content.discussion_only:
                    focused_sections = response.content.focused_sections

        answer = review_reply_text(answer, bool(concept.pending_changes))
        response.content.response = answer
        if focused_sections:
            self._save_exchange(concept, user_id, user_message, answer, focused_sections=focused_sections)
        else:
            self._save_exchange(concept, user_id, user_message, answer)
        return response

    def _stage_proposal(self, concept, blueprint, content, blueprint_changes,
                        review_needed, recover, missing_before, model, user_id):
        """Apply collection updates or stage a combined Concept and Blueprint draft."""
        if recover:
            for name in CONCEPT_FIELDS:
                if name not in missing_before:
                    setattr(content, name, None)
            blueprint_changes.clear()
        previous_changes = deepcopy(concept.pending_changes)
        kept = previous_changes.get("_kept", [])
        for key in kept:
            area, _, field = key.partition(".")
            if area == "concept":
                setattr(content, field, None)
            else:
                blueprint_changes.pop(field, None)
        if blueprint is None or (not review_needed and not blueprint_changes and not concept.pending_changes):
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

        if kept:
            # Merge partial manual revisions without dropping other pending sections.
            merged = deepcopy(previous_changes)
            for name in CONCEPT_FIELDS:
                if name in concept.pending_changes:
                    merged[name] = concept.pending_changes[name]
            plan = concept.pending_changes.get("blueprint")
            if plan:
                old_plan = merged.setdefault("blueprint", deepcopy(plan))
                if old_plan["revision"] != plan["revision"]:
                    raise ValueError("The Blueprint changed. Review the latest version first.")
                for group in ("changes", "previous"):
                    old_plan[group].update(plan[group])
            concept.pending_changes = merged
            if merged != previous_changes:
                merged.pop("_undo_keep", None)
                merged.pop("_dependency", None)
                check = self.concept_ai_service.check_resolution(
                    concept, blueprint, merged, content.impacts, model, user_id)
                if not check.consistent or not check.preserves_intent:
                    merged["_dependency"] = check.explanation or "Related elements need revision."

        return previous_changes

    def _record_proposal_metadata(self, concept, content, previous_changes):
        """Record why each section changed and the evidence needed for review."""
        # Keep provenance across partial edits, including AI rewrites of requested text.
        adjustments = []
        for name in CONCEPT_FIELDS:
            if name not in concept.pending_changes:
                continue
            key = "concept." + name
            update = getattr(content, name)
            linked = key in previous_changes.get("_adjustments", [])
            if update and update.change_origin and update.value.strip() == concept.pending_changes[name]["value"]:
                linked = update.change_origin == "adjustment"
            if linked:
                adjustments.append(key)
        if adjustments:
            concept.pending_changes["_adjustments"] = adjustments
        else:
            concept.pending_changes.pop("_adjustments", None)
        self._ensure_world_impact(concept.pending_changes, content)
        concept.pending_changes["_impact"] = []
        for impact in content.impacts:
            concept.pending_changes["_impact"].append(impact.model_dump())

    @staticmethod
    def _filter_advisories(content):
        findings = []
        for impact in content.impacts:
            if not impact.reason.strip():
                continue
            if impact.level == "I" and not impact.is_conflict and not impact.is_change_scope:
                if not impact.dimension or not (impact.open_question or "").strip():
                    continue
            findings.append(impact)
        content.impacts = findings

    @staticmethod
    def _ensure_world_impact(pending_changes, content):
        """Report observed scope when the review omits an established World edit."""
        world = pending_changes.get("world")
        if not world or not world.get("previous"):
            return
        if any(impact.section == "concept.world" for impact in content.impacts):
            return

        previous = world["previous"]
        rename = content.character_rename
        if rename and rename.old_name.strip() and rename.new_name.strip():
            pattern = r"(?<!\w)" + re.escape(rename.old_name.strip()) + r"(?!\w)"
            previous = re.sub(pattern, lambda match: rename.new_name.strip(), previous, flags=re.IGNORECASE)
        if re.findall(r"\w+", previous.casefold()) == re.findall(r"\w+", world["value"].casefold()):
            return

        linked_sections = []
        for label, old_value, new_value in concept_proposal_preview(pending_changes):
            if label != "Concept · World" and old_value and old_value != new_value:
                linked_sections.append(label.removeprefix("Concept · ").replace("Blueprint · ", "Blueprint "))
        level = "I"
        reason = "This proposal revises the established World. Review the setting change before applying it."
        if linked_sections:
            level = "II"
            reason = (
                "The proposed World revision also includes updates to "
                + ", ".join(linked_sections)
                + ". Review those changes together before applying them."
            )
        content.impacts.append(ConceptImpactSchema(
            section="concept.world", level=level, reason=reason, is_change_scope=True,
        ))

    def confirm_collected_sections(self, project_id, user_id, revision, names, model):
        """Accept only the displayed, non-empty version of each selected section."""
        concept = self.concept_repository.get_by_project_id(project_id, user_id)
        if concept is None or concept.revision != revision or concept.pending_changes:
            raise ValueError("The Concept changed. Review the current sections first.")
        if not names:
            raise ValueError("Choose a valid section.")
        for name in names:
            if name not in CONCEPT_FIELDS:
                raise ValueError("Choose a valid section.")
        for name in names:
            value = getattr(concept, name).value
            if not isinstance(value, str) or not value.strip():
                raise ValueError("An empty section cannot be confirmed.")
        for name in names:
            getattr(concept, name).accepted = True
        concept.update_status()
        answer = self._confirmation_reply(concept, names, model, user_id)
        self._save_exchange(concept, user_id, "Confirm collected sections", answer)

    def _confirmation_reply(self, concept, names, model, user_id, revised=False, blueprint_updated=False):
        missing = []
        for name in CONCEPT_FIELDS:
            section = getattr(concept, name)
            if not section.value or not section.value.strip():
                missing.append(name.replace("_", " ").title())

        labels = [name.replace("_", " ").title() for name in names]
        saved = "your Concept"
        if len(labels) == 1:
            saved = labels[0]
        elif len(labels) == 2:
            saved = " and ".join(labels)
        elif len(labels) > 2:
            saved = f"all {len(labels)} selected elements"
        if blueprint_updated:
            answer = "Confirmed, Coop. I updated your Blueprint for review."
            if labels:
                answer = f"Confirmed, Coop. I updated {saved} and your Blueprint for review."
        elif revised:
            answer = f"Confirmed, Coop. I updated {saved}."
        else:
            answer = f"Confirmed, Coop. I saved {saved}."
        if missing and not model:
            return answer + f" What should we establish about {missing[0]} next?"
        if missing:
            question = ""
            try:
                history = self.concept_message_repository.get_by_concept_id(
                    concept_id=concept.id, user_id=user_id
                )
                question = self.concept_ai_service.confirmation_question(
                    concept, history, answer, labels, missing, model, user_id
                )
            except Exception as error:
                # Optional dialogue must never prevent an explicit confirmation.
                logging.getLogger(__name__).warning(
                    "Concept follow-up unavailable (%s)", type(error).__name__
                )
            if not question:
                question = f"What should we establish about {missing[0]} next?"
            answer += " " + question
        else:
            answer += " " + collection_guidance(concept)
        return answer

    def resolve_pending_changes(self, project_id, user_id, revision, confirmed, user_message=None, model=None):
        concept = self.concept_repository.get_by_project_id(project_id, user_id)
        if concept is None or concept.revision != revision or not concept.pending_changes:
            raise ValueError("The proposal changed. Review the current proposal first.")

        blueprint_proposal = None
        if confirmed:
            if concept.pending_changes.get("_dependency"):
                raise ValueError("Resolve the remaining dependency before confirming.")
            blueprint_proposal = concept.pending_changes.get("blueprint")
            changed_names = []
            for name in CONCEPT_FIELDS:
                change = concept.pending_changes.get(name)
                if change:
                    changed_names.append(name)
                    section = getattr(concept, name)
                    section.value = change["value"]
                    section.source = change["source"]
                    section.accepted = True
            question = "Confirm Concept changes"
        else:
            question = "Discard Concept changes"
            answer = "I discarded the proposal and kept your confirmed Concept."

        concept.pending_changes.clear()
        concept.update_status()
        if confirmed:
            answer = self._confirmation_reply(
                concept, changed_names, model, user_id,
                revised=True, blueprint_updated=blueprint_proposal is not None,
            )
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
    for name in CONCEPT_FIELDS:
        question = "Remind me of our " + name.replace("_", " ") + "."
        result = requested_record_section(question)
        print("Recall request:", question, result)
        assert result == name

    for question in ("World", "How does the setting affect the conflict?", "Recap the premise, setting and cast.",
                     "Change the genre", "What if the world were different?"):
        result = requested_record_section(question)
        print("Conversational request:", question, result)
        assert result is None

    for name in CONCEPT_FIELDS:
        record = deepcopy(draft)
        section = getattr(record, name)
        record.pending_changes[name] = {"value": "A competing suggestion"}
        for value, accepted, expected in (
            ("", False, "no entry yet"),
            ("Fantasy", False, "AWAITING CONFIRMATION"),
            ("Fantasy", True, "CONFIRMED"),
        ):
            section.value = value
            section.accepted = accepted
            reply = recall_section_text(record, name)
            print("Recall", name, reply)
            assert expected in reply and value in reply
            assert "still pending" in reply and "competing suggestion" not in reply

    unconfirmed = deepcopy(draft)
    for name in CONCEPT_FIELDS:
        getattr(unconfirmed, name).accepted = False
    guidance = collection_guidance(unconfirmed)
    print("All seven awaiting confirmation:", guidance)
    assert "awaiting confirmation" in guidance and "remaining" not in guidance

    draft.revision = "original"
    draft.update_status()

    repository = MagicMock()
    repository.get_by_project_id.return_value = draft
    coauthor = MagicMock()
    local_service = ConceptService(repository, MagicMock(), MagicMock(), coauthor, read_connection_factory=MagicMock())
    local_service._save_exchange = MagicMock()
    isolated = deepcopy(local_service)
    batch = isolated.concept_repository.get_by_project_id.return_value
    batch.pending_changes = {
        "genre": {"value": "Noir"}, "world": {"value": "Island"},
        "blueprint": {"revision": "plan", "previous": {"genre": "Fantasy"}, "changes": {"genre": "Noir"}},
    }
    isolated.blueprint_repository = MagicMock()
    isolated.blueprint_repository.get_by_project_id.return_value.revision = "plan"
    audit = isolated.concept_ai_service.check_resolution.return_value
    audit.consistent = False
    audit.preserves_intent = True
    audit.explanation = "Check the island."
    isolated.keep_original_element("project", "user", "original", "concept.world", "test")
    blocked = isolated._save_exchange.call_args.args[0]
    assert blocked.pending_changes["_dependency"] == audit.explanation
    assert blocked.pending_changes["_kept"] == ["concept.world"]
    isolated.concept_repository.get_by_project_id.return_value = blocked
    try:
        isolated.resolve_pending_changes("project", "user", "original", True)
        raise AssertionError("Inconsistent draft saved")
    except ValueError as error:
        print("Blocked partial draft", error)
    isolated.keep_original_element("project", "user", "original", "undo", "test")
    assert isolated._save_exchange.call_args.args[0].pending_changes == batch.pending_changes
    isolated.concept_repository.get_by_project_id.return_value = batch
    audit.consistent = True
    for target in ("concept.world", "blueprint.genre"):
        isolated.keep_original_element("project", "user", "original", target, "test")
        staged = isolated._save_exchange.call_args.args[0]
        print("Kept original", target, staged.pending_changes)
        assert staged.world.value == "Fantasy" and staged.world.accepted
        assert ("world" in staged.pending_changes) == (target != "concept.world")
        assert bool(staged.pending_changes["blueprint"]["changes"]) == (target != "blueprint.genre")
        assert staged.pending_changes["blueprint"]["revision"] == "plan"
        assert staged.pending_changes["genre"]["value"] == "Noir"

    # Reproduce a final message acknowledged in prose but missing its field updates.
    final_fields = {
        "atmosphere": "Silent and cold.",
        "main_conflict": "The island is sinking.",
        "story_direction": "The villagers escape by boat.",
    }
    isolated = deepcopy(local_service)
    island = Concept("concept", "project")
    isolated.concept_repository.get_by_project_id.return_value = island
    isolated.concept_message_repository.get_by_concept_id.return_value = []
    empty = ConceptResponseSchema(response="What genre works here?")
    isolated.concept_ai_service.generate_response.return_value = SimpleNamespace(content=empty)
    result = isolated.process_message("project", "Main Conflict: The island is sinking.", "test", "user")
    print("Omitted draft", result.content.response)
    assert result.content.focused_sections == ["main_conflict"]
    assert "Main Conflict" in result.content.response and "Genre" not in result.content.response

    stale_reply = "I've captured the details. The concept for Mira is now fully developed."
    assert claims_completion(stale_reply)
    for recover in (False, True):
        isolated = deepcopy(local_service)
        island = deepcopy(draft)
        for field in final_fields:
            getattr(island, field).value = None
            getattr(island, field).accepted = False
        island.update_status()
        isolated.concept_repository.get_by_project_id.return_value = island
        isolated.concept_message_repository.get_by_concept_id.return_value = []
        updates = ConceptResponseSchema(response=stale_reply)
        for field, value in final_fields.items():
            setattr(updates, field, ConceptSectionUpdateSchema(value=value, source="user"))
        replies = []
        if not recover:
            replies.append(SimpleNamespace(content=ConceptResponseSchema(response=stale_reply)))
        replies.append(SimpleNamespace(content=updates))
        isolated.concept_ai_service.generate_response.side_effect = replies
        isolated.process_message("project", "Complete the island story", "test", "user", "original", recover=recover)
        answer = isolated._save_exchange.call_args.args[3]
        print("Recovered drafts:", recover, answer)
        assert "remaining 3" in answer and "Confirm all pending elements" in answer
        assert "fully developed" not in answer and island.status == "In Progress"
        assert not missing_fields(island) and island.world.accepted
        isolated.confirm_collected_sections("project", "user", "original", ["atmosphere"], "test")
        assert "remaining 2" in isolated._save_exchange.call_args.args[3]
        isolated.confirm_collected_sections("project", "user", "original", ["main_conflict", "story_direction"], "test")
        assert island.status == "Ready" and "Continue to Blueprint" in isolated._save_exchange.call_args.args[3]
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
    assert "Would you like to confirm" in response.response
    assert "Fantasy" not in response.response
    assert draft.genre.value == "Fantasy"
    assert draft.status == "In Progress"

    # Filling an empty section keeps prior facts and only stages real conflicts.
    for conflict in (False, True):
        probe = Concept("isolated", "isolated-project")
        probe.world.value = "Orra has no sunlight."
        probe.world.accepted = True
        probe.revision = "probe"
        isolated = deepcopy(local_service)
        isolated.concept_repository.get_by_project_id.return_value = probe
        isolated.concept_message_repository.get_by_concept_id.return_value = []
        value = "Dark and mysterious."
        if conflict:
            value = "A bright sunlit city."
        response_data = ConceptResponseSchema(
            response="Understood, Coop.",
            atmosphere=ConceptSectionUpdateSchema(value=value, source="user"),
            impacts=[{"section": "concept.world", "level": "II",
                      "reason": "Check the world.", "is_conflict": conflict}],
        )
        isolated.concept_ai_service.generate_response.return_value = SimpleNamespace(content=response_data)
        isolated.process_message("isolated-project", value, "test", "user", "probe")
        print("Empty section conflict:", conflict, "pending:", bool(probe.pending_changes))
        assert bool(probe.pending_changes) == conflict
        if conflict:
            assert probe.atmosphere.value is None
            assert probe.pending_changes["atmosphere"]["value"] == value
        else:
            assert probe.atmosphere.value == value
            assert not probe.atmosphere.accepted
        assert probe.world.value == "Orra has no sunlight."

    # Confirm one collected section and refuse empty, stale or pending changes.
    collected = Concept("collected", "isolated-project")
    collected.revision = "collected-r1"
    collected.world.value = "Orra is a city on Earth."
    isolated = deepcopy(local_service)
    isolated.concept_repository.get_by_project_id.return_value = collected
    from .coauthor_concept_service import ConceptAIService
    provider = MagicMock()
    usage = MagicMock()
    isolated.concept_ai_service = ConceptAIService(provider, usage)
    previous = "Got it, Coop. We still need the cast and conflict. Who lives in Orra?"
    history = [SimpleNamespace(role="assistant", content=previous)]
    isolated.concept_message_repository.get_by_concept_id.return_value = history
    follow_up = "Who in Orra has the most to lose?"
    provider.generate.return_value.content = follow_up
    isolated.confirm_collected_sections("isolated-project", "user", "collected-r1", ["world"], "test")
    print("World confirmed:", collected.world.accepted)
    assert collected.world.accepted and collected.status == "In Progress"
    answer = isolated._save_exchange.call_args.args[3]
    print("Contextual continuation:", answer)
    assert answer == "Confirmed, Coop. I saved World. " + follow_up
    prompt = provider.generate.call_args.kwargs["messages"]
    assert prompt[-2]["content"] == previous
    assert "World: Orra is a city on Earth." in prompt[-1]["content"]
    assert "I saved World." in prompt[-1]["content"]
    assert usage.record_usage.call_count == 1
    for revision, names in (("stale", ["world"]), ("collected-r1", ["genre"])):
        try:
            isolated.confirm_collected_sections("isolated-project", "user", revision, names, "test")
        except ValueError as error:
            print("Refused confirmation:", error)
        else:
            raise AssertionError("Invalid confirmation was accepted.")

    # All seven non-empty sections can be confirmed as one decision.
    complete = Concept("complete", "isolated-project")
    complete.revision = "all-r1"
    for name in CONCEPT_FIELDS:
        getattr(complete, name).value = "Collected " + name
    history.append(SimpleNamespace(role="user", content="Ada could lose her maps."))
    provider.generate.return_value.content = previous
    isolated.confirm_collected_sections("isolated-project", "user", "collected-r1", ["world"], "test")
    answer = isolated._save_exchange.call_args.args[3]
    print("Repeated paragraph rejected:", answer)
    assert previous not in answer and answer.count("?") == 1
    assert provider.generate.call_args.kwargs["messages"][-2]["content"] == history[-1].content
    partial = Concept("partial", "isolated-project")
    partial.revision = "partial-r1"
    partial.story_idea.value = "Orra rearranges itself every dawn."
    partial.genre.value = "Mystery"
    isolated.concept_repository.get_by_project_id.return_value = partial
    provider.generate.return_value.content = "When Orra shifts at dawn, what stays in place?"
    isolated.confirm_collected_sections(
        "isolated-project", "user", "partial-r1", ["story_idea", "genre"], "test"
    )
    answer = isolated._save_exchange.call_args.args[3]
    print("Partial bulk confirmation:", answer)
    assert "I saved Story Idea and Genre." in answer and answer.endswith("in place?")
    assert "Missing areas: World, Main Characters" in provider.generate.call_args.kwargs["messages"][-1]["content"]
    partial.story_idea.accepted = False
    partial.pending_changes = {"genre": {"value": "Horror", "source": "user"}}
    provider.generate.return_value.content = "What makes dawn in Orra terrifying?"
    isolated.process_message("isolated-project", "confirm", "test", "user", "partial-r1", "ready.")
    answer = isolated._save_exchange.call_args.args[3]
    print("Revised genre with missing sections:", answer)
    assert answer == "Confirmed, Coop. I updated Genre. What makes dawn in Orra terrifying?"
    assert partial.genre.accepted and not partial.story_idea.accepted and not partial.pending_changes
    request = provider.generate.call_args.kwargs
    assert request["model"] == "test" and "Genre: Horror" in request["messages"][-1]["content"]
    isolated.concept_repository.get_by_project_id.return_value = collected
    provider.generate.side_effect = TimeoutError()
    collected.genre.value = "Mystery"
    isolated.confirm_collected_sections("isolated-project", "user", "collected-r1", ["genre"], "test")
    print("Saved despite timeout:", isolated._save_exchange.call_args.args[3])
    assert collected.genre.accepted and "I saved Genre." in isolated._save_exchange.call_args.args[3]
    collected.genre.value = None
    collected.genre.accepted = False
    isolated.concept_ai_service = MagicMock()
    isolated.concept_repository.get_by_project_id.return_value = complete
    isolated.confirm_collected_sections("isolated-project", "user", "all-r1", ["world"], "test")
    print("Review remaining drafts:", isolated._save_exchange.call_args.args[3])
    assert "Review collected elements" in isolated._save_exchange.call_args.args[3]
    isolated.confirm_collected_sections("isolated-project", "user", "all-r1", list(CONCEPT_FIELDS), "test")
    isolated.concept_ai_service.confirmation_question.assert_not_called()
    print("Complete Concept:", complete.status)
    assert complete.status == "Ready"
    assert "Continue to Blueprint" in isolated._save_exchange.call_args.args[3]
    isolated.concept_repository.get_by_project_id.return_value = collected

    # A setting change is staged together with its consequences immediately.
    isolated.concept_message_repository.get_by_concept_id.return_value = []
    world_change = ConceptResponseSchema(
        response="That changes the setting, Coop.",
        world=ConceptSectionUpdateSchema(value="Orra is on Europa.", source="user"),
        story_idea=ConceptSectionUpdateSchema(value="Orra shifts on Europa.", source="ai", change_origin="adjustment"),
        impacts=[{"section": "concept.world", "level": "III", "reason": "The setting changes."}],
    )
    isolated.concept_ai_service.generate_response.return_value = SimpleNamespace(content=world_change)
    isolated.process_message("isolated-project", "Move Orra to Europa", "test", "user", "collected-r1")
    print("Setting proposal:", collected.pending_changes)
    assert collected.pending_changes["_adjustments"] == ["concept.story_idea"]
    assert collected.world.value == "Orra is a city on Earth."
    assert collected.pending_changes["world"]["value"] == "Orra is on Europa."
    assert collected.pending_changes["story_idea"]["value"] == "Orra shifts on Europa."

    # Exercise the decision tree on a separate draft before touching the original.
    early = Concept("early", "probe")
    early.world.value = "A city without daylight."
    early.revision = "early"
    isolated = deepcopy(local_service)
    isolated.concept_repository.get_by_project_id.return_value = early
    isolated.concept_ai_service.generate_response.return_value = SimpleNamespace(content=ConceptResponseSchema(
        response="A change to the city.",
        world=ConceptSectionUpdateSchema(value="A sunlit city.", source="user"),
        impacts=[{"section": "concept.world", "level": "III", "reason": "Daylight returns."}],
    ))
    isolated.process_message("probe", "Bring back daylight", "test", "user")
    print("Early warning", early.pending_changes)
    assert early.pending_changes["_impact"][0]["level"] == "III"
    assert early.world.value == "A city without daylight."
    action = isolated.process_message("probe", "yes", "test", "user", "early", "alert.")
    print("Stage without committing", action)
    assert action == "inspect" and early.pending_changes

    # A quiet model review cannot hide the scope of an actual setting revision.
    for affected_story in (False, True):
        probe = Concept("world-impact", "probe")
        probe.world.value = "Orra is a city on Earth."
        probe.world.accepted = True
        probe.story_idea.value = "A mapmaker explores Orra on Earth."
        probe.story_idea.accepted = True
        isolated = deepcopy(local_service)
        isolated.concept_repository.get_by_project_id.return_value = probe
        update = ConceptResponseSchema(
            response="Orra will be relocated.", impacts=[],
            world=ConceptSectionUpdateSchema(value="Orra is a city on Europa.", source="user"),
        )
        if affected_story:
            update.story_idea = ConceptSectionUpdateSchema(
                value="A mapmaker explores Orra on Europa.", source="ai",
            )
        isolated.concept_ai_service.generate_response.return_value = SimpleNamespace(content=update)
        isolated.process_message("probe", "Relocate Orra to Europa", "test", "user")
        warning = probe.pending_changes["_impact"][0]
        print("World scope after an empty model assessment:", warning)
        expected_level = "I"
        if affected_story:
            expected_level = "II"
        assert warning["level"] == expected_level and warning["is_change_scope"]
        assert not warning["is_conflict"] and probe.world.value == "Orra is a city on Earth."
        isolated.resolve_pending_changes("probe", "user", probe.revision, True)
        assert probe.world.value == "Orra is a city on Europa." and not probe.pending_changes

    neutral = ConceptResponseSchema(response="Copy edit.")
    ConceptService._ensure_world_impact(
        {"world": {"previous": "Orra is on Earth.", "value": "Orra is on Earth!"}}, neutral,
    )
    print("Formatting-only World edit:", neutral.impacts)
    assert not neutral.impacts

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
    assert "Continue to Blueprint" in local_service._save_exchange.call_args.args[3]
    assert not reloaded.pending_changes

    repository.get_by_project_id.return_value = draft
    local_service.resolve_pending_changes("project", "user", "original", False)
    print("Genre after discarding:", draft.genre.value)
    assert draft.genre.value == "Fantasy"
    assert draft.status == "Ready"
    assert not draft.pending_changes

    # Standalone approval applies the saved version and preserves the author message.
    reloaded.pending_changes = {"genre": {"value": "Noir", "source": "ai"}}
    reloaded.update_status()
    repository.get_by_project_id.return_value = reloaded
    contextual_message = "Brzmi dobrze, idźmy w tę stronę."
    assert concept_change_decision(contextual_message) is True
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
            response="Has the outbreak started?",
            clarification_options=["The outbreak has started", "The outbreak has yet to start"],
        ))
    ]
    clarification = local_service.process_message(
        "project", "Change when the outbreak starts", "test", "user"
    )
    print("Clarification preserves the previous proposal:", clarification)
    assert clarification[0:2] == ("question", "Has the outbreak started?")
    assert len(clarification[2]) == 2
    assert "blueprint" in reloaded.pending_changes

    # Short answers to creative questions must preserve the open proposal.
    for context in ("clarify. Available actions discard", "clarify Focused section concept.genre. Available actions discard"):
        for reply in ("no", "nie", "yes", "tak"):
            before = deepcopy(reloaded.pending_changes)
            coauthor.generate_response.side_effect = None
            coauthor.generate_response.return_value = SimpleNamespace(
                content=ConceptResponseSchema(response="Let's discuss that choice.", discussion_only=True)
            )
            result = local_service.process_message(
                "project", reply, "test", "user", reloaded.revision, review_context=context
            )
            print("Creative reply:", reply, result)
            assert result[0] == "review_reply"
            assert reloaded.pending_changes == before

    # Verify a linked repair using only in-memory repositories and model responses.
    from ..ai.coauthor_concept_schema import ResolutionCheckSchema, ResolutionDraftSchema
    test_record = deepcopy(draft)
    test_record.revision = "original"
    test_record.world.value = "Earth."
    test_record.pending_changes = {
        "world": {"previous": "Earth.", "value": "Europa.", "source": "user"},
        "_impact": [{"section": "blueprint.synopsis", "level": "III",
                     "reason": "The synopsis still says Earth.", "is_conflict": True}],
    }
    test_plan = deepcopy(blueprint)
    test_plan.synopsis.value = "Ada lives on Earth."
    test_plan.world.value = None
    isolated = ConceptService(MagicMock(), MagicMock(), None, MagicMock(), MagicMock(), read_connection_factory=MagicMock())
    isolated.concept_repository.get_by_project_id.return_value = test_record
    isolated.blueprint_repository.get_by_project_id.return_value = test_plan
    isolated._save_exchange = MagicMock()
    repair = ResolutionDraftSchema(
        story_idea=None, genre=None, world=None, main_characters=None, atmosphere=None,
        main_conflict=None, story_direction=None, blueprint_updates=None, impacts=[], question=None,
    )
    isolated.concept_ai_service.repair_proposal.return_value = repair
    before = deepcopy(test_record.pending_changes)
    result = isolated.resolve_automatically("project", "user", "original", "test")
    print("Unchanged conflict:", result)
    assert result[0] == "question" and test_record.pending_changes == before
    repair.blueprint_updates = ConceptBlueprintUpdatesSchema(synopsis="Ada lives on Europa.", world="Europa.")
    audit = ResolutionCheckSchema(consistent=False, preserves_intent=True, explanation="Check the ending.")
    isolated.concept_ai_service.check_resolution.return_value = audit
    try:
        isolated.resolve_automatically("project", "user", "original", "test")
        raise AssertionError("Inconsistent draft saved")
    except ValueError as error:
        print("Rejected repair:", error)
        assert "Check the ending" in str(error)
    assert test_record.pending_changes == before and not isolated._save_exchange.called
    audit.consistent = True
    audit.explanation = "The synopsis now follows the new setting."
    result = isolated.resolve_automatically("project", "user", "original", "test")
    print("Verified repair:", result)
    assert result[0] == "resolved" and isolated._save_exchange.call_count == 1
    assert test_record.world.value == "Earth." and test_plan.synopsis.value == "Ada lives on Earth."
    assert test_record.pending_changes["blueprint"]["changes"]["synopsis"] == "Ada lives on Europa."
    assert "world" not in test_record.pending_changes["blueprint"]["changes"]
    assert test_record.pending_changes["_impact"][0]["level"] == "III"

    test_record.pending_changes.update(_kept=["concept.genre", "blueprint.synopsis"],
                                       _dependency="Keep the original genre and synopsis.")
    test_record.pending_changes["blueprint"]["changes"].pop("synopsis")
    repair.genre = "An unwanted genre."
    result = isolated.resolve_automatically("project", "user", "original", "test")
    print("Locked originals after repair:", test_record.pending_changes["_kept"])
    assert result[0] == "resolved" and "_dependency" not in test_record.pending_changes
    assert "genre" not in test_record.pending_changes
    assert "synopsis" not in test_record.pending_changes["blueprint"]["changes"]

    # A model may suggest a future Blueprint while only Concept exists.
    test_record.pending_changes = {
        "story_direction": {"previous": "A mystery.", "value": "An outbreak interrupts the mystery."},
        "_impact": [{"section": "concept.story_direction", "level": "III",
                     "reason": "The outbreak changes causality.", "is_conflict": True}],
    }
    test_record.story_direction.value = "A mystery."
    test_record.atmosphere.value = "Quiet."
    isolated.blueprint_repository.get_by_project_id.return_value = None
    repair.genre = None
    repair.story_direction = "The outbreak cuts off the route, so the search continues underground."
    repair.atmosphere = "Claustrophobic."
    repair.impacts = [ConceptImpactSchema(section="blueprint.synopsis", level="III",
                                          reason="Update the synopsis.")]
    audit.explanation = "The search continues despite the outbreak."
    result = isolated.resolve_automatically("project", "user", "original", "test")
    print("Concept-only structural repair:", result)
    assert result[0] == "resolved"
    checked = isolated.concept_ai_service.check_resolution.call_args.args
    assert checked[1] is None and "blueprint" not in checked[2] and not checked[3]
    assert test_record.story_direction.value == "A mystery."
    assert test_record.pending_changes["story_direction"]["value"] == repair.story_direction
    print("New Concept adjustments", test_record.pending_changes["_adjustments"])
    assert test_record.pending_changes["_adjustments"] == ["concept.atmosphere"]
    assert test_record.pending_changes["atmosphere"]["value"] == repair.atmosphere
    assert "blueprint" not in test_record.pending_changes
    assert len(test_record.pending_changes["_impact"]) == 1
    assert test_record.pending_changes["_impact"][0]["level"] == "III"

    test_record.pending_changes["_impact"][0]["depends_on"] = ["concept.atmosphere"]
    repair.atmosphere = "Claustrophobic and silent."
    result = isolated.resolve_automatically("project", "user", "original", "test")
    print("Dependency after automatic repair:", test_record.pending_changes["_impact"][0]["depends_on"])
    assert result[0] == "resolved"
    assert test_record.pending_changes["_impact"][0]["depends_on"] == ["concept.atmosphere"]

    # A previously linked plan disappearing is a real stale proposal.
    test_record.pending_changes["blueprint"] = {"revision": "old", "changes": {"world": "Europa."}}
    isolated._save_exchange.reset_mock()
    try:
        isolated.resolve_automatically("project", "user", "original", "test")
        raise AssertionError("Lost linked plan was ignored")
    except ValueError as error:
        print("Stale linked proposal:", error)
        assert "Blueprint changed" in str(error)
    assert not isolated._save_exchange.called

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
