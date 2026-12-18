"""Global account control shared by all Fable Realm screens."""

import streamlit as st

from .account_session import render_account_button
from .account_usage_view import show_account_usage
from ._assets import read_ui_asset


# ============================================================
# ACCOUNT PANEL STATE
# ============================================================

def toggle_account_panel():
    st.session_state["app_account_panel_open"] = not st.session_state.get(
        "app_account_panel_open", False
    )


def close_account_panel():
    st.session_state["app_account_panel_open"] = False


# ============================================================
# GLOBAL ACCOUNT CONTROL
# ============================================================

def render_global_account(usage_service, user_id):
    st.html(read_ui_asset("app/account_navigation.html"))

    with st.container(key="app_account_navigation"):
        with st.container(key="app_language_navigation"):
            if st.button("", icon=":material/translate:",
                         key="app_language_button", help="Language"):
                st.toast("Language selection is coming soon.")

        st.button(
            "",
            icon=":material/person:",
            key="app_account_button",
            on_click=toggle_account_panel,
            help="Account",
        )

        if not st.session_state.get("app_account_panel_open", False):
            return

        with st.container(key="app_account_panel"):
            st.html('<div class="global-account-heading">ACCOUNT</div>')
            if user_id is not None:
                st.text(st.session_state.get("account_display_name") or "Storyteller")
                email = st.session_state.get("account_email")
                if email:
                    st.text(email)
                st.divider()
                if usage_service is not None:
                    if st.button("AI USAGE", key="app_account_usage", use_container_width=True):
                        show_account_usage(usage_service, user_id)
                else:
                    st.caption("Usage is temporarily unavailable.")
            else:
                st.text("Guest")
                st.caption("Sign in to create, save and manage your stories.")
                st.divider()

            render_account_button("app_account_auth")


# ============================================================
# MANUAL TESTS
# ============================================================
# 1. Open and close ACCOUNT on Home, Concept, Blueprint, Studio, Creative
#    Studio and Read Story. Verify the panel overlays the page without resizing it.
# 2. Verify hover and press feedback matches the global Refresh control.
# 3. As a guest, verify LOG IN works and no private account data is displayed.
# 4. As a signed-in user, verify name and verified email; no usage query until AI USAGE is opened.
# 5. Open AI USAGE and verify the existing detailed usage dialog.
# 6. LOG OUT must clear project, account and panel state before another login.
# 7. Check fullscreen, window mode and long account names/emails.

# 8. Verify Language / Account / Fullscreen / Refresh on every screen.
