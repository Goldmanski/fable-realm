import streamlit as st


def render_navigation(active_page, context_action=None):

    st.html("""
    <style>
    .app-navigation-brand {
        color: #D6B77E;
        font-family: Georgia, serif;
        font-size: 17px;
        letter-spacing: 4px;
        white-space: nowrap;
        padding-top: 10px;
    }

    .st-key-app_nav_home button,
    .st-key-app_nav_journey button,
    .st-key-app_nav_language button,
    .st-key-app_nav_sign_in button,
    .st-key-app_nav_context button {
        width: 100%;
        min-height: 42px;
        padding: 8px 12px;
        background: rgba(8, 10, 15, 0.35);
        color: #D6B77E;
        border: 1px solid rgba(184, 154, 98, 0.35);
        border-radius: 6px;
        font-size: 11px;
        font-weight: 600;
        letter-spacing: 1px;
        white-space: nowrap;
        transition:
            color 0.2s ease,
            border-color 0.2s ease,
            background 0.2s ease,
            transform 0.2s ease;
    }

    .st-key-app_nav_home button:hover,
    .st-key-app_nav_journey button:hover,
    .st-key-app_nav_language button:hover,
    .st-key-app_nav_sign_in button:hover,
    .st-key-app_nav_context button:hover {
        color: #E3C995;
        border-color: #D6B77E;
        background: rgba(184, 154, 98, 0.12);
        transform: translateY(-2px);
    }

    .st-key-app_nav_home button[data-testid="stBaseButton-primary"],
    .st-key-app_nav_journey button[data-testid="stBaseButton-primary"] {
        color: #F1E6D2;
        border-color: rgba(214, 183, 126, 0.72);
        background: rgba(184, 154, 98, 0.14);
    }

    @media (max-width: 850px) {
        .app-navigation-brand {
            font-size: 12px;
            letter-spacing: 2px;
        }

        .st-key-app_nav_home button,
        .st-key-app_nav_journey button,
        .st-key-app_nav_language button,
        .st-key-app_nav_sign_in button,
        .st-key-app_nav_context button {
            min-height: 38px;
            padding: 6px;
            font-size: 9px;
            letter-spacing: 0.3px;
        }
    }
    </style>
    """)

    brand, home, journey, language, sign_in, context = st.columns(
        [4.2, 0.9, 1.15, 1.2, 1.0, 1.3]
    )

    with brand:
        st.html("""
        <div class="app-navigation-brand">
            ✦ FABLE REALM
        </div>
        """)

    with home:
        if st.button(
            "⌂ HOME",
            key="app_nav_home",
            type="primary" if active_page == "home" else "secondary",
            use_container_width=True,
        ):
            st.session_state["current_page"] = "home"
            st.rerun()

    with journey:
        if st.button(
            "JOURNEY",
            key="app_nav_journey",
            type="primary" if active_page == "journey" else "secondary",
            use_container_width=True,
        ):
            st.session_state["current_page"] = "journey"
            st.rerun()

    with language:
        if st.button(
            "◎ ENGLISH ⌄",
            key="app_nav_language",
            use_container_width=True,
        ):
            st.toast("Language selection is coming soon.")

    with sign_in:
        if st.button(
            "SIGN IN",
            key="app_nav_sign_in",
            use_container_width=True,
        ):
            st.toast("Sign in is coming soon.")

    with context:
        if context_action == "introduction":
            if st.button(
                "← INTRO",
                key="app_nav_context",
                use_container_width=True,
            ):
                st.session_state["concept_workspace_active"] = False
                st.rerun()

        elif context_action == "concept":
            if st.button(
                "← CONCEPT",
                key="app_nav_context",
                use_container_width=True,
            ):
                st.session_state["current_page"] = "concept"
                st.rerun()