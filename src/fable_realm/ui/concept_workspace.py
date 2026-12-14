"""Concept outline, conversation view and message submission."""

from ._assets import read_ui_asset
from ..application.concept_service import (
    concept_change_decision, concept_proposal_message, concept_proposal_preview,
)

from html import escape
import hashlib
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

def _build_timeline(concept):
    completed_sections = 0
    timeline_items = []

    for index, (section_name, label) in enumerate(
        CONCEPT_SECTIONS.items(),
        start=1,
    ):

        section = getattr(concept, section_name)

        if section.accepted and section_name not in concept.pending_changes:
            status_class = "accepted"
            status_label = "CONFIRMED"
            status_icon = "✓"
            completed_sections += 1

        elif section.value:
            status_class = "review"
            status_label = "AWAITING CONFIRMATION"
            status_icon = "↻"

        else:
            status_class = "empty"
            status_label = "NOT STARTED"
            status_icon = "＋"

        timeline_items.append(
            f"""
            <div class="concept-section-row {status_class}">
                <span class="concept-section-number">{index:02d}</span>
                <span class="concept-section-name">{escape(label)}</span>
                <span class="concept-section-state">
                    <span class="concept-section-icon">{status_icon}</span>
                    {status_label}
                </span>
            </div>
            """
        )

    return completed_sections, timeline_items


# ============================================================
# RENDER SIDEBAR
# ============================================================

def _render_sidebar(concept, completed_sections, timeline_items):
    with st.container(key="concept_sidebar"):

        st.html(
            f"""
                    <div class="concept-sidebar-heading">
                        <div>
                            <div class="concept-eyebrow">STORY DEVELOPMENT · STEP ONE</div>
                            <div class="concept-sidebar-title" style="position: relative; overflow: visible;">The Concept Outline<span class="fable-stage-subtitle" style="position: absolute; top: calc(100% + 6px); left: 0; display: block; font: 400 11px/1.4 Georgia, serif; color: rgba(224,214,196,.55); letter-spacing: normal; margin: 0; white-space: nowrap; pointer-events: none;">Define your story’s vision.</span></div>
                        </div>
                        <div class="concept-sidebar-count">
                            <span class="concept-sidebar-count-value">{completed_sections}/{len(CONCEPT_SECTIONS)}</span>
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

def _render_conversation(messages, pending_changes=None):
    with st.container(key="concept_conversation"):

        render_coauthor_header(
            wrapper_class="concept-conversation-heading",
            show_description=False,
            show_bios_tabs=True,
        )

        animate_latest_coauthor = st.session_state.pop(
            "concept_coauthor_animate_latest", False
        )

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
                    "CONCEPT UPDATE SAVED.\n\n"
                    "Your latest detail is now part of the story. "
                    "What would you like to develop next?"
                )

        # Proposals created by the old UI can be shown without reissuing the request.
        if pending_changes and (
            "Review the proposed text below. Would you like to confirm these changes?"
            in latest_assistant_message
        ):
            latest_assistant_message = concept_proposal_message(pending_changes)

        if st.session_state.pop('concept_coauthor_startup_intro_pending', False):
            startup_intro = COAUTHOR_STARTUP_MESSAGE
        else:
            startup_intro = None

        latest_assistant_hash = hashlib.sha1(
            f"{len(messages)}:{latest_assistant_message}".encode("utf-8")
        ).hexdigest()[:12]

        user_message = render_coauthor_workspace(
            message=latest_assistant_message,
            message_id=f"concept-current-{latest_assistant_hash}",
            intro_message=startup_intro,
            command_key="concept",
            immediate_command=concept_change_decision if pending_changes else None,
            command_placeholder="Write your message...",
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

def _submit_message(services, user_id, project_id, user_message, visible_revision):
    if user_message:

        try:
            services["concept_service"].process_message(
                project_id=project_id,
                user_message=user_message,
                model=DEFAULT_MODEL,
                visible_revision=visible_revision,
                user_id=user_id,
            )
            st.session_state["concept_coauthor_animate_latest"] = True

            st.rerun()

        except Exception as error:
            # Refresh the terminal after a failed submission so it stops thinking.
            st.session_state["concept_submission_error"] = f"Could not process your message: {error}"
            st.rerun()


# ============================================================
# REVIEW PENDING CHANGES
# ============================================================

def _render_pending_changes(service, project_id, user_id, concept):
    if not concept.pending_changes:
        return

    with st.container(key="concept_proposal_drawer"):
        with st.expander("Review proposed changes"):
            for label, previous, proposed in concept_proposal_preview(concept.pending_changes):
                st.markdown(f"**{label}**")
                current_column, proposed_column = st.columns(2)
                current_column.caption("Current")
                if previous is None:
                    current_column.text("Unavailable for this proposal.")
                else:
                    current_column.text(previous or "Empty")
                proposed_column.caption("Proposed")
                proposed_column.text(proposed)

            confirm_column, discard_column = st.columns(2)
            # A click belongs to the revision for which the controls were rendered.
            key = f"{project_id}_{concept.revision}"
            confirmed = confirm_column.button("Confirm changes", key=f"concept_confirm_{key}")
            discarded = discard_column.button("Discard changes", key=f"concept_discard_{key}")
    if confirmed or discarded:
        try:
            service.resolve_pending_changes(project_id, user_id, concept.revision, confirmed)
        except Exception as error:
            st.error(f"Could not resolve the proposal: {error}")
        else:
            st.session_state["concept_coauthor_animate_latest"] = True
            st.rerun()


# ============================================================
# RENDER WORKSPACE
# ============================================================

def render_workspace(services, user_id, project_id, concept, messages):
    revision_key = f"concept_visible_revision_{project_id}"
    visible_revision = st.session_state.get(revision_key)
    st.session_state[revision_key] = concept.revision
    completed_sections, timeline_items = _build_timeline(concept)
    render_workspace_styles()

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
            if submission_error:
                st.error(submission_error)
            with st.container(key="concept_tars_and_proposal"):
                user_message = _render_conversation(messages, concept.pending_changes)
                _render_pending_changes(services["concept_service"], project_id, user_id, concept)

        # Apply the global button standard to the Concept transition action.
        # Its wrapper above continues to control placement; buttons.py owns all
        # visual styling and interaction states.
        _render_workspace_controls(concept)
        _submit_message(services, user_id, project_id, user_message, visible_revision)


# ============================================================
# MANUAL TESTS
# ============================================================
# 1. Submit an idea and verify one complete exchange appears.
# 2. Reopen the workspace and verify the opening message is not duplicated.
