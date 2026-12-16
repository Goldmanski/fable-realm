"""Concept entry point and conversation startup."""

import logging
from time import monotonic

from psycopg2 import OperationalError
import streamlit as st
from src.fable_realm.ui.loading_screen import fullscreen_loading_screen
from .my_stories_navigation import record_project_visit
from .concept_state import (
    CONCEPT_SECTIONS,
    DEFAULT_MODEL,
    _get_intro_stage_states,
    _signal_concept_render_ready,
    create_concept_project,
)
from .concept_intro import (
    load_concept_background,
    render_intro,
)
from .concept_workspace import (
    format_html_value,
    render_workspace,
    show_concept_overview,
)


# ============================================================
# RENDER CONCEPT
# ============================================================

def _concept_retry(message, error=None):
    if isinstance(error, OperationalError):
        logging.getLogger(__name__).warning("Concept database operation failed (%s).", error.pgcode or "connection")
        message = "Could not reach the project database. Try again."
    elif error is not None:
        logging.getLogger(__name__).exception("Could not open Concept.")
    st.error(message)
    st.button("Retry", key="concept_retry")
    _signal_concept_render_ready()


def render_concept(services, user_id):

    start_error = st.session_state.pop("concept_start_error", None)
    if start_error:
        st.error(start_error)

    project_id = st.session_state.get("concept_project_id")

    workspace_active = st.session_state.get(
        "concept_workspace_active",
        False,
    )

    if not workspace_active:
        st.session_state.pop("concept_dialogue_project", None)
        st.session_state.pop("concept_navigation_snapshot", None)
        st.session_state.pop("concept_navigation_reads", None)
        try:
            stages = _get_intro_stage_states(services, user_id, project_id)
        except Exception as error:
            _concept_retry("Could not check the project stage. Please retry.", error)
            return
        default_stage = "concept"
        for stage in ("concept", "blueprint", "studio", "final-story"):
            if stages.get(stage) == "available":
                default_stage = stage
                break

        render_intro(services, user_id, project_id, stages, default_stage, start_error)
        return

    # ========================================================
    # LOAD PROJECT AND CONCEPT
    # ========================================================

    snapshot = st.session_state.get("concept_navigation_snapshot")
    remaining_reads = st.session_state.pop("concept_navigation_reads", 0)
    identity = (project_id, user_id)
    if remaining_reads and snapshot and snapshot[0] == identity and monotonic() - snapshot[1] < 30:
        project, concept, messages = snapshot[2:]
        if remaining_reads > 1:
            st.session_state["concept_navigation_reads"] = remaining_reads - 1
    else:
        # Refresh the project before any editing or conversation request.
        st.session_state.pop("concept_navigation_snapshot", None)
        try:
            project, concept, messages = services["concept_service"].load_workspace(project_id, user_id)
            if concept is not None and messages:
                st.session_state["concept_navigation_snapshot"] = (
                    identity, monotonic(), project, concept, messages,
                )
        except Exception as error:
            _concept_retry("Could not load the project. Please try again.", error)
            return

    if project is not None and project.story_id is not None:
        from .story_origin_summary import render_origin
        render_origin(services, project_id, user_id, "concept")
        _signal_concept_render_ready()
        return

    if concept is None:
        st.error("Concept could not be found.")
        _signal_concept_render_ready()
        return

    # ========================================================
    # AUTOMATICALLY START CONVERSATION
    # ========================================================

    record_project_visit(services, user_id, project_id, "concept")
    if not messages:
        if st.session_state.get("saved_project_entry") == "concept":
            st.info("This project has no saved conversation yet.")
            if not st.button("START CONVERSATION", key="concept_begin_saved_conversation"):
                _signal_concept_render_ready()
                return
            st.session_state.pop("saved_project_entry", None)

        try:

            with fullscreen_loading_screen("Preparing your creative space.."):
                opening = services["concept_service"].start_conversation(
                    project_id=project_id,
                    model=DEFAULT_MODEL,
                    user_id=user_id,
                    include_focus=True,
                )
            if opening:
                message, fields = opening
                collection = st.session_state.setdefault(f"concept_collection_{project_id}", {"mode": "menu"})
                collection["focus_message"] = message.content.strip()
                collection["focused_sections"] = fields
            st.session_state["concept_coauthor_animate_latest"] = True
            st.session_state["concept_coauthor_startup_intro_pending"] = True

            st.rerun()

        except Exception as error:
            _concept_retry("Could not start the conversation. Please try again.", error)
            return

    if (st.session_state.get("concept_dialogue_project") != project_id
            or st.session_state.get("_fable_last_rendered_page") != "concept"):
        collection = st.session_state.setdefault(f"concept_collection_{project_id}", {"mode": "menu"})
        collection.setdefault("dialogue_action", "return")
    st.session_state["concept_dialogue_project"] = project_id
    render_workspace(services, user_id, project_id, concept, messages)
    _signal_concept_render_ready()


# ============================================================
# MANUAL TESTS
# ============================================================

if __name__ == "__main__":

    # --------------------------------------------------------
    # TEST INITIAL STAGE ACCESS
    # --------------------------------------------------------

    states = _get_intro_stage_states({}, "author", None)
    assert states["concept"] == "available"
    assert states["blueprint"] == "locked"
    assert states["studio"] == "locked"

    print("INITIAL STAGE ACCESS PASSED")

    # --------------------------------------------------------
    # TEST HTML ESCAPING
    # --------------------------------------------------------

    assert format_html_value(["Ada & Sol", "<map>"]) == "Ada &amp; Sol<br>&lt;map&gt;"

    print("HTML ESCAPING PASSED")

    print("\n--- ALL TESTS PASSED ---")
