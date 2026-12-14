import streamlit as st
import streamlit.components.v1 as components
from ._assets import read_ui_asset


# ============================================================
# BLUEPRINT LAYOUT
# ============================================================

def _signal_blueprint_render_ready():
    with st.container(key="blueprint_render_ready_helper"):
        components.html(
            read_ui_asset("blueprint/ready.html"),
            height=0,
            scrolling=False,
        )


def _render_blueprint_script(script, helper_key):
    """Render a controller script without adding vertical space to Blueprint."""

    with st.container(key=helper_key):
        try:
            st.html(script, unsafe_allow_javascript=True)
        except TypeError:
            components.html(script, height=0)


def finish_layout():
    to_overview = st.session_state.pop("blueprint_scroll_to_overview", None)
    to_editor = st.session_state.pop("blueprint_scroll_to_editor", None)
    to_studio_action = st.session_state.pop("blueprint_scroll_to_studio", False)
    if to_overview is not None or to_editor is not None or to_studio_action:
        if to_overview is not None or to_studio_action:
            target = 'overview'
        else:
            target = 'edit_view'

        # Give every scroll request unique HTML, even for the same section.
        scroll_id = st.session_state.get("blueprint_view_scroll_id", 0) + 1
        st.session_state["blueprint_view_scroll_id"] = scroll_id
        scroll_script = read_ui_asset("blueprint/scroll.html").replace("__VIEW__", target).replace("__REQUEST_ID__", str(scroll_id))
        _render_blueprint_script(scroll_script, "blueprint_view_scroll_helper")

    coauthor_height_sync_script = read_ui_asset("blueprint/coauthor_height.html")
    _render_blueprint_script(
        coauthor_height_sync_script,
        "blueprint_coauthor_height_helper",
    )

    _signal_blueprint_render_ready()


# ============================================================
# MANUAL TESTS
# ============================================================
# 1. Switch between the overview and an editor twice.
# 2. Verify each jump lands on the requested panel and the loading layer disappears.
