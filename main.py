from src.fable_realm.domain.story_origin import BLUEPRINT_FIELDS
from src.fable_realm.ui._assets import read_ui_asset
# ============================================================
# IMPORTS
# ============================================================

import sys

import streamlit as st
import streamlit.components.v1 as components

from src.fable_realm.bootstrap import create_services
from src.fable_realm.ui.coauthor_setup import initialize_personality

from src.fable_realm.ui.home_page import render_home
from src.fable_realm.ui.journey_page import render_journey
from src.fable_realm.ui.concept_page import render_concept
from src.fable_realm.ui.blueprint_page import render_blueprint
from src.fable_realm.ui.studio_page import render_studio
from src.fable_realm.ui.coauthor_panel import gold_frame_corner_css
from src.fable_realm.ui.buttons import (
    BUTTON_GOLD,
    BUTTON_GOLD_MOVING,
    BUTTON_BLUEPRINT_RED,
    BUTTON_BLUEPRINT_RED_INACTIVE,
    BUTTON_INACTIVE,
    BUTTON_TILE,
    BUTTON_STYLES,
    render_button_system,
)


# ============================================================
# APPLICATION CONFIGURATION
# ============================================================

LOCAL_USER_ID = "local_dev_user"

BLUEPRINT_TILE_KEYS = BLUEPRINT_FIELDS


@st.cache_resource
def get_services():
    return create_services()


# ============================================================
# GLOBAL STYLES AND CONTROLS
# ============================================================

def build_blueprint_tile_targets():
    targets = []

    for section_name in BLUEPRINT_TILE_KEYS:
        tile = f".st-key-blueprint_item_{section_name}"
        target = {
            "selector": f'{tile} [data-testid="stButton"] button',
            "variant": BUTTON_TILE,
            "moving_light": False,
            "selected_when": f'{tile}:has(button[kind="primary"])',
        }
        targets.append(target)

    return targets


def render_global_controls():
    # Preload the layout before the author moves from Concept to Blueprint.
    with st.container(key="app_layout_preload"):
        components.html(
            BLUEPRINT_LAYOUT_PRELOAD_HTML,
            width=1,
            height=0,
            scrolling=False,
        )

    with st.container(key="app_fullscreen_control"):

        components.html(
            FULLSCREEN_HTML,
            width=48,
            height=48,
            scrolling=False,
        )

    st.button(
        "↻",
        key="app_refresh_button",
    )

    blueprint_tile_targets = build_blueprint_tile_targets()

    # The Blueprint workflow actions share the global button system.
    # The final approval action keeps its dedicated red active/inactive palette.
    blueprint_action_targets = [
        {
            "selector": ".st-key-blueprint_studio_action [data-testid='stButton'] button",
            "variant": BUTTON_GOLD_MOVING,
        },
        {
            "selector": ".st-key-blueprint_studio_action .blueprint-locked-action",
            "variant": BUTTON_INACTIVE,
            "moving_light": False,
        },
        {
            "selector": ".st-key-blueprint_save_action [data-testid='stButton'] button",
            "variant": BUTTON_GOLD_MOVING,
        },
        {
            "selector": ".st-key-blueprint_save_action .blueprint-locked-action",
            "variant": BUTTON_INACTIVE,
            "moving_light": False,
        },
        {
            "selector": ".st-key-blueprint_overview_action [data-testid='stButton'] button",
            "variant": BUTTON_GOLD,
            "moving_light": False,
        },
        {
            "selector": ".st-key-blueprint_editor [class*='st-key-blueprint_accept_action_'] [data-testid='stButton'] button",
            "variant": BUTTON_GOLD_MOVING,
            "inactive_when": (
                ".st-key-blueprint_editor [class*='st-key-blueprint_accept_action_'] "
                ".blueprint-accept-state-marker--locked"
            ),
            "active_selector": (
                ".st-key-blueprint_editor [class*='st-key-blueprint_accept_action_'] "
                ".blueprint-accept-state-marker--ready"
            ),
            "inactive_style_selector": (
                ".st-key-blueprint_editor "
                "[class*='st-key-blueprint_accept_action_']:has("
                ".blueprint-accept-state-marker--locked) "
                "[data-testid='stButton'] button"
            ),
        },
        {
            "selector": ".st-key-blueprint_approve_all [data-testid='stButton'] button",
            "variant": BUTTON_BLUEPRINT_RED,
            "moving_light": True,
        },
        {
            "selector": ".st-key-blueprint_approval .blueprint-approval-inactive-action",
            "variant": BUTTON_BLUEPRINT_RED_INACTIVE,
            "moving_light": False,
        },
    ]

    render_button_system(
        [
            {
                "selector": ".st-key-app_refresh_button button",
                "variant": BUTTON_GOLD,
                "icon": True,
                "moving_light": False,
            },
            *blueprint_tile_targets,
            *blueprint_action_targets,
        ],
        helper_key="app_refresh_button_system",
    )


# ============================================================
# PAGE NAVIGATION
# ============================================================

def render_blueprint_page(services):
    # A rerun inside the editor should preserve the current scroll position.
    previous_page = st.session_state.get("_fable_last_rendered_page")
    scroll_reset_token = st.session_state.pop(
        "blueprint_scroll_reset_token",
        None,
    )
    reset_blueprint_scroll = (
        scroll_reset_token is not None
        or previous_page != "blueprint"
    )

    render_blueprint(
        services=services,
        user_id=LOCAL_USER_ID,
    )

    if reset_blueprint_scroll:
        # A newer reset supersedes any delayed callbacks from an older render.
        previous_id = st.session_state.get("_fable_blueprint_reset_render_id", 0)
        reset_id = previous_id + 1
        st.session_state["_fable_blueprint_reset_render_id"] = reset_id

        reset_html = BLUEPRINT_SCROLL_RESET_HTML.replace(
            "__RESET_RENDER_ID__", str(reset_id)
        )
        components.html(reset_html, height=0, scrolling=False)


def render_current_page(services):
    if "current_page" not in st.session_state:
        st.session_state["current_page"] = "home"

    current_page = st.session_state["current_page"]

    if current_page == "home":
        render_home()

    elif current_page == "journey":
        render_journey()

    elif current_page == "concept":
        render_concept(
            services=services,
            user_id=LOCAL_USER_ID,
        )

    elif current_page == "blueprint":
        render_blueprint_page(services)

    elif current_page in ("concept_summary", "blueprint_summary"):
        from src.fable_realm.ui.story_origin_summary import render_origin
        project_id = st.session_state.get("concept_project_id")
        render_origin(services, project_id, LOCAL_USER_ID, current_page.removesuffix("_summary"))

    elif current_page == "studio":
        render_studio(
            services=services,
            user_id=LOCAL_USER_ID,
        )

    st.session_state["_fable_last_rendered_page"] = current_page


# ============================================================
# APPLICATION ENTRY POINT
# ============================================================

def main():
    st.set_page_config(
        page_title="Fable Realm",
        page_icon="📖",
        layout="wide",
    )

    initialize_personality(LOCAL_USER_ID)
    st.html(GLOBAL_STYLES)
    render_blueprint_frame_styles()
    render_global_controls()

    services = get_services()
    render_current_page(services)


# ============================================================
# BLUEPRINT FRAME STYLES
# ============================================================

def render_blueprint_frame_styles():
    st.html(
        "<style>"
        + gold_frame_corner_css((".st-key-blueprint_topbar",), inner_radius=12)
        + gold_frame_corner_css(
            (
                ".st-key-blueprint_group_seed",
                ".st-key-blueprint_group_world",
                ".st-key-blueprint_group_arc",
            ),
            inner_radius=11,
        )
        + gold_frame_corner_css(
            (
                ".st-key-blueprint_editor",
                ".st-key-blueprint_context",
                ".st-key-blueprint_approval",
            ),
            inner_radius=12,
        )
        + ".blueprint-group-head::before, .blueprint-group-head::after, "
        + ".blueprint-section-meta::before, .blueprint-section-meta::after, "
        + ".blueprint-context-head::before, .blueprint-context-head::after "
        + "{ content:none !important; }"
        + "</style>"
    )


# ============================================================
# GLOBAL STYLES
# ============================================================

GLOBAL_STYLES = read_ui_asset("app/global_styles.html")


# ============================================================
# BLUEPRINT LAYOUT PRELOAD
# ============================================================

BLUEPRINT_LAYOUT_PRELOAD_HTML = read_ui_asset("blueprint/preload.html")


# ============================================================
# FULLSCREEN CONTROL
# ============================================================

FULLSCREEN_HTML = read_ui_asset("app/fullscreen.html")

FULLSCREEN_HTML = FULLSCREEN_HTML.replace(
    "<style>",
    "<style>\n" + BUTTON_STYLES,
    1,
)


# ============================================================
# BLUEPRINT SCROLL RESET
# ============================================================

BLUEPRINT_SCROLL_RESET_HTML = read_ui_asset("blueprint/reset_scroll.html")


# ============================================================
# START THE STREAMLIT APPLICATION
# ============================================================

if __name__ == "__main__" and sys.argv[1:] != ["--manual-tests"]:
    main()


# ============================================================
# MANUAL TESTS
# ============================================================

# Run from the project directory with python main.py --manual-tests
if __name__ == "__main__" and sys.argv[1:] == ["--manual-tests"]:
    from unittest.mock import patch

    # --------------------------------------------------------
    # TEST 1: CHECK BLUEPRINT BUTTON TARGETS
    # --------------------------------------------------------

    targets = build_blueprint_tile_targets()
    assert len(targets) == len(BLUEPRINT_TILE_KEYS)
    assert targets[0]["selector"] == '.st-key-blueprint_item_title [data-testid="stButton"] button'
    print("TEST 1 PASSED")

    # Use a separate session so these tests never open a real project.
    services = object()
    session = {}

    with patch.object(st, "session_state", session):
        # --------------------------------------------------------
        # TEST 2: OPEN THE HOME PAGE BY DEFAULT
        # --------------------------------------------------------

        with patch("__main__.render_home") as home:
            render_current_page(services)
            home.assert_called_once_with()
            assert session["_fable_last_rendered_page"] == "home"
            print("TEST 2 PASSED")

        # --------------------------------------------------------
        # TEST 3: RESET SCROLL ON ENTRY AND ON EXPLICIT REQUEST
        # --------------------------------------------------------

        session["current_page"] = "blueprint"
        with patch("__main__.render_blueprint"), patch.object(components, "html") as html:
            render_current_page(services)
            assert html.call_count == 1

            render_current_page(services)
            assert html.call_count == 1

            session["blueprint_scroll_reset_token"] = "reset"
            render_current_page(services)
            assert html.call_count == 2
            assert "blueprint_scroll_reset_token" not in session
            print("TEST 3 PASSED")

        # --------------------------------------------------------
        # TEST 4: PASS SERVICES AND USER ID TO STUDIO
        # --------------------------------------------------------

        session["current_page"] = "studio"
        with patch("__main__.render_studio") as studio:
            render_current_page(services)
            studio.assert_called_once_with(services=services, user_id=LOCAL_USER_ID)
            print("TEST 4 PASSED")

    print("\n--- ALL TESTS PASSED ---")
