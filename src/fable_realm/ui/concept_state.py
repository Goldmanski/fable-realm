"""Concept project setup and workflow navigation."""
from ..domain.story_origin import CONCEPT_FIELDS

from ..application.studio_service import initial_stages
from ._assets import read_ui_asset

from uuid import uuid4
import streamlit as st
import streamlit.components.v1 as components


DEFAULT_MODEL = "gpt-4o"


CONCEPT_SECTIONS = {}
for field_name in CONCEPT_FIELDS:
    CONCEPT_SECTIONS[field_name] = field_name.replace("_", " ").title()


# ============================================================
# START CONCEPT WORKSPACE
# ============================================================

def _start_concept_workspace(services, user_id):
    try:
        if st.session_state.get("concept_project_id") is None:
            create_concept_project(services=services, user_id=user_id)

        st.session_state["concept_workspace_active"] = True
        st.session_state.pop("concept_start_error", None)
    except Exception as error:
        st.session_state["concept_start_error"] = (
            f"Could not create the project: {error}"
        )


# ============================================================
# RETURN TO HOME
# ============================================================

def _return_to_home():
    st.session_state["concept_workspace_active"] = False
    st.session_state["current_page"] = "home"


# ============================================================
# CONTINUE TO BLUEPRINT
# ============================================================

def _continue_to_blueprint(is_locked=False):
    if is_locked:
        return
    st.session_state["blueprint_scroll_reset_token"] = (
        st.session_state.get("blueprint_scroll_reset_token", 0) + 1
    )
    st.session_state["current_page"] = "blueprint"


# ============================================================
# OPEN CONCEPT INTRO STAGE
# ============================================================

def _open_concept_intro_stage(services, user_id, is_locked=False):
    if is_locked:
        return

    # The Concept stage is the first step after the intro map. Create the
    # project here when the user has not started one from Home yet.
    _start_concept_workspace(services, user_id)

    if st.session_state.get("concept_workspace_active"):
        st.session_state["current_page"] = "concept"


# ============================================================
# CONTINUE TO STUDIO
# ============================================================

def _continue_to_studio(is_locked=False):
    if is_locked:
        return
    st.session_state["current_page"] = "studio"


# ============================================================
# CONTINUE TO FINAL STORY
# ============================================================

def _continue_to_final_story(is_locked=False):
    if is_locked:
        return
    st.session_state["current_page"] = "final_story"


# ============================================================
# SIGNAL CONCEPT RENDER READY
# ============================================================

def _signal_concept_render_ready():
    """Release the intro-map transition after the Concept workspace is ready.

    This follows the same page-swap and layout-stability handshake used by
    Blueprint. The helper is also called on error returns so the loading layer
    cannot hide a visible Streamlit error indefinitely.
    """
    with st.container(key="concept_render_ready_helper"):
        components.html(
            read_ui_asset("concept_state/signal_concept_render_ready.html"),
            height=0,
            scrolling=False,
        )


# ============================================================
# GET INTRO STAGE STATES
# ============================================================

def _get_intro_stage_states(services, user_id, project_id):
    if project_id is None:
        return initial_stages()
    return services["studio_service"].stages(project_id, user_id)


# ============================================================
# CREATE CONCEPT PROJECT
# ============================================================

def create_concept_project(services, user_id):

    project, concept = services["project_creation_service"].create_concept_project(
        project_id=str(uuid4()),
        project_title="Untitled Story",
        user_id=user_id,
    )

    st.session_state["concept_project_id"] = project.id


# ============================================================
# MANUAL TESTS
# ============================================================
# 1. Open a new project. Check that the first available stage is Concept.
# 2. Open a saved story with no Blueprint. Studio must be available.
