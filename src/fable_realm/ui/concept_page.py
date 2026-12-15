"""Concept entry point and conversation startup."""

import streamlit as st
from src.fable_realm.ui.loading_screen import fullscreen_loading_screen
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
        try:
            stages = _get_intro_stage_states(services, user_id, project_id)
        except Exception:
            st.error("Could not check the project stage. Please retry.")
            _signal_concept_render_ready()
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

    # Check the current project again because another session may have entered Studio.
    try:
        if project_id is not None:
            project = services["studio_service"].project(project_id, user_id)
        else:
            project = None

        if project is None or project.story_id is None:
            concept, messages = services["concept_service"].get_concept(
                project_id=project_id,
                user_id=user_id,
            )
    except Exception:
        st.error("Could not load the project. Please try again.")
        _signal_concept_render_ready()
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

    if not messages:

        try:

            with fullscreen_loading_screen("Preparing your creative space.."):
                services["concept_service"].start_conversation(
                    project_id=project_id,
                    model=DEFAULT_MODEL,
                    user_id=user_id,
                )
            st.session_state["concept_coauthor_animate_latest"] = True
            st.session_state["concept_coauthor_startup_intro_pending"] = True

            st.rerun()

        except Exception as error:
            st.error(f"Could not start the conversation: {error}")
            _signal_concept_render_ready()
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
