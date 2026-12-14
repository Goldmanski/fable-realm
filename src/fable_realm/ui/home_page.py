# ============================================================
# IMPORTS
# ============================================================

from ._assets import read_ui_asset
import base64
from pathlib import Path

import streamlit as st

from src.fable_realm.ui.navigation import navigate_to, render_navigation
from src.fable_realm.ui.buttons import (
    BUTTON_GOLD,
    BUTTON_GOLD_MOVING,
    render_button_system,
)
from src.fable_realm.ui.settings_page import render_settings
from src.fable_realm.ui.about_page import render_about


ASSETS_DIR = Path(__file__).parent / "assets"


# ============================================================
# LOAD BACKGROUND
# ============================================================

def load_background(filename):
    image_path = ASSETS_DIR / filename

    if not image_path.exists():
        return None

    image_data = base64.b64encode(image_path.read_bytes()).decode("utf-8")
    return f"data:image/png;base64,{image_data}"


# ============================================================
# LOAD VIDEO
# ============================================================

def load_video(filename):
    # Check the UI assets folder first, then project-level assets folders.
    # This keeps the video working if home.py is run from its package location.
    module_dir = Path(__file__).resolve().parent
    asset_dirs = []
    for parent in (module_dir, *module_dir.parents):
        asset_dirs.append(parent / 'assets')

    candidates = []
    for asset_dir in asset_dirs:
        candidates.extend([
            asset_dir / filename,
            asset_dir / "hero(1).mp4",
            asset_dir / "hero_video.mp4",
        ])

    for video_path in candidates:
        if video_path.is_file():
            return video_path.read_bytes()

    # Also accept a differently suffixed hero MP4 without requiring a rename.
    for asset_dir in asset_dirs:
        if asset_dir.is_dir():
            matches = sorted(asset_dir.glob("hero*.mp4"))
            if matches:
                return matches[0].read_bytes()

    return None


# ============================================================
# OPEN SETTINGS
# ============================================================

def open_settings():
    st.session_state["home_subpage"] = "settings"


# ============================================================
# OPEN ABOUT
# ============================================================

def open_about():
    st.session_state["home_subpage"] = "about"


# ============================================================
# SHOW CONTINUE PLACEHOLDER
# ============================================================

def show_continue_placeholder():
    st.toast("Continue will be available when project saving is implemented.")


# ============================================================
# SHOW LIBRARY PLACEHOLDER
# ============================================================

def show_library_placeholder():
    st.toast("Your project library will be available when project saving is implemented.")


# ============================================================
# RENDER HOME
# ============================================================

def render_home():
    subpage = st.session_state.get("home_subpage")

    if subpage == "settings":
        render_settings()
        return

    if subpage == "about":
        render_about()
        return

    hero_video = load_video("hero.mp4")

    background = "linear-gradient(135deg, #10141d, #27231d, #0b0e14)"

    styles = read_ui_asset("home_page.html")
    styles = styles.replace("__BACKGROUND__", background)
    st.html(styles)

    with st.container(key="landing_screen"):
        if hero_video:
            with st.container(key="landing_hero_video"):
                st.video(
                    hero_video,
                    format="video/mp4",
                    autoplay=True,
                    loop=True,
                    muted=True,
                )

        # Do not alter the established top-right language and sign-in controls.
        render_navigation("home", hero=True)

        with st.container(key="landing_content"):
            st.html(
                """
                <div class="landing-content">
                    <h1 class="landing-title">
                        <span>FABLE</span><span class="landing-title-star">✦</span><span>REALM</span>
                    </h1>
                </div>
                """
            )

        with st.container(key="landing_menu"):
            st.html(
                """
                <div class="landing-welcome">
                    <h2 class="landing-welcome-title">
                        <span>Welcome back,</span>
                        <span class="landing-welcome-highlight">Storyteller.</span>
                    </h2>
                    <p class="landing-welcome-description">
                        Every great story deserves another chapter.
                    </p>
                </div>
                """
            )

            st.button(
                "CONTINUE",
                key="landing_continue",
                icon=":material/play_arrow:",
                use_container_width=True,
                on_click=show_continue_placeholder,
            )
            st.button(
                "NEW STORY",
                key="landing_new_story",
                icon=":material/auto_awesome:",
                use_container_width=True,
                on_click=navigate_to,
                args=("journey",),
            )
            st.button(
                "LOAD PROJECT",
                key="landing_load_project",
                icon=":material/folder_open:",
                use_container_width=True,
                on_click=show_library_placeholder,
            )
            st.button(
                "OPTIONS",
                key="landing_options",
                icon=":material/settings:",
                use_container_width=True,
                on_click=open_settings,
            )
            st.button(
                "ABOUT",
                key="landing_about",
                icon=":material/info:",
                use_container_width=True,
                on_click=open_about,
            )

    # All homepage actions use the shared button design system.
    render_button_system(
        [
            {
                "selector": ".st-key-landing_continue button",
                "variant": BUTTON_GOLD_MOVING,
            },
            {
                "selector": ".st-key-landing_new_story button",
                "variant": BUTTON_GOLD,
            },
            {
                "selector": ".st-key-landing_load_project button",
                "variant": BUTTON_GOLD,
            },
            {
                "selector": ".st-key-landing_options button",
                "variant": BUTTON_GOLD,
            },
            {
                "selector": ".st-key-landing_about button",
                "variant": BUTTON_GOLD,
            },
        ],
        helper_key="landing_button_system",
    )


# ============================================================
# MANUAL TESTS
# ============================================================

if __name__ == "__main__":

    from unittest.mock import patch

    # --------------------------------------------------------
    # TEST HOME SUBPAGES
    # --------------------------------------------------------

    session = {}
    with patch.object(st, "session_state", session):
        open_settings()
        assert session["home_subpage"] == "settings"
        open_about()
        assert session["home_subpage"] == "about"

    print("HOME SUBPAGES PASSED")

    print("\n--- ALL TESTS PASSED ---")
