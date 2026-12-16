"""Concept outline, conversation view and message submission."""
from copy import deepcopy
from time import time
from uuid import uuid4

from . import coauthor_concept_review as review
from .coauthor_setup import (
    apply_home_personality_command, home_personality_command, resolve_home_personality_command,
)
from ..ai.coauthor_concept_focus import message_topics
from ..ai.coauthor_concept_questions import opening_question
from ..ai.coauthor_concept_reactions import home_message, refresh_reaction
from ..ai.coauthor_interjections import add_interjection
from ..ai.coauthor_dialogue_memory import remember_line
from ..infrastructure.coauthor_concept_preferences import after_break, load_memory, memory_path, store_memory
from ._assets import read_ui_asset
from ..application.concept_service import (
    concept_change_decision,
    claims_completion,
    collection_guidance,
    missing_fields,
)

from html import escape
import hashlib
import logging
from traceback import extract_tb

from psycopg2 import Error as DatabaseError
from ..ai.provider import AIProviderError
import re
from .coauthor_theme import focus_styles
import streamlit as st
import streamlit.components.v1 as components
from src.fable_realm.ui.navigation import render_navigation
from src.fable_realm.ui.workflow_progress import render_workflow_progress
from src.fable_realm.ui.coauthor_panel import COAUTHOR_STARTUP_MESSAGE, render_coauthor_header, render_coauthor_workspace, render_workflow_progress_palette
from src.fable_realm.ui.buttons import BUTTON_GOLD_MOVING, BUTTON_INACTIVE, button_class, render_button_system
from .concept_state import (
    CONCEPT_SECTIONS,
    DEFAULT_MODEL,
    _continue_to_blueprint,
)
from .concept_layout import (
    render_workspace_styles,
)


# ============================================================
# FORMAT HTML VALUE
# ============================================================

def format_html_value(value):

    if isinstance(value, list):
        value = "\n".join(value)

    return escape(str(value or "")).replace("\n", "<br>")


# ============================================================
# SHOW CONCEPT OVERVIEW
# ============================================================

@st.dialog("Concept Overview", width="large")
def show_concept_overview(concept):

    sections_html = []

    for section_name, label in CONCEPT_SECTIONS.items():

        section = getattr(concept, section_name)

        if section.value:

            value_html = format_html_value(section.value)

            if section_name in concept.pending_changes:
                status = "Awaiting confirmation"
                status_class = "review"
            elif section.source == "ai":

                if section.accepted:
                    status = "Accepted by you"
                    status_class = "accepted"
                else:
                    status = "Awaiting confirmation"
                    status_class = "review"

            else:
                status = "Provided by you"
                status_class = "accepted"

        else:

            value_html = "Not collected yet."
            status = "Incomplete"
            status_class = "empty"

        sections_html.append(
            f"""
            <div class="overview-section">

                <div class="overview-section-header">

                    <div class="overview-section-title">
                        {escape(label)}
                    </div>

                    <span class="overview-status {status_class}">
                        {status}
                    </span>

                </div>

                <div class="overview-section-content">
                    {value_html}
                </div>

            </div>
            """
        )

    st.html(read_ui_asset("concept_workspace/show_concept_overview.html"))

    st.html(
        '<div class="overview-intro">'
        'A summary of your story concept and the decisions made during your conversation.'
        '</div>'
    )

    st.html("\n".join(sections_html))


# ============================================================
# BUILD TIMELINE
# ============================================================

def _question_focus(messages, collection):
    for message in reversed(messages):
        if message.role == "assistant":
            text = (message.content or "").strip()
            break
    else:
        return set()
    if not text or claims_completion(text):
        return set()
    fields = message_topics(message)
    if fields:
        return fields

    suggestions = set()
    if text == collection.get("focus_message"):
        suggestions = set(collection.get("focused_sections", ()))
    # A single hint can disambiguate an indirect question such as "Who takes the lead?"
    if len(suggestions) == 1 and "?" in text:
        return suggestions
    return set()


def _outline_focus(concept, rows, state, collection, messages):
    if rows:
        step = state["step"]
        if step == "ready":
            return set()
        if step in ("item", "full") or (step == "edit" and state.get("edit_return") != "alert"):
            active = rows[state["index"]]
            key = active["key"]
            if key.startswith("concept.") and active["role"] == review.REQUESTED_CHANGE:
                return {key.removeprefix("concept.")}
            return set()

        pending = set()
        for index, row in enumerate(rows):
            key = row["key"]
            if row["role"] == review.REQUESTED_CHANGE and key.startswith("concept.") and index not in state["done"]:
                pending.add(key.removeprefix("concept."))
        return pending

    mode = collection.get("mode", "menu")
    if mode in ("item", "edit"):
        return {collection.get("field")}
    if collection.get("paused") or mode == "confirmed":
        return set()
    if mode == "menu":
        explicit = _question_focus(messages, collection)
        if explicit:
            return explicit
    if not missing_fields(concept) and not collection.get("clarification"):
        return set(review.pending_collection_fields(concept))
    return set()


def _focus_groups(fields):
    """Map each group's first row (CSS counts from one) to its length."""
    groups = {}
    start = None
    for index, name in enumerate(CONCEPT_SECTIONS, start=1):
        if name not in fields:
            start = None
        else:
            if start is None:
                start = index
            groups[start] = index - start + 1
    return groups


def _build_timeline(concept, levels=None, *, rows=(), review_state=None):
    levels = levels or {}
    indices = {}
    for index, row in enumerate(rows):
        indices[row["key"]] = index
    kept = review_state.get("kept", []) if review_state else []
    completed_sections = 0
    timeline_items = []

    for index, (section_name, label) in enumerate(
        CONCEPT_SECTIONS.items(),
        start=1,
    ):

        section = getattr(concept, section_name)

        if section.accepted and section.value and section.value.strip():
            completed_sections += 1
        key = "concept." + section_name
        level = levels.get(section_name)
        threat = ""
        if level:
            threat = (f'<span class="concept-section-threat" title="Threat level {level}" '
                      f'aria-label="Threat level {level}">{review.icon(level)} {level}</span>')
        if review_state is not None and (key in indices or key in kept):
            status_icon, status = review.review_status(review_state, key, indices.get(key))
            status_label = "CHANGE PENDING" if status == "Pending" else status.upper()
            status_class = "review"
        elif level:
            status_class = "review"
            status_label = "IMPACT ONLY"
            status_icon = "◇"
        elif section_name in concept.pending_changes:
            status_class = "review"
            status_label = "CHANGE PENDING"
            status_icon = "↻"
        elif section.accepted:
            status_class = "accepted"
            status_label = "CONFIRMED"
            status_icon = "✓"

        elif section.value:
            status_class = "review"
            status_label = "AWAITING CONFIRMATION"
            status_icon = "↻"

        else:
            status_class = "empty"
            status_label = "NOT STARTED"
            status_icon = "＋"

        if level:
            status_class += " threat-" + level
        timeline_items.append(
            f"""
            <div class="concept-section-row {status_class}">
                <button type="button" class="concept-open" data-tars-key="concept"
                        data-tars-target="outline-{section_name}"
                        aria-label="Open {escape(label)} in TARS"></button>
                <span class="concept-section-number">{index:02d}</span>
                <span class="concept-section-name">{escape(label)}</span>
                <span class="concept-section-state">
                    <span class="concept-section-icon">{status_icon}</span>
                    {status_label} {threat}
                </span>
            </div>
            """
        )

    return completed_sections, timeline_items


# ============================================================
# RENDER SIDEBAR
# ============================================================

def _render_sidebar(concept, completed_sections, timeline_items):
    ready_key = f"concept_ready_{concept.project_id}"
    ready = concept.status == "Ready"
    unlocked = ready and st.session_state.get(ready_key) is False
    st.session_state[ready_key] = ready
    with st.container(key="concept_sidebar"):

        st.html(
            f"""
                    <div class="concept-sidebar-heading">
                        <div>
                            <div class="concept-eyebrow">STORY DEVELOPMENT · STEP ONE</div>
                            <div class="concept-sidebar-title" style="position: relative; overflow: visible;">The Concept Outline<span class="fable-stage-subtitle" style="position: absolute; top: calc(100% + 6px); left: 0; display: block; font: 400 11px/1.4 Georgia, serif; color: rgba(224,214,196,.55); letter-spacing: normal; margin: 0; white-space: nowrap; pointer-events: none;">Define your story’s vision.</span></div>
                        </div>
                        <div class="concept-sidebar-count{' just-unlocked' if unlocked else ''}">
                            <span class="concept-sidebar-count-value">{completed_sections}/{len(CONCEPT_SECTIONS)}</span>
                            <span class="concept-count-caption">CONFIRMED</span>
                        </div>
                    </div>
                    """
        )

        st.html(
            f"""
                    <div class="concept-section-list">
                        {''.join(timeline_items)}
                    </div>
                    """
        )
        with st.container(key="concept_blueprint_action"):

            blueprint_locked = concept.status != "Ready"

            if blueprint_locked:
                st.html(
                    f"""
                            <div class="fable-button {button_class(BUTTON_INACTIVE)}"
                                 aria-disabled="true">
                                <span class="fable-button__label">CONTINUE TO BLUEPRINT</span>
                                <span class="fable-button__lock" aria-label="Locked"></span>
                            </div>
                            """
                )
            else:
                st.button(
                    "CONTINUE TO BLUEPRINT  →",
                    type="secondary",
                    use_container_width=True,
                    on_click=_continue_to_blueprint,
                )

        st.html('<div class="concept-spacing-end" aria-hidden="true"></div>')


# ============================================================
# RENDER CONVERSATION
# ============================================================

def _collected_fields(concept):
    collected = []
    for field in CONCEPT_SECTIONS:
        if (getattr(concept, field).value or "").strip():
            collected.append(field)
    return collected


def _tars_path(concept, rows, state, collection):
    return review.breadcrumbs(rows, state, collection, has_record=bool(_collected_fields(concept)))


def _tars_home_tabs(concept, collection):
    tabs = []
    if _collected_fields(concept):
        tabs.append(("STORY RECORD", "record"))
    if collection.get("paused"):
        tabs.append(("CHANGE REVIEW", "resume"))
    return tabs


def _tars_record_tabs(path, collection):
    if collection.get("paused") and len(path) == 2 and path[-1] == ("STORY RECORD", "record"):
        return [("CHANGE REVIEW", "resume")]
    return []


def _is_personality_home(visible_rows, collection):
    return not visible_rows and collection.get("mode", "menu") == "menu" and not collection.get("clarification")


def _render_conversation(messages, rows, state, concept, collection, submission_error=None):
    with st.container(key="concept_conversation"):

        animate_latest_coauthor = st.session_state.pop(
            "concept_coauthor_animate_latest", False
        )
        replay_home = collection.pop("replay_home_reply", False) and not collection.get("paused")
        if replay_home and not submission_error:
            animate_latest_coauthor = True
        replay_id = uuid4().hex if replay_home else ""

        # The service keeps the full conversation context. The interface
        # renders its latest assistant reply, but section-update/tool
        # turns can contain an empty assistant message. Never pass an
        # empty string into the hidden typewriter surface.
        latest_assistant = None
        for message in reversed(messages):
            if message.role == "assistant":
                latest_assistant = message
                break
        if latest_assistant is None:
            latest_assistant_message = (
                "FABLE REALM SYSTEM READY. Enter your instruction to begin."
            )
        else:
            latest_assistant_message = str(
                latest_assistant.content or ""
            ).strip()
            if not latest_assistant_message:
                latest_assistant_message = (
                    "What would you like to develop next, COOP?"
                )

        if collection.get("clarification_message") != latest_assistant_message:
            collection.pop("clarification", None)
            collection.pop("hide_clarification", None)
        if collection.get("hide_clarification"):
            collection.pop("clarification", None)
        path = _tars_path(concept, rows, state, collection)
        render_coauthor_header(
            wrapper_class="concept-conversation-heading",
            draw_bios_corner=False,
            show_description=False,
            show_bios_tabs=True,
            breadcrumbs=path,
            home_tabs=_tars_home_tabs(concept, collection),
            context_tabs=_tars_record_tabs(path, collection),
            command_key="concept",
        )
        collection.pop("recover", None)
        if not rows and not collection.get("paused") and claims_completion(latest_assistant_message):
            missing = missing_fields(concept)
            if missing and any(message.role == "user" for message in messages):
                collection["recover"] = missing
                latest_assistant_message = collection_guidance(concept, recover=True)
            elif missing or latest_assistant_message.startswith("All seven elements are collected. Blueprint is locked until you confirm "):
                # Refresh guidance stored by earlier versions without editing the conversation.
                latest_assistant_message = collection_guidance(concept)
            elif review.pending_collection_fields(concept) and "Confirm all pending elements" not in latest_assistant_message:
                latest_assistant_message = collection_guidance(concept)
        line = collection.get("dialogue", {}).get("line", "")
        candidate = collection.pop("interjection_candidate", None)
        if (not rows and collection.get("mode") == "menu" and not collection.get("paused")
                and not collection.get("clarification") and review.story_record_entries(latest_assistant_message)):
            # The recap introduces its own list. Suppress both optional lead-ins.
            candidate = None
            line = ""
            collection.pop("interjection", None)
        if candidate and not line and not rows and not submission_error and not collection.get("paused"):
            length, source, cue, serious = candidate
            if length == len(messages) and source == latest_assistant_message:
                if cue.situation == "missing_information" and not missing_fields(concept):
                    cue = cue.model_copy(update={"situation": "general", "original_aside": None})
                preferences = collection["reaction_preferences"]
                shared_recent = preferences["tone"].setdefault("recent", [])
                remember_line(source, shared_recent)
                multiplier = 1
                if cue.emotional == "serious":
                    multiplier = 0.25
                if cue.emotional == "sensitive":
                    multiplier = 0
                spoken = add_interjection(source, cue, preferences["interjections"],
                                          serious=serious, shared_recent=shared_recent,
                                          chance_multiplier=multiplier)
                collection["interjection"] = (length, source, spoken)
        delivery = collection.get("interjection")
        if not rows and not submission_error and not collection.get("paused") and delivery:
            length, source, spoken = delivery
            if length == len(messages) and source == latest_assistant_message:
                latest_assistant_message = spoken
                if spoken != source:
                    line = ""
        if line and not submission_error and not rows and collection.get("mode") == "menu" and not collection.get("paused"):
            latest_assistant_message = home_message(latest_assistant_message, collection)
        review_panel = None
        if rows:
            review_panel = review.panel(state, rows, reaction="" if submission_error else line)
            latest_assistant_message = review_panel

        # A collection screen can still show details or take text without any footer actions.
        has_collection_view = collection.get("mode", "menu") != "menu"
        personality_reply = ""
        if _is_personality_home(rows, collection):
            personality_reply = collection.get("personality_reply", "")
        if not rows and (has_collection_view or personality_reply or review.collection_choices(concept, collection)):
            typing_id = None
            if animate_latest_coauthor and not submission_error:
                reply_key = f"{len(messages)}:{latest_assistant_message}"
                reply_hash = hashlib.sha1(reply_key.encode("utf-8")).hexdigest()[:12]
                typing_id = f"concept-collection-reply-{reply_hash}"
                if replay_id:
                    typing_id += f"-{replay_id}"
            review_panel = review.collection_panel(
                concept, collection, latest_assistant_message, typing_id=typing_id,
                show_reaction=not submission_error, personality_reply=personality_reply,
            )

        if submission_error:
            if line:
                submission_error += "\n\n" + line
            if review_panel:
                notice = '<div class="coop-notice" role="alert"><b>SYSTEM NOTICE</b><br>' + review.narrative(escape(submission_error).replace("\n", "<br>")) + '</div>'
                marker = 'aria-label="Review details">'
                review_panel = review_panel.replace(marker, marker + notice, 1)
            else:
                latest_assistant_message = submission_error
            animate_latest_coauthor = False

        def immediate(message):
            if message.startswith("@tars:story:"):
                return None
            if _is_personality_home(rows, collection) and home_personality_command(
                message, collection.get("personality_pending")
            ):
                return True
            if message.startswith("@tars:") or collection.get("paused"):
                return True
            if rows:
                action = review.command(message, state)
                if action:
                    return None if action in ("auto", "keep") else True
            if rows and _clarification_choice(message, state):
                return True
            if not rows and _collection_action(message, concept, collection):
                return True
            if rows:
                return concept_change_decision(message)
            return None

        if st.session_state.pop('concept_coauthor_startup_intro_pending', False):
            startup_intro = COAUTHOR_STARTUP_MESSAGE
        else:
            startup_intro = None

        latest_assistant_hash = hashlib.sha1(
            f"{len(messages)}:{latest_assistant_message}".encode("utf-8")
        ).hexdigest()[:12]

        user_message = render_coauthor_workspace(
            message=latest_assistant_message,
            message_id=f"concept-current-{latest_assistant_hash}{replay_id}",
            intro_message=startup_intro,
            command_key="concept",
            immediate_command=immediate,
            review_panel=review_panel,
            status_text=review.story_record_status(concept),
            command_placeholder=("revision input >_" if (rows and state["step"] == "edit")
                                 or collection.get("mode") == "edit" else "message input >_"),
            command_label="USER INPUT TERMINAL · REV 1.0",
            submit_label="SEND  ↵",
            animate=animate_latest_coauthor,
            min_height=0,
            workspace_height=None,
            command_height=86,
        )

    return user_message


# ============================================================
# RENDER WORKSPACE CONTROLS
# ============================================================

def _render_workspace_controls(concept):
    render_button_system(
        [
            {
                "selector": (
                    ".st-key-concept_workspace "
                    ".st-key-concept_blueprint_action "
                    "[data-testid=stButton] button"
                ),
                "variant": BUTTON_GOLD_MOVING,
            }
        ],
        helper_key="concept_workspace_button_system",
    )

    # Keep the transition preloader in its existing hidden helper frame.
    with st.container(key="concept_button_border_helper"):
        # Co-Author input is rendered inside the BIOS panel; no separate chat input alignment is needed.

        # Install a delegated click listener in the hidden helper frame.
        # It paints the transition overlay before Streamlit starts rerunning.
        if concept.status == "Ready":
            components.html(
                read_ui_asset("concept_workspace/render_workspace_controls.html"),
                width=1,
                height=1,
                scrolling=False,
            )


# ============================================================
# SUBMIT MESSAGE
# ============================================================

def _collection_action(message, concept, collection):
    text = message.strip().casefold()
    for number, (action, label) in enumerate(review.collection_choices(concept, collection), 1):
        if text in (str(number), f"{number:02}", f"[{number:02}]", label.casefold()):
            return action
    return None


def _clarification_choice(message, state):
    if not state.get("question"):
        return None
    text = message.strip().casefold()
    start = len(review.footer_options(state)) + 1
    for number, label in enumerate(state.get("clarification", []), start):
        if text in (str(number), f"{number:02}", label.casefold()):
            return label
    return None


def _open_concept_tile(field, concept, rows, state, collection):
    # Draw once per entry. Streamlit reruns and repeated clicks keep the displayed line.
    same_tile = collection.get("mode") == "item" and collection.get("field") == field
    _open_outline(field, rows, state, collection)
    if rows or same_tile:
        return
    collected = _collected_fields(concept)
    if field not in collected:
        preferences = collection["reaction_preferences"]
        bags = preferences["bags"]
        visited = collection.setdefault("visited_empty_tiles", set())
        tone = preferences["tone"]
        collection["opening_question"] = opening_question(field, collected, visited, bags, tone=tone)
        collection["opening_field"] = field
        visited.add(field)
        store_memory(collection["reaction_path"], preferences)


def _open_outline(field, rows, state, collection):
    """Reuse the current review queue when opening a proposed change."""
    key = "concept." + field
    collection.update(field=field, record_mode="list", mode="item")
    if collection.get("clarification"):
        collection["hide_clarification"] = True
    if not rows:
        return

    state["paused"] = True
    for index, row in enumerate(rows):
        if row["key"] == key:
            state["paused"] = False
            if state.get("question") or state["step"] == "ready":
                return
            if index in state["done"]:
                state["step"] = "inspect"
                return
            state["index"] = index
            if len(rows) > 1:
                state["step"] = "item"
            elif state["warnings"] or state.get("dependency"):
                state["step"] = "inspect"
            else:
                state["step"] = "local"
            return
    if any(warning[1] == key for warning in state["warnings"]):
        state.update(paused=False, step="inspect")


def _navigate_tars(target, rows, state, collection):
    if target not in ("home", "record", "element", "resume", "review", "affected", "review-item", "full"):
        return
    if target in ("home", "record", "element"):
        active_review = rows and not state.get("paused")
        if rows:
            state["paused"] = True
        previous_mode = collection.get("mode", "menu")
        collection["mode"] = {"home": "menu", "record": "list", "element": "item"}[target]
        if target == "home" and not rows and previous_mode != "menu":
            collection["replay_home_reply"] = True
        if target == "record":
            if previous_mode != "menu" and not active_review:
                collection["mode"] = collection.get("record_mode", "list")
            collection["record_mode"] = collection["mode"]
        if target == "element" and active_review and state.get("origin_field"):
            collection["field"] = state["origin_field"]
            collection["record_mode"] = "list"
        if collection.get("clarification"):
            collection["hide_clarification"] = True
    elif rows:
        state["paused"] = False
        if target != "resume":
            state.pop("question", None)
            state.pop("clarification", None)
            state.pop("clarification_request", None)
            step = {"review": review.begin(rows, state["warnings"])["step"],
                    "affected": "inspect", "review-item": "item", "full": "full"}[target]
            state["step"] = "alert" if target == "review" and state.get("dependency") else step
    st.rerun()


def _submit_tars_navigation(user_message, concept, rows, pending_rows, state, collection):
    """Dispatch a terminal tab, outline or impact-map click without calling TARS."""
    target = user_message.removeprefix("@tars:")
    collection["dialogue_action"] = "navigate"
    if target.startswith("outline-"):
        field = target.removeprefix("outline-")
        if field in CONCEPT_SECTIONS:
            _open_concept_tile(field, concept, pending_rows, state, collection)
            st.rerun()
        return
    if target.startswith("impact-") and rows and not state.get("question"):
        key = target.removeprefix("impact-")
        for index, row in enumerate(rows):
            if row["key"] == key:
                state.update(step="item", paused=False, index=index)
                st.rerun()
        if any(warning[1] == key for warning in state["warnings"]):
            state.update(step="inspect", paused=False, impact_focus=key)
            st.rerun()
        return
    path = _tars_path(concept, rows, state, collection)
    allowed = {action for _, action in path[:-1]}
    if len(path) == 1:
        allowed.update(action for _, action in _tars_home_tabs(concept, collection))
    allowed.update(action for _, action in _tars_record_tabs(path, collection))
    if target in allowed:
        collection["dialogue_action"] = target
        _navigate_tars(target, pending_rows, state, collection)
    return


def _record_submission_failure(error, action, submitted_text, collection):
    """Keep the original draft and set the next terminal notice."""
    # Refresh the terminal after a failed submission so it stops thinking.
    collection["error_event"] = "ai_failed"
    if isinstance(error, ValueError):
        collection["error_event"] = "message_failed"
        if action == "auto" and str(error).startswith("The proposed fix needs further review."):
            collection["error_event"] = "auto_partial"
        if "changed" in str(error).casefold() and "review" in str(error).casefold():
            collection["error_event"] = "stale_proposal"
    if isinstance(error, DatabaseError):
        failure = "The project database operation failed, COOP. Check whether your change was saved before resending."
    elif isinstance(error, AIProviderError):
        failure = "I couldn’t get a usable response from the model, COOP. Please try again."
    elif isinstance(error, ValueError):
        failure = str(error)
    else:
        failure = "I couldn’t complete that request, COOP. Please try again."
    if not isinstance(error, ValueError):
        frames = extract_tb(error.__traceback__)
        location = frames[-1] if frames else None
        cause = error.__cause__ or error.__context__
        logging.getLogger(__name__).error(
            "Concept submission failed (%s, cause %s, SQLSTATE %s) in %s:%s.",
            type(error).__name__, type(cause).__name__,
            getattr(error, "pgcode", None) or "unavailable",
            location.name if location else "unknown", location.lineno if location else 0,
        )
        if not action and not submitted_text.startswith("@tars:"):
            st.session_state["concept_submission_draft"] = submitted_text
    st.session_state["concept_submission_error"] = failure


def _submit_message(services, user_id, project_id, user_message, visible_revision,
                    rows, state, concept, collection, message_count=0, *, story_message=False):
    if user_message:
        submitted_text = user_message
        action = None
        try:
            collection["dialogue_action"] = "submit"
            collection.pop("quiet_reply", None)
            state.pop("review_reply", None)
            pending_rows = rows
            if collection.get("paused"):
                rows = []
            if not story_message and user_message.startswith("@tars:"):
                _submit_tars_navigation(user_message, concept, rows, pending_rows, state, collection)
                return
            review_context = None
            recover = False
            if not rows:
                if not story_message:
                    action = _collection_action(user_message, concept, collection)
                if action == "recover":
                    recover = True
                    collection["dialogue_action"] = "recover"
                    user_message = (
                        "Recover the following empty Concept fields from my previous message: "
                        + ", ".join(collection["recover"])
                        + ". Use only the details I supplied. Leave all other fields untouched. "
                        "Keep recovered drafts unconfirmed and ask for anything missing."
                    )
                    action = None
                if action and action.startswith("clarify:"):
                    choice = int(action.split(":", 1)[1])
                    user_message = collection["clarification"][choice]
                    action = None
                if action:
                    collection["dialogue_action"] = action
                    if action == "resume":
                        _navigate_tars("resume", pending_rows, state, collection)
                    elif action in ("confirm_one", "confirm_all"):
                        if action == "confirm_all":
                            names = review.pending_collection_fields(concept)
                        else:
                            names = [collection["field"]]
                        services["concept_service"].confirm_collected_sections(
                            project_id, user_id, visible_revision, names, model=DEFAULT_MODEL
                        )
                        st.session_state.pop(f"concept_visible_revision_{project_id}", None)
                        collection["mode"] = "menu"
                    elif action.startswith("section:"):
                        collection["field"] = action.split(":", 1)[1]
                        collection["mode"] = "item"
                    else:
                        collection["mode"] = action
                        if action in ("list", "confirmed"):
                            collection["record_mode"] = action
                    st.rerun()
                if collection.get("paused"):
                    collection["error_event"] = "decision_block"
                    st.session_state["concept_submission_error"] = (
                        "A change is pending. Resume change review to discuss or resolve it."
                    )
                    st.rerun()
                entering_field = collection.get("mode") == "item" and collection["field"] in missing_fields(concept)
                if entering_field or collection.get("mode") == "edit":
                    state["origin_field"] = collection["field"]
                    label = collection["field"].replace("_", " ")
                    user_message = "For the Concept section " + label + ", " + user_message
                    collection["mode"] = "menu"
            action = None
            if rows:
                choice = None
                if not story_message:
                    choice = _clarification_choice(user_message, state)
                    action = review.natural_command(user_message, state) or review.command(user_message, state)
                if state.get("decision_scope") and choice:
                    action = state["decision_scope"][choice]
                if action == "clarify_keep":
                    state["question"] = "Just this element, COOP, or should I discard the entire proposal?"
                    state["decision_scope"] = {
                        "Keep this element unchanged": "keep",
                        "Discard the entire proposal": "discard",
                    }
                    state["clarification"] = list(state["decision_scope"])
                    st.rerun()
                if action in ("keep", "discard") and state.get("decision_scope"):
                    state.pop("decision_scope", None)
                if action == "discard":
                    state.pop("question", None)
                if review.completes_low_impact_review(state, action):
                    action = "confirm"
                if action:
                    collection["dialogue_action"] = action
                if action in ("confirm", "discard"):
                    user_message = action
                elif action and action not in ("auto", "keep", "undo"):
                    review.advance(state, rows, action)
                    st.rerun()
                review_context = review.context(state, rows)
                if state.get("question"):
                    if choice:
                        user_message = choice
                    if not state.get("decision_scope"):
                        review_context += " Earlier open question: " + repr(state["question"])
                        request = state.get("clarification_request", "")
                        if request:
                            review_context += " Earlier request: " + repr(request)
                if action == "confirm":
                    review_context = "ready. Author confirmed the displayed proposal."

            focused_key = None
            if rows and state["step"] == "edit" and state.get("edit_return") != "alert":
                focused_key = rows[state["index"]]["key"]
            service = services["concept_service"]
            if action in ("keep", "undo"):
                key = "undo" if action == "undo" else rows[state["index"]]["key"]
                note = service.keep_original_element(project_id, user_id, visible_revision, key, DEFAULT_MODEL)
                review.remember_choices(state, rows)
                state["pending_resolution"] = note
                st.session_state.pop(f"concept_visible_revision_{project_id}", None)
                st.rerun()
            if action == "auto":
                result = "auto"
            else:
                result = service.process_message(
                    recover=recover,
                    review_context=review_context,
                    project_id=project_id,
                    user_message=user_message,
                    model=DEFAULT_MODEL,
                    visible_revision=visible_revision,
                    user_id=user_id,
                )
            if rows and result == "auto" and "auto" in review.options(state):
                result = service.resolve_automatically(project_id, user_id, visible_revision, DEFAULT_MODEL)
                if result[0] == "resolved":
                    collection["dialogue_action"] = "auto"
                    review.remember_choices(state, rows)
                    state["pending_resolution"] = result[1]
                    state.pop("resume_key", None)
                    st.session_state.pop(f"concept_visible_revision_{project_id}", None)
                    st.rerun()
            if rows and result is None and not action:
                collection["dialogue_action"] = "decision"
            if rows and isinstance(result, tuple) and action == "auto":
                collection["dialogue_action"] = "auto_choice"
            if rows and isinstance(result, str):
                collection["dialogue_action"] = result
                review.advance(state, rows, result)
            elif rows and isinstance(result, tuple):
                if result[0] == "review_reply":
                    collection["dialogue_action"] = "discuss"
                    state["review_reply"] = result[1]
                    state.pop("question", None)
                    state.pop("clarification", None)
                    state.pop("decision_scope", None)
                    state.pop("clarification_request", None)
                else:
                    state["question"] = result[1]
                    state["clarification_request"] = user_message
                    state["clarification"] = result[2] if len(result) > 2 else []
            else:
                collection.pop("clarification", None)
                response = getattr(result, "content", None)
                collection.pop("interjection", None)
                collection.pop("interjection_candidate", None)
                collection.pop("delivery_situation", None)
                collection.pop("clarification_structural", None)
                collection.pop("clarification_threat_level", None)
                if recover:
                    collection["recovery_outcome"] = "recover_missing"
                    collection["recovery_attempt"] = True
                if response:
                    cue = getattr(response, "delivery", None)
                    if cue is not None:
                        collection["delivery_situation"] = cue.situation
                        collection["quiet_reply"] = cue.serious or cue.emotional != "ordinary"
                    if cue is not None and not rows and not response.needs_clarification:
                        serious = any(impact.level == "III" for impact in response.impacts)
                        original = response.response.strip()
                        collection["interjection_candidate"] = (message_count + 2, original, cue, serious)
                    collection["focus_message"] = response.response.strip()
                    collection["focused_sections"] = response.focused_sections
                if response and response.needs_clarification and response.clarification_options:
                    collection["clarification_threat_level"] = max(
                        (impact.level for impact in response.impacts if impact.level in review.LEVELS),
                        default=None,
                    )
                    collection["clarification_structural"] = collection["clarification_threat_level"] == "III"
                    collection["clarification"] = response.clarification_options[:3]
                    collection["clarification_message"] = response.response.strip()
                if rows and action not in ("confirm", "discard"):
                    review.remember_choices(state, rows)
                if focused_key:
                    state["resume_key"] = focused_key
                st.session_state["concept_coauthor_animate_latest"] = True

            # The next render should establish a fresh visible revision after our own save.
            st.session_state.pop(f"concept_visible_revision_{project_id}", None)
            st.rerun()

        except Exception as error:
            _record_submission_failure(error, action, submitted_text, collection)
            st.rerun()


# ============================================================
# RENDER WORKSPACE
# ============================================================

def render_workspace(services, user_id, project_id, concept, messages):
    revision_key = f"concept_visible_revision_{project_id}"
    visible_revision = st.session_state.get(revision_key)
    st.session_state[revision_key] = concept.revision
    rows = review.affected(concept.pending_changes)
    key = f"concept_review_{project_id}"
    state = st.session_state.get(key, {})
    warnings = review.findings(concept.pending_changes)
    resolution = state.pop("pending_resolution", None)
    previous = state
    if "count" not in state or state["revision"] != concept.revision or resolution is not None:
        resume_key = state.get("resume_key")
        origin_field = state.get("origin_field")
        previous = state
        state = review.begin(rows, warnings)
        state["details"] = concept.pending_changes.get("_impact", [])
        if rows and "carry" in previous:
            review.restore_choices(state, rows, previous)
        if rows and origin_field:
            state["origin_field"] = origin_field
        if resolution is not None and rows:
            state.update(step="inspect", resolution=resolution)
        elif resume_key:
            for index, row in enumerate(rows):
                if row["key"] == resume_key:
                    state["step"] = "inspect" if len(rows) == 1 else "item"
                    state["index"] = index
                    break
        if rows and len(state["done"]) == len(rows):
            state["step"] = "ready"
        state["revision"] = concept.revision
        st.session_state[key] = state
    else:
        # Refresh display data for reviews already open when the UI was updated.
        state["warnings"] = warnings

    state["kept"] = concept.pending_changes.get("_kept", [])
    state["undo"] = bool(concept.pending_changes.get("_undo_keep"))
    state["dependency"] = concept.pending_changes.get("_dependency")
    if state["dependency"] and (resolution is not None or state["step"] in ("ready", "local")):
        state["step"] = "alert"
        if len(state["done"]) == len(rows):
            state["done"] = []
    previous_details = previous.get("details", [])
    state["details"] = concept.pending_changes.get("_impact", [])
    old_conflicts = {item["section"] for item in previous_details if item.get("is_conflict")}
    new_conflicts = {item["section"] for item in state["details"] if item.get("is_conflict")}
    state.pop("revision_feedback", None)
    if new_conflicts - old_conflicts and previous_details:
        state["revision_feedback"] = "revision_new_conflict"
    elif old_conflicts and not new_conflicts:
        state["revision_feedback"] = "revision_cleared"
    elif rows and previous.get("count") and previous.get("revision") != concept.revision:
        state["revision_feedback"] = "proposal_updated"
    collection = st.session_state.setdefault(f"concept_collection_{project_id}", {"mode": "menu"})
    path = memory_path(user_id, project_id)
    if collection.get("reaction_path") != path:
        collection["reaction_path"] = path
        collection["reaction_preferences"] = load_memory(path)
        behavior = collection["reaction_preferences"]["behavior"]
        behavior["after_break"] = after_break(behavior)
        store_memory(path, collection["reaction_preferences"])
    if collection.pop("recovery_attempt", False):
        for recovered_field in collection.get("recover", []):
            if (getattr(concept, recovered_field).value or "").strip():
                collection["recovery_outcome"] = "recover_partial"
                break
    collection["paused"] = bool(rows and state.get("paused"))
    if collection.get("mode") in ("list", "confirmed") and not _collected_fields(concept):
        collection["mode"] = "menu"
    visible_rows = rows if not collection["paused"] else []
    levels = {}
    for level, key, _ in warnings:
        area, _, field = key.partition(".")
        if area == "concept":
            levels.setdefault(field, level)
    fields = _outline_focus(concept, visible_rows, state, collection, messages)
    completed_sections, timeline_items = _build_timeline(concept, levels, rows=rows, review_state=state)
    render_workspace_styles()
    st.html(focus_styles(_focus_groups(fields)))

    with st.container(key="concept_workspace"):

        # TOP SECTION: THREE-STAGE JOURNEY

        with st.container(key="concept_workspace_top"):

            render_navigation("concept", back_page="intro")

            # Global progress advances only after the user accepts a Concept section.
            render_workflow_progress(
                active_step=1,
                completed_items=completed_sections,
                total_items=len(CONCEPT_SECTIONS),
            )
            render_workflow_progress_palette()

        sidebar_column, conversation_column = st.columns(
            [0.28, 0.72],
            gap="small",
        )

        with sidebar_column:
            _render_sidebar(concept, completed_sections, timeline_items)

        with conversation_column:
            submission_error = st.session_state.pop("concept_submission_error", None)
            preferences = collection["reaction_preferences"]
            before = deepcopy(preferences)
            refresh_reaction(st.session_state, concept, rows, state, collection, submission_error, messages)
            user_message = _render_conversation(messages, visible_rows, state, concept, collection, submission_error)
            story_message = bool(user_message and user_message.startswith("@tars:story:"))
            if story_message:
                mode = collection.get("mode", "menu")
                field = collection.get("field")
                reading_item = mode == "item" and field not in missing_fields(concept)
                if not visible_rows and (mode in ("list", "confirmed") or reading_item):
                    collection["mode"] = "menu"
                user_message = user_message.removeprefix("@tars:story:")
            if user_message and not story_message and _is_personality_home(visible_rows, collection):
                choice = _collection_action(user_message, concept, collection)
                command = None
                if choice is None or choice.startswith("personality_"):
                    previous_reply = ""
                    for message in reversed(messages):
                        if message.role == "assistant":
                            previous_reply = str(message.content or "")[:600]
                            break
                    command = resolve_home_personality_command(user_message, collection, previous_reply)
                if command:
                    collection["personality_reply"] = apply_home_personality_command(command, collection)
                    st.rerun()
            if user_message:
                collection.pop("personality_reply", None)
                collection.pop("personality_pending", None)
                collection.pop("personality_clarification", None)
            if user_message and not user_message.startswith("@tars:"):
                preferences["behavior"]["last_active"] = time()
            if preferences != before:
                store_memory(path, preferences)

        # Apply the global button standard to the Concept transition action.
        # Its wrapper above continues to control placement; buttons.py owns all
        # visual styling and interaction states.
        _render_workspace_controls(concept)
        if user_message and visible_revision is not None and visible_revision != concept.revision:
            collection["error_event"] = "stale_proposal"
            st.session_state["concept_submission_error"] = "The proposal changed. Review it again, COOP."
            st.rerun()
        _submit_message(services, user_id, project_id, user_message, visible_revision,
                        rows, state, concept, collection, len(messages), story_message=story_message)


# ============================================================
# MANUAL TESTS
# ============================================================
# 1. Submit an idea and verify one complete exchange appears.
#    Verify reactions stay stable across reruns and do not enter the message history.
# 2. Inspect a connected edit, skip one item and check it returns before confirmation.
# 3. Trigger a stale proposal and verify the message stays inside the TARS output.
#    Open an empty tile. Verify only Home and the tile appear until one section has text.
#    Rerun, then leave and reopen. Only re-entry should draw a new question.
# 4. Collect sections and confirm one, then all seven. Check empty sections cannot be confirmed.
# 5. Reopen the workspace and verify the opening message is not duplicated.
#    A welcome that asks for an idea pulses Story Idea while its status stays NOT STARTED.
#    A welcome offering an idea, genre or world pulses all three tiles.
# 6. Collect seven drafts, then confirm World. One frame splits into rows 1-2 and 4-7.
# 7. Inspect an edit with a related warning. Verify the warning has a status and only the requested change pulses.

if __name__ == "__main__":
    from types import SimpleNamespace

    proposal_rows = review.affected({
        "story_idea": {"previous": "Orra at dawn.", "value": "Night City at dawn."},
        "world": {"previous": "Orra", "value": "Night City"},
        "_adjustments": ["concept.world"],
    })
    proposal = review.begin(proposal_rows, [("II", "concept.atmosphere", "The city's tone will change.")])
    proposal_focus = _outline_focus(None, proposal_rows, proposal, {}, [])
    print("Requested change outline focus", proposal_focus)
    assert proposal_focus == {"story_idea"}
    proposal.update(step="item", index=1)
    assert _outline_focus(None, proposal_rows, proposal, {}, []) == set()

    welcome = ("Glad to be along for the ride, Coop. What's on your mind for this new story? "
               "Feel free to share any ideas or inspirations you have.")
    for text, suggested, expected in (
        (welcome, [], {"story_idea"}),
        ("Perhaps you can start by sharing a brief idea or theme you have in mind.", [], {"story_idea"}),
        ("Share your inspirations.", [], {"story_idea"}),
        ("Which genre interests you?", [], {"genre"}),
        ("Where does your story take place?", [], {"world"}),
        ("Who is your story about?", [], {"main_characters"}),
        ("What mood should we establish?", [], {"atmosphere"}),
        ("What stands in their way?", [], {"main_conflict"}),
        ("Where do you want the story to go?", [], {"story_direction"}),
        ("Who takes the lead?", ["main_characters"], {"main_characters"}),
        ("Share any ideas, genres or settings you like.", ["story_idea"], {"story_idea", "genre", "world"}),
        ("Do you have a story idea or concept in mind, or should we start with the genre first?",
         ["genre"], {"story_idea", "genre"}),
        ("What story idea and genre would you like to explore?", [], {"story_idea", "genre"}),
        ("Welcome aboard, Coop.", [], set()),
    ):
        messages = [SimpleNamespace(role="assistant", content=text)]
        focus = _question_focus(messages, {"focus_message": text, "focused_sections": suggested})
        print("Opening focus", text, focus)
        assert focus == expected

    remaining = ["main_characters", "atmosphere", "main_conflict", "story_direction"]
    for text, expected in (
        ("We've established the genre, world, and story idea. Now, let's delve into the main "
         "characters and atmosphere. Who are the key players in this narrative, and what kind "
         "of atmosphere are you aiming for?", {"main_characters", "atmosphere"}),
        ("You've outlined a compelling cast of characters, Coop. Let's focus on the atmosphere "
         "next. How do you envision the mood and tone of the story?", {"atmosphere"}),
        ("Who are the key players?", {"main_characters"}),
        ("Could you share the direction you envision for the story?", {"story_direction"}),
        ("We can keep it distinct from the mood. Let me know which element to explore next.", set()),
        ("The world is established. How do you envision the mood and tone?", {"atmosphere"}),
        ("Let's explore the main conflict and story direction. Which comes first?",
         {"main_conflict", "story_direction"}),
        ("We've established the genre, world, and story idea. What's next?", set()),
    ):
        messages = [SimpleNamespace(role="user", content="My draft"),
                    SimpleNamespace(role="assistant", content=text)]
        for collection in ({"focus_message": text, "focused_sections": remaining}, {}):
            focus = _question_focus(messages, collection)
            print("Follow-up focus", text, focus)
            assert focus == expected
