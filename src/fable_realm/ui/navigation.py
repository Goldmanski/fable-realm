# ============================================================
# IMPORTS
# ============================================================

import streamlit as st

from src.fable_realm.ui.buttons import BUTTON_GOLD, BUTTON_INACTIVE, render_button_system


# ============================================================
# NAVIGATE TO
# ============================================================

def navigate_to(page):
    st.session_state.pop("app_account_panel_open", None)
    if page == "creative_studio" and st.session_state.get("current_page") != page:
        st.session_state["creative_return_page"] = st.session_state.get("current_page", "home")

    if page == "aion" and st.session_state.get("current_page") in ("journey", "creative_studio"):
        st.session_state["aion_return_page"] = st.session_state["current_page"]
        st.session_state["current_page"] = "aion"
        return

    if page == "intro":
        st.session_state["concept_workspace_active"] = False
        st.session_state["current_page"] = "concept"
        return

    st.session_state.pop("saved_project_entry", None)

    if page == "home":
        st.session_state["concept_workspace_active"] = False

    if page == "blueprint":
        st.session_state["blueprint_scroll_reset_token"] = (
            st.session_state.get("blueprint_scroll_reset_token", 0) + 1
        )

    st.session_state["current_page"] = page


def start_new_story():
    for key in list(st.session_state.keys()):
        if not key.startswith("account_"):
            del st.session_state[key]
    navigate_to("journey")


def _button(label, key, page=None):
    if page is not None:
        st.button(
            label,
            key=key,
            use_container_width=True,
            on_click=navigate_to,
            args=(page,),
        )
    elif st.button(label, key=key, use_container_width=True):
        st.toast(f"{label.strip()} is coming soon.")


# ============================================================
# RENDER NAVIGATION
# ============================================================

def render_navigation(
    active_page,
    hero=False,
    home_only=False,
    back_page=None,
    studio=False,
    map_project=None,
):
    st.html("""
    <style>
    .st-key-app_navigation {
        position: fixed !important;
        top: 30px !important;
        left: var(--fable-navigation-left-edge) !important;
        right: calc(var(--fable-navigation-right-edge) + 220px) !important;
        width: auto !important;
        max-width: none !important;
        box-sizing: border-box !important;
        overflow: visible !important;
        z-index: 1000000 !important;
    }

    .st-key-app_navigation > [data-testid="stVerticalBlock"] {
        overflow: visible !important;
    }

    .st-key-app_navigation [data-testid="stHorizontalBlock"] {
        align-items: center;
        gap: 10px;
    }

    .st-key-app_navigation [data-testid="stHorizontalBlock"] > [data-testid="column"]:not(:has(.st-key-app_nav_aion)):not(:has(.st-key-app_nav_home)):not(:has(.st-key-app_nav_world_map)):not(:has(.st-key-app_nav_back)):not(:has(.st-key-app_nav_my_stories)):not(:has(.st-key-app_nav_get_tokens)):not(:has(.st-key-app_nav_subscribe)) {
        flex: 1 1 auto !important;
        width: auto !important;
    }

    .app-navigation-brand {
        color: #D6B77E;
        font-family: Georgia, serif;
        font-size: 17px;
        letter-spacing: 4px;
        white-space: nowrap;
        padding-top: 10px;
    }

    /* Geometry only. All button appearance and interaction states come from
       src.fable_realm.ui.buttons via render_button_system(). */
    .st-key-app_navigation .st-key-app_nav_home button,
    .st-key-app_navigation .st-key-app_nav_world_map button,
    .st-key-app_navigation .st-key-app_nav_my_stories button,
    .st-key-app_navigation .st-key-app_nav_back button,
    .st-key-app_navigation .st-key-app_nav_get_tokens button,
    .st-key-app_navigation .st-key-app_nav_subscribe button {
        width: 100% !important;
        height: 42px !important;
        min-height: 42px !important;
        padding: 0 8px !important;
        box-sizing: border-box !important;
        white-space: nowrap;
    }

    .app-navigation-spacer {
        height: 68px;
    }

    @media (max-width: 850px) {
        .st-key-app_navigation {
            top: 30px !important;
            left: var(--fable-navigation-left-edge) !important;
            right: calc(var(--fable-navigation-right-edge) + 204px) !important;
        }

        .st-key-app_navigation [data-testid="stHorizontalBlock"] {
            gap: 7px;
        }

        .st-key-app_navigation .st-key-app_nav_home button,
        .st-key-app_navigation .st-key-app_nav_world_map button,
        .st-key-app_navigation .st-key-app_nav_my_stories button,
        .st-key-app_navigation .st-key-app_nav_back button,
        .st-key-app_navigation .st-key-app_nav_get_tokens button,
        .st-key-app_navigation .st-key-app_nav_subscribe button {
            min-height: 38px !important;
            padding: 6px 8px !important;
        }
    }

    @media (max-width: 520px) {
        .st-key-app_navigation {
            left: var(--fable-navigation-left-edge) !important;
            right: calc(var(--fable-navigation-right-edge) + 204px) !important;
        }

        .st-key-app_navigation [data-testid="stHorizontalBlock"] {
            gap: 5px;
        }

        .st-key-app_navigation .st-key-app_nav_home button,
        .st-key-app_navigation .st-key-app_nav_world_map button,
        .st-key-app_navigation .st-key-app_nav_my_stories button,
        .st-key-app_navigation .st-key-app_nav_back button,
        .st-key-app_navigation .st-key-app_nav_get_tokens button,
        .st-key-app_navigation .st-key-app_nav_subscribe button {
            padding: 5px 4px !important;
        }
    }
    </style>
    """)

    # Long summaries scroll with their controls so the buttons never cover text.
    if active_page == "summary":
        st.html("""
        <style>
        body .st-key-app_navigation {
            position: static !important;
            padding-right: 220px;
        }
        </style>
        """)

    with st.container(key="app_navigation"):
        if hero:
            # Language and Account are now global utility controls.
            pass

        elif home_only:
            if active_page == "journey":
                aion, home, _ = st.columns([1.4, 1.2, 9.8])
                with aion:
                    _button("THE AION", "app_nav_aion", "aion")
            else:
                home, _ = st.columns([1.2, 11.2])
            with home:
                _button("⌂ HOME", "app_nav_home", "home")

        elif active_page == "creative_studio":
            aion, home, world_map, back, _ = st.columns([1.4, 1.2, 1.2, 1.2, 7.4])
            with aion:
                _button("THE AION", "app_nav_aion", "aion")
            with home:
                _button("⌂ HOME", "app_nav_home", "home")
            with world_map:
                if map_project is None:
                    st.button("🗺 MAP", key="app_nav_world_map", disabled=True,
                              use_container_width=True, help="Select a saved project first.")
                else:
                    service, user_id, project_id = map_project
                    if st.button("🗺 MAP", key="app_nav_world_map", use_container_width=True):
                        current_project = st.session_state.get("concept_project_id")
                        if str(current_project) == str(project_id):
                            navigate_to("intro")
                            st.rerun()
                        else:
                            from .my_stories_navigation import open_saved_project
                            open_saved_project(service, user_id, project_id, "map")
            with back:
                _button("← BACK", "app_nav_back",
                        st.session_state.get("creative_return_page", "home"))

        elif active_page == "studio" and not studio:
            home, world_map, library, _ = st.columns([1.2, 1.2, 1.2, 8.8])
            with home:
                _button("⌂ HOME", "app_nav_home", "home")
            with world_map:
                _button("🗺 MAP", "app_nav_world_map", "intro")
            with library:
                _button("📖︎ STORIES", "app_nav_my_stories", "creative_studio")

        elif back_page is not None:
            show_world_map = (
                active_page in ("concept", "blueprint")
                and back_page in ("intro", "concept")
            ) or active_page in ("studio_initialization", "final_story")
            if show_world_map:
                home, world_map, back, _ = st.columns([1.2, 1.2, 1.2, 8.8])
                with home:
                    _button("⌂ HOME", "app_nav_home", "home")
                with world_map:
                    _button("🗺 MAP", "app_nav_world_map", "intro")
                with back:
                    _button("← BACK", "app_nav_back", back_page)
            else:
                home, back, _ = st.columns([1.2, 1.2, 10.0])
                with home:
                    _button("⌂ HOME", "app_nav_home", "home")
                with back:
                    _button("← BACK", "app_nav_back", back_page)

        elif studio:
            spacer, get_tokens, subscribe = st.columns([9.6, 1.5, 1.3])
            with get_tokens:
                _button("GET TOKENS", "app_nav_get_tokens")
            with subscribe:
                _button("SUBSCRIBE", "app_nav_subscribe")

    if active_page != "summary":
        st.html('<div class="app-navigation-spacer"></div>')

    # Navigation buttons use the same explicit global design tokens as every
    # other Fable Realm action; compact changes geometry only.
    render_button_system(
        [
            {"selector": ".st-key-app_nav_aion button", "variant": BUTTON_GOLD, "compact": True},
            {"selector": ".st-key-app_nav_home button", "variant": BUTTON_GOLD, "compact": True},
            {"selector": ".st-key-app_nav_world_map button",
             "variant": BUTTON_INACTIVE if active_page == "creative_studio" and map_project is None else BUTTON_GOLD,
             "compact": True},
            {"selector": ".st-key-app_nav_back button", "variant": BUTTON_GOLD, "compact": True},
            {"selector": ".st-key-app_nav_my_stories button", "variant": BUTTON_GOLD, "compact": True},
            {"selector": ".st-key-app_nav_get_tokens button", "variant": BUTTON_GOLD, "compact": True},
            {"selector": ".st-key-app_nav_subscribe button", "variant": BUTTON_GOLD, "compact": True},

        ],
        helper_key="app_navigation_button_system",
    )


# ============================================================
# MANUAL TESTS
# ============================================================

if __name__ == "__main__":

    from unittest.mock import patch

    # --------------------------------------------------------
    # TEST INTRO AND BLUEPRINT NAVIGATION
    # --------------------------------------------------------

    session = {"concept_workspace_active": True}
    with patch.object(st, "session_state", session):
        navigate_to("intro")
        assert session["current_page"] == "concept"
        assert session["concept_workspace_active"] is False
        navigate_to("blueprint")
        navigate_to("blueprint")
        assert session["blueprint_scroll_reset_token"] == 2

    print("INTRO AND BLUEPRINT NAVIGATION PASSED")

    session = {
        "current_page": "creative_studio",
        "creative_selection": (1, 2),
        "creative_active_workspace": "codex",
        "creative_sidebar_drawer_closed": False,
        "creative_return_page": "studio",
        "concept_project_id": 2,
        "saved_project_entry": "entry",
    }
    original = session.copy()
    with patch.object(st, "session_state", session):
        navigate_to("aion")
        assert session == dict(original, current_page="aion", aion_return_page="creative_studio")
    print("CREATIVE STUDIO AION NAVIGATION PASSED")

    # Studio offers the map. Only summaries offer Back to the map.
    with patch.object(st, "button") as button, patch("__main__.render_button_system"):
        render_navigation("studio")
        keys = []
        for call in button.call_args_list:
            keys.append(call.kwargs["key"])
        print("Studio controls:", keys)
        assert keys == ["app_nav_home", "app_nav_world_map", "app_nav_my_stories"]

        button.reset_mock()
        render_navigation("summary", back_page="intro")
        back = button.call_args.kwargs
        print("Summary return destination:", back["args"])
        assert back["key"] == "app_nav_back"
        assert back["args"] == ("intro",)

    print("\n--- ALL TESTS PASSED ---")
