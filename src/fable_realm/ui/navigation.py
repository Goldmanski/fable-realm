import streamlit as st


def navigate_to(page):
    if page == "intro":
        st.session_state["concept_workspace_active"] = False
        st.session_state["current_page"] = "concept"
        return

    if page == "home":
        st.session_state["concept_workspace_active"] = False

    if page == "blueprint":
        st.session_state["blueprint_scroll_reset_token"] = (
            st.session_state.get("blueprint_scroll_reset_token", 0) + 1
        )

    st.session_state["current_page"] = page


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


def render_navigation(
    active_page,
    hero=False,
    home_only=False,
    back_page=None,
    studio=False,
):
    st.html("""
    <style>
    .st-key-app_navigation {
        position: fixed !important;
        top: 30px !important;
        left: clamp(16px, 4vw, 64px) !important;
        right: 140px !important;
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

    .st-key-app_navigation [data-testid="stHorizontalBlock"] > [data-testid="column"]:not(:has(.st-key-app_nav_home)):not(:has(.st-key-app_nav_world_map)):not(:has(.st-key-app_nav_back)):not(:has(.st-key-app_nav_language)):not(:has(.st-key-app_nav_sign_in)):not(:has(.st-key-app_nav_tokens)):not(:has(.st-key-app_nav_get_tokens)):not(:has(.st-key-app_nav_subscribe)) {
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

    .st-key-app_navigation .st-key-app_nav_home button,
    .st-key-app_navigation .st-key-app_nav_world_map button,
    .st-key-app_navigation .st-key-app_nav_back button,
    .st-key-app_navigation .st-key-app_nav_language button,
    .st-key-app_navigation .st-key-app_nav_sign_in button,
    .st-key-app_navigation .st-key-app_nav_tokens button,
    .st-key-app_navigation .st-key-app_nav_get_tokens button,
    .st-key-app_navigation .st-key-app_nav_subscribe button {
        width: 100%;
        width: 100% !important;
        height: 42px !important;
        min-height: 42px !important;
        padding: 0 8px !important;
        box-sizing: border-box !important;
        background: rgba(8, 10, 15, 0.42);
        color: #D6B77E;
        border: 1px solid rgba(184, 154, 98, 0.42);
        border-radius: 6px;
        font-size: 11px;
        font-weight: 600;
        letter-spacing: 1px;
        white-space: nowrap;
        transition: color 0.2s ease, border-color 0.2s ease, background 0.2s ease, transform 0.2s ease;
    }

    .st-key-app_navigation .st-key-app_nav_home button:hover,
    .st-key-app_navigation .st-key-app_nav_world_map button:hover,
    .st-key-app_navigation .st-key-app_nav_back button:hover,
    .st-key-app_navigation .st-key-app_nav_language button:hover,
    .st-key-app_navigation .st-key-app_nav_sign_in button:hover,
    .st-key-app_navigation .st-key-app_nav_tokens button:hover,
    .st-key-app_navigation .st-key-app_nav_get_tokens button:hover,
    .st-key-app_navigation .st-key-app_nav_subscribe button:hover {
        color: #E3C995;
        border-color: #D6B77E;
        background: rgba(184, 154, 98, 0.16);
        transform: translateY(-2px);
    }

    /* Match the shared Get Started press animation across navigation controls. */
    .st-key-app_navigation [data-testid="stButton"] button:active:not(:disabled) {
        transform: translateY(0) scale(0.98) !important;
        filter: none !important;
        box-shadow: none !important;
    }

    .st-key-app_navigation [data-testid="stButton"] button:focus,
    .st-key-app_navigation [data-testid="stButton"] button:focus-visible {
        outline: none !important;
        box-shadow: none !important;
        border-color: rgba(214, 183, 126, 0.72) !important;
        color: #D6B77E !important;
        background: rgba(8, 10, 15, 0.42) !important;
    }

    .st-key-app_navigation .st-key-app_nav_home button:focus,
    .st-key-app_navigation .st-key-app_nav_world_map button:focus,
    .st-key-app_navigation .st-key-app_nav_back button:focus {
        border-color: rgba(214, 183, 126, 0.72);
    }

    .app-navigation-spacer {
        height: 68px;
    }

    @media (max-width: 850px) {
        .st-key-app_navigation {
            top: 30px !important;
            left: 16px !important;
            right: 124px !important;
        }

        .st-key-app_navigation [data-testid="stHorizontalBlock"] {
            gap: 7px;
        }

        .st-key-app_navigation .st-key-app_nav_home button,
        .st-key-app_navigation .st-key-app_nav_world_map button,
        .st-key-app_navigation .st-key-app_nav_back button,
        .st-key-app_navigation .st-key-app_nav_language button,
        .st-key-app_navigation .st-key-app_nav_sign_in button,
        .st-key-app_navigation .st-key-app_nav_tokens button,
        .st-key-app_navigation .st-key-app_nav_get_tokens button,
        .st-key-app_navigation .st-key-app_nav_subscribe button {
            min-height: 38px;
            padding: 6px 8px;
            font-size: 9px;
            letter-spacing: 0.4px;
        }
    }

    @media (max-width: 520px) {
        .st-key-app_navigation {
            left: 16px !important;
            right: 124px !important;
        }

        .st-key-app_navigation [data-testid="stHorizontalBlock"] {
            gap: 5px;
        }

        .st-key-app_navigation .st-key-app_nav_home button,
        .st-key-app_navigation .st-key-app_nav_world_map button,
        .st-key-app_navigation .st-key-app_nav_back button,
        .st-key-app_navigation .st-key-app_nav_language button,
        .st-key-app_navigation .st-key-app_nav_sign_in button,
        .st-key-app_navigation .st-key-app_nav_tokens button,
        .st-key-app_navigation .st-key-app_nav_get_tokens button,
        .st-key-app_navigation .st-key-app_nav_subscribe button {
            padding: 5px 4px;
            font-size: 8px;
            letter-spacing: 0;
        }
    }
    </style>
    """)

    with st.container(key="app_navigation"):
        if hero:
            spacer, language, sign_in = st.columns([10, 1.2, 1.2])
            with language:
                _button("ENGLISH ⌄", "app_nav_language")
            with sign_in:
                _button("SIGN IN", "app_nav_sign_in")

        elif home_only:
            home, _ = st.columns([1.2, 11.2])
            with home:
                _button("⌂ HOME", "app_nav_home", "home")

        elif back_page is not None:
            show_world_map = (
                active_page in ("concept", "blueprint")
                and back_page in ("intro", "concept")
            )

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
            spacer, tokens, get_tokens, subscribe, language, sign_in = st.columns(
                [6, 1.2, 1.5, 1.3, 1.2, 1.2]
            )
            with language:
                _button("ENGLISH ⌄", "app_nav_language")
            with sign_in:
                account_label = "SIGN OUT" if st.session_state.get("authenticated") else "SIGN IN"
                _button(account_label, "app_nav_sign_in")
            with tokens:
                _button("TOKEN USAGE", "app_nav_tokens")
            with get_tokens:
                _button("GET TOKENS", "app_nav_get_tokens")
            with subscribe:
                _button("SUBSCRIBE", "app_nav_subscribe")

    st.html('<div class="app-navigation-spacer"></div>')
