"""Orchestrate the editable plan and delegate each panel to its own module."""
import streamlit as st
from ._assets import read_ui_asset
from .blueprint_state import BLUEPRINT_SECTIONS, DEFAULT_MODEL, format_value, parse_value
from .blueprint_layout import _signal_blueprint_render_ready, finish_layout
from .blueprint_editor import render_editor
from .blueprint_overview import render_overview, render_approval
from .coauthor_blueprint import render_suggestions
from .my_stories_navigation import record_project_visit


# ============================================================
# RENDER BLUEPRINT
# ============================================================

def render_blueprint(services, user_id):

    project_id = st.session_state.get("concept_project_id")

    if project_id is None:
        st.error("No active project found.")
        _signal_blueprint_render_ready()
        return


    # Check the current project again because another session may have entered Studio.
    try:
        project = services["studio_service"].project(project_id, user_id)
    except Exception:
        st.error("Could not load the project. Please try again.")
        _signal_blueprint_render_ready()
        return

    if project.story_id is not None:
        from .story_origin_summary import render_origin
        render_origin(services, project_id, user_id, "blueprint")
        _signal_blueprint_render_ready()
        return

    blueprint_service = services["blueprint_service"]
    project_creation_service = services["project_creation_service"]

    # LOAD AN EXISTING BLUEPRINT FIRST; SHOW THE LOADER ONLY IF GENERATION IS NEEDED

    try:
        services["concept_service"].reconcile_blueprint(project_id, user_id)
        blueprint = blueprint_service.get_blueprint(
            project_id=project_id,
            user_id=user_id,
        )
    except Exception as error:
        st.error(f"Could not load the Blueprint: {error}")
        _signal_blueprint_render_ready()
        return

    if blueprint is None:
        if st.session_state.get("saved_project_entry") == "blueprint":
            st.error("No saved Blueprint is available. You can reopen Concept from My Stories.")
            _signal_blueprint_render_ready()
            return

        st.html(read_ui_asset("blueprint/generating.html"))

        try:
            with st.spinner("Generating your Story Blueprint..."):
                _, blueprint = project_creation_service.generate_project_blueprint(
                    project_id=project_id,
                    model=DEFAULT_MODEL,
                    user_id=user_id,
                )
        except Exception as error:
            st.error(f"Could not generate the Blueprint: {error}")
            _signal_blueprint_render_ready()
            return

        if blueprint is None:
            st.error("Blueprint generation finished without returning a result.")
            _signal_blueprint_render_ready()
            return

    # Button clicks rerun this script before the editor handles the action.
    # Preserve the version the author actually saw on the previous render.
    visible_revision = blueprint.revision
    if st.session_state.get("_blueprint_loaded_project_id") == project_id:
        visible_revision = st.session_state.get("blueprint_visible_revision", blueprint.revision)
    st.session_state["blueprint_visible_revision"] = blueprint.revision
    st.session_state["_blueprint_loaded_project_id"] = project_id

    # INITIALIZE SELECTED SECTION

    if "blueprint_active_section" not in st.session_state:
        st.session_state["blueprint_active_section"] = "title"

    active_section = st.session_state["blueprint_active_section"]

    if active_section not in BLUEPRINT_SECTIONS:
        active_section = "title"
        st.session_state["blueprint_active_section"] = active_section

    if st.session_state.pop("saved_project_entry", None) == "blueprint":
        st.session_state["blueprint_tars_home"] = f"blueprint-{project_id}-{active_section}"

    record_project_visit(services, user_id, project_id, "blueprint")
    editor_revision = st.session_state.get("blueprint_editor_revision", 0)

    accepted_sections = 0
    sections_in_review = 0
    for section_name in BLUEPRINT_SECTIONS:
        section = getattr(blueprint, section_name)
        if section.accepted:
            accepted_sections += 1
        elif section.value:
            sections_in_review += 1

    total_sections = len(BLUEPRINT_SECTIONS)
    progress_percentage = accepted_sections / total_sections * 100
    section = getattr(blueprint, active_section)
    render_overview(
        blueprint, active_section, accepted_sections, sections_in_review,
        total_sections, progress_percentage,
    )
    with st.container(key="blueprint_edit_view"):
        editor_column, context_column = st.columns([2.03, 1], gap="small")
        with editor_column, st.container(key="blueprint_editor"):
            has_changes = render_editor(
                blueprint_service, project_id, user_id, active_section,
                section, editor_revision, accepted_sections, total_sections, visible_revision, blueprint.revision,
            )
        with context_column, st.container(key="blueprint_context"):
            render_suggestions(
                blueprint_service, project_id, user_id, blueprint,
                active_section, section, editor_revision, has_changes, visible_revision,
            )
        render_approval(
            blueprint_service, project_id, user_id, accepted_sections,
            sections_in_review, total_sections, progress_percentage, visible_revision,
        )
    finish_layout()


# ============================================================
# MANUAL TESTS
# ============================================================

if __name__ == "__main__":

    # --------------------------------------------------------
    # TEST LIST SECTIONS
    # --------------------------------------------------------

    names = parse_value("main_characters", " Ada \n\n Iren ")
    assert names == ["Ada", "Iren"]
    assert format_value(names) == "Ada\nIren"

    print("LIST SECTIONS PASSED")

    # --------------------------------------------------------
    # TEST PLAIN TITLE
    # --------------------------------------------------------

    assert parse_value("title", "  Orra  ") == "Orra"

    print("PLAIN TITLE PASSED")

    print("\n--- ALL TESTS PASSED ---")
