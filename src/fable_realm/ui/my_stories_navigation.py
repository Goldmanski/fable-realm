"""Open saved work and record successful visits in the authenticated session."""

import logging

import streamlit as st
from ..domain.blueprint_section import BLUEPRINT_SECTIONS


# A browser reconnect can create a new Streamlit session. Resolve the saved
# tab location against the signed-in user before reopening a workspace.
def restore_workspace(services, user_id):
    if user_id is None:
        return
    page, _, target = st.query_params.get("workspace", "").partition(":")
    project_id, _, section = target.partition(":")
    if page not in ("blueprint", "studio") or not 1 <= len(project_id) <= 128:
        return

    studio = services["studio_service"]
    try:
        project = studio.project(project_id, user_id)
        if page == "studio" and project.story_id is None:
            if studio.stages(project.id, user_id)["studio"] != "available":
                page = "blueprint"
    except Exception:
        logging.getLogger(__name__).exception("Workspace could not be reopened.")
        st.error("Could not reopen your workspace.")
        retry, home = st.columns(2)
        retry.button("TRY AGAIN", key="workspace_retry")
        if home.button("HOME", key="workspace_home"):
            del st.query_params["workspace"]
            st.rerun()
        st.stop()

    st.session_state["concept_project_id"] = project.id
    st.session_state["current_page"] = page
    if page == "blueprint" and section in BLUEPRINT_SECTIONS:
        st.session_state["blueprint_active_section"] = section
    if page == "blueprint" or project.story_id is not None:
        st.session_state["saved_project_entry"] = page


def remember_workspace(page, user_id):
    project_id = st.session_state.get("concept_project_id")
    if user_id is not None and project_id is not None and page in ("blueprint", "studio"):
        workspace = f"{page}:{project_id}"
        section = st.session_state.get("blueprint_active_section")
        if page == "blueprint" and section in BLUEPRINT_SECTIONS:
            workspace += f":{section}"
        if st.query_params.get("workspace") != workspace:
            st.query_params["workspace"] = workspace
    elif "workspace" in st.query_params:
        del st.query_params["workspace"]


def open_saved_project(service, user_id, project_id=None, page=None, *, book_preview=False):
    try:
        entry = service.open_project(user_id, project_id, None if page == "map" else page)
    except Exception:
        logging.getLogger(__name__).exception("Saved project could not be opened.")
        st.error("Could not load the project. Please try again.")
        return
    if entry is None:
        st.info("No saved project is available.")
        return

    # Start with fresh widget state so a draft from another project cannot be submitted.
    for key in list(st.session_state.keys()):
        if not key.startswith("account_"):
            del st.session_state[key]
    st.session_state["concept_project_id"] = entry.project.id
    if page == "map":
        # Enter the existing project map without starting a conversation or generating a story.
        st.session_state["current_page"] = "concept"
        st.session_state["concept_workspace_active"] = False
        st.rerun()
        return
    st.session_state["current_page"] = entry.page
    st.session_state["concept_workspace_active"] = entry.page == "concept"
    st.session_state["saved_project_entry"] = entry.page
    if entry.page == "studio":
        st.session_state["studio_restored_location"] = (entry.chapter_id, entry.scene_id)
    elif entry.page == "final_story":
        st.session_state["reader_location"] = (entry.chapter_id, entry.scene_id)
        if book_preview:
            st.session_state["rr_book_scope"] = (user_id, entry.project.id)
    st.rerun()


def record_project_visit(services, user_id, project_id, page, chapter=None, scene=None):
    activity = services.get("project_activity_repository")
    if activity is None:
        return

    chapter_id = str(chapter.id) if chapter is not None else None
    scene_id = str(scene.id) if scene is not None else None
    visit = (user_id, str(project_id), page, chapter_id, scene_id)
    if st.session_state.get("last_recorded_project_visit") == visit:
        return

    try:
        activity.save(*visit)
    except Exception:
        logging.getLogger(__name__).exception("Project location could not be saved.")
        st.warning("Could not save your place. Try again on the next visit.")
        return
    st.session_state["last_recorded_project_visit"] = visit


# ============================================================
# MANUAL TESTS
# ============================================================
# Open a saved scene, go Home, and use Continue. The same scene opens again.
# Switching projects clears unsent drafts and pending AI actions.
# Reload an open Blueprint or Studio tab and verify that the same project opens.
# Open the same URL with another account and verify that it cannot load the project.
