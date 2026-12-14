"""Studio entry point and project loading."""

import logging
from .blueprint_confirmation import confirm_studio
from .navigation import navigate_to
import streamlit as st
from src.fable_realm.ui.coauthor_impact_dialog import show_dialogue_preview, clear_preview
from src.fable_realm.domain.story_impact import find_dialogue_context
from src.fable_realm.ui.typography import render_typography_system
from src.fable_realm.ui.scrollbars import render_scrollbar_system
from src.fable_realm.ui.story_navigation import StoryNavigation
from src.fable_realm.ui.loading_screen import fullscreen_loading_screen
from .studio_layout import (
    _render_studio_header,
    _render_studio_scene_transition,
    _render_studio_styles,
    _restore_previous_studio_scroll_lock,
    _sync_studio_coauthor_workspace_layout,
    _sync_studio_scene_panel_to_image,
    _sync_studio_side_panel_heights,
    _sync_studio_structure_panel_to_scene,
    _sync_studio_viewport_workbench_height,
)
from .studio_selection import (
    _get_ordered_scene_refs,
    _get_scene_selection,
    _id_match,
    _safe_text,
)
from .studio_scene import (
    _render_scene_workspace,
    _render_story_structure,
    _render_studio_illustration_preview,
)
from .coauthor_studio import (
    DEFAULT_MODEL,
    _render_right_panel,
)
from .studio_editing import (
    _show_structure_add_dialog,
    _show_structure_delete_dialog,
)


# ============================================================
# STUDIO HEADER TITLE
# ============================================================

def _studio_header_title(project, story):
    def usable_title(value):
        title = " ".join(str(value or "").split())
        if title.casefold() in {"untitled", "untitled story"}:
            return ""
        return title

    title = usable_title(getattr(project, "title", None))
    if title:
        return title

    title = usable_title(getattr(story, "title", None))
    if title:
        return title

    return "Untitled Story"


# ============================================================
# PREPARE PROJECT SESSION
# ============================================================

def _prepare_project_session(services, project, story, user_id):
    if st.session_state.get("_studio_loaded_project_id") != str(project.id):
        st.session_state["_studio_loaded_project_id"] = str(project.id)
        st.session_state.pop("studio_illustration_preview_open", None)
        st.session_state.pop("studio_chapter_id", None)
        st.session_state.pop("studio_scene_id", None)
        st.session_state.pop("studio_chapter_picker", None)
        st.session_state.pop("studio_scene_picker", None)
        st.session_state.pop("_studio_active_chapter_id", None)
        st.session_state.pop("studio_structure_detail", None)
        st.session_state.pop("studio_structure_pending_action", None)
        st.session_state.pop("studio_selected_scene_element", None)
        st.session_state.pop("studio_coauthor_current_output", None)

    origin_key = (str(project.id), str(story.id), str(user_id))
    if st.session_state.get("studio_origin_key") != origin_key:
        try:
            st.session_state["studio_origin"] = services["story_origin_service"].read(project.id, user_id)
            st.session_state["studio_origin_key"] = origin_key
        except Exception:
            logging.exception("Original plan unavailable")
            st.session_state.pop("studio_origin", None)
            st.session_state.pop("studio_origin_key", None)
            st.warning("TARS is using current story context only.")


# ============================================================
# RENDER PENDING PREVIEW
# ============================================================

def _render_pending_preview(services, project_id, story, revision):
    pending = st.session_state.get("studio_pending_dialogue_preview")
    if pending is not None:
        if pending.project_id != str(project_id) or pending.story_id != str(story.id) or pending.base_revision != revision:
            clear_preview()
            st.warning("The story changed. Reopen the dialogue edit to create a new preview.")
        else:
            try:
                context = find_dialogue_context(
                    story, pending.chapter_id, pending.scene_id, pending.line_id,
                    pending.speaker_id, pending.before,
                )
                context_error = None
            except ValueError as error:
                context = None
                context_error = str(error)
            show_dialogue_preview(
                pending, context, context_error,
                services["story_ai_service"], DEFAULT_MODEL,
            )


# ============================================================
# RENDER STUDIO
# ============================================================

def render_studio(services, user_id):
    """Render the three-panel Studio and initialize its story on first entry."""
    render_typography_system()
    _render_studio_styles()
    render_scrollbar_system(
        '.st-key-studio_scene_workspace',
        '.st-key-studio_scene_narrative',
        '.st-key-studio_scene_narrative > [data-testid="stVerticalBlock"]',
        '.st-key-studio_right_panel .fable-coauthor-bubble',
        '.st-key-studio_right_panel textarea',
    )

    project_id = st.session_state.get("concept_project_id")
    if project_id is None:
        _render_studio_header()
        with st.container(key="studio_error_state"):
            st.error("No active project was found. Return to Home and open a project first.")
        return

    studio = services["studio_service"]
    project = None
    try:
        project = studio.project(project_id, user_id)
        requirements_key = f"studio_opening_requirements_{project_id}"
        requirements = st.session_state.get(requirements_key)
        confirmed_project = st.session_state.pop("studio_confirmed_project", None)
        if project.story_id is None:
            if confirmed_project != str(project_id):
                _render_studio_header()
                st.button("Review Studio entry", on_click=None)
                confirm_studio(project_id)
                return
            with fullscreen_loading_screen("Creating chapters, scenes and illustrations..."):
                project = studio.initialize(project, user_id, DEFAULT_MODEL, requirements)
                st.session_state.pop(requirements_key, None)
        story, revision = studio.load(project)
    except Exception as error:
        logging.exception("Studio initialization failed")
        _render_studio_header()
        with st.container(key="studio_error_state"):
            st.error(f"Studio could not be opened: {type(error).__name__}: {error}")
            if type(error).__name__ == "GeneratedStoryValidationError":
                st.info("The generated opening did not meet the requested requirements after multiple attempts. You can retry or adjust the opening length.")
            if project is not None and project.story_id is None:
                st.info("Your plan is still editable. Review it before retrying.")
                if st.button("Review opening length", key="studio_retry_entry"):
                    st.rerun()
                if st.button("Return to Blueprint", key="studio_retry_blueprint"):
                    navigate_to("blueprint")
                    st.rerun()
            else:
                st.info("Could not load the saved project. Please retry.")
        return

    _prepare_project_session(services, project, story, user_id)
    st.session_state["studio_edit_revision"] = revision
    _render_pending_preview(services, project_id, story, revision)
    chapters = story.chapters or []
    chapter, scene = _get_scene_selection(story)
    chapter_count = len(chapters)
    project_title = _studio_header_title(project, story)

    _render_studio_header(chapter_count=chapter_count)

    with st.container(key="studio_workspace"):
        with st.container(key="studio_project_header"):
            st.markdown(
                f"""
                <div class="studio-project-header-content">
                    <div>
                        <div class="studio-eyebrow fable-section-label">STORYTELLING STUDIO · STEP THREE</div>
                        <div class="studio-project-title" style="position: relative;">{_safe_text(project_title)}<span class="fable-stage-subtitle" style="position: absolute; top: calc(100% + 6px); left: 0; display: block; font: 400 11px/1.4 Georgia, serif; color: rgba(224,214,196,.55); letter-spacing: normal; margin: 0; white-space: nowrap; pointer-events: none;">Bring your story to life.</span></div>
                    </div>
                    <div class="studio-project-status fable-section-label">
                        <span class="studio-project-status-dot"></span>
                        {_safe_text(project.status or "DRAFT").upper()}
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

        with st.container(key="studio_workbench"):
            structure_column, scene_column, right_column = st.columns(
                [0.88, 2.34, 1.16],
                gap="small",
            )
            with structure_column:
                _render_story_structure(
                    story,
                    chapter,
                    scene,
                )
            with scene_column:
                _render_scene_workspace(
                    story=story,
                    studio=studio,
                    chapter=chapter,
                    scene=scene,
                )
            with right_column:
                _render_right_panel(
                    origin=st.session_state.get("studio_origin"),
                    story=story,
                    selected_scene=scene,
                    story_ai_service=services["story_ai_service"],
                    project_id=project_id,
                )

    # Keep nonvisual layout helpers out of the document's scrollable flow.
    with st.container(key="studio_layout_helpers"):
        _render_studio_scene_transition()
        StoryNavigation.styles()
        _restore_previous_studio_scroll_lock()
        _sync_studio_side_panel_heights()
        _sync_studio_coauthor_workspace_layout()
        _sync_studio_scene_panel_to_image()
        _sync_studio_structure_panel_to_scene()
        # Navigation labels wrap naturally; no marquee observer is needed.
        _sync_studio_viewport_workbench_height()

    structure_feedback = st.session_state.pop("studio_structure_feedback", None)
    if structure_feedback:
        st.error(structure_feedback)

    pending_action = st.session_state.get("studio_structure_pending_action")
    if pending_action:
        if pending_action.get("revision") != revision:
            st.session_state.pop("studio_structure_pending_action", None)
            st.error("The story changed. Select the item again to reopen the form.")
        else:
            def save_edit(edited_story):
                studio.save(
                    edited_story, project.id, user_id, pending_action["revision"]
                )

            if pending_action.get("action") == "add":
                _show_structure_add_dialog(story, save_edit, pending_action)
            elif pending_action.get("action") == "delete":
                _show_structure_delete_dialog(story, save_edit, pending_action)
    elif st.session_state.get("studio_illustration_preview_open"):
        if scene is not None and scene.illustration_id is not None:
            illustration = story.get_illustration(scene.illustration_id)
        else:
            illustration = None
        if illustration is not None:
            preview_image = studio.image(
                illustration.storage_key
            )
            _render_studio_illustration_preview(preview_image)
        else:
            st.session_state.pop("studio_illustration_preview_open", None)


# ============================================================
# MANUAL TESTS
# ============================================================

if __name__ == "__main__":

    from types import SimpleNamespace

    # --------------------------------------------------------
    # TEST SCENE ORDER
    # --------------------------------------------------------

    first = SimpleNamespace(id=1)
    second = SimpleNamespace(id=2)
    chapter = SimpleNamespace(id=10, scenes=[second, first])
    story = SimpleNamespace(chapters=[chapter])
    assert _get_ordered_scene_refs(story) == [("10", "2"), ("10", "1")]
    assert _id_match(chapter.scenes, "1") is first
    assert _id_match(chapter.scenes, "3") is None

    print("SCENE ORDER PASSED")

    # --------------------------------------------------------
    # TEST ESCAPE STORY TEXT
    # --------------------------------------------------------

    assert _safe_text("<map>") == "&lt;map&gt;"
    assert _safe_text(None) == ""

    print("ESCAPE STORY TEXT PASSED")

    print("\n--- ALL TESTS PASSED ---")
