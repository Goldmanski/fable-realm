"""Global account control shared by all Fable Realm screens."""

import streamlit as st

from .account_session import is_current_account, login, render_account_button
from .account_usage_view import show_account_usage
from ._assets import read_ui_asset
from .coauthor_developer_tools import (
    authorize_developer_session,
    can_access_developer_tools,
    has_live_developer_grant,
    is_local_developer_login,
    is_paired_developer,
    local_developer_account_id,
    local_developer_status,
    lock_developer_session,
    mount_developer_monitoring,
    render_developer_launcher,
    touch_developer_session,
)


# Only the requested view crosses Google's redirect. Authorization stays server-side.
_dev_sign_in_intent = st.components.v2.component(
    "dev_sign_in_intent",
    js=r'''
export default function ({data, parentElement, setTriggerValue}) {
    parentElement.host.hidden = true;
    const storageKey = "fableRealm.devSignInRequestedAt";
    if (data.signedIn) {
        try {
            const requestedAt = Number(sessionStorage.getItem(storageKey));
            sessionStorage.removeItem(storageKey);
            const age = Date.now() - requestedAt;
            if (requestedAt > 0 && age >= 0 && age < 10 * 60 * 1000) {
                setTriggerValue("resume", true);
            }
        } catch {
            // ACCOUNT still offers manual unlocking when browser storage is unavailable.
        }
        return;
    }

    function rememberLogin(event) {
        const button = event.target.closest("button");
        if (!button) return;
        try {
            if (button.closest(".st-key-login_developer_google")) {
                sessionStorage.setItem(storageKey, String(Date.now()));
            } else if (button.closest(".st-key-login_user_google")) {
                sessionStorage.removeItem(storageKey);
            }
        } catch {
            // Google sign-in can continue if browser storage is unavailable.
        }
    }

    // Capture the choice before Streamlit's button click initiates the redirect.
    document.addEventListener("click", rememberLogin, true);
    return () => document.removeEventListener("click", rememberLogin, true);
}
''',
)


_dev_interaction = st.components.v2.component(
    "dev_interaction",
    js=r'''
export default function ({parentElement, setTriggerValue}) {
    parentElement.host.hidden = true;
    const eventTypes = ["pointerdown", "keydown", "wheel"];
    const documents = new Set();
    let pending = null;

    function sendActivity() {
        pending = null;
        setTriggerValue("activity", true);
    }

    function onInteraction(event) {
        if (!event.isTrusted || pending !== null) return;
        // Let normal Streamlit clicks finish before reporting batched activity.
        pending = setTimeout(sendActivity, 3000);
    }

    function watchDocument(target) {
        if (!target || documents.has(target)) return;
        documents.add(target);
        for (const type of eventTypes) {
            target.addEventListener(type, onInteraction, {capture: true, passive: true});
        }
        target.addEventListener("load", onFrameLoad, true);
        for (const frame of target.querySelectorAll("iframe")) {
            watchDocument(frame.contentDocument);
        }
    }

    function onFrameLoad(event) {
        if (event.target.tagName === "IFRAME") {
            watchDocument(event.target.contentDocument);
        }
    }

    watchDocument(document);
    return () => {
        if (pending !== null) clearTimeout(pending);
        for (const target of documents) {
            for (const type of eventTypes) target.removeEventListener(type, onInteraction, true);
            target.removeEventListener("load", onFrameLoad, true);
        }
    };
}
''',
)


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

@st.fragment
def render_tars_usage_launcher(usage_service, user_id):
    # The visible TARS tab opens this dialog without resubmitting its workspace.
    if not is_current_account(user_id):
        return
    if st.button("Open AI usage", key="tars_ai_usage_launcher"):
        show_account_usage(usage_service, user_id)


DEV_CODE_MESSAGES = {
    "invalid": "Incorrect code. Check the launcher and try again.",
    "locked": "Too many attempts. Press N in the Local DEV terminal for a new code.",
    "expired": "Code expired. Press N in the Local DEV terminal for a new code.",
    "used": "This code has already been used. Press N in the Local DEV terminal for a new code.",
    "revoked": "This code was revoked at sign-out. Press N in the Local DEV terminal for a new code.",
    "denied": "Developer access is unavailable for this account.",
    "unavailable": "No code is available. Start the app using THE AION — Local DEV.",
}


def render_developer_sign_in(user_id, signed_in):
    if not signed_in:
        st.write("Start THE AION — Local DEV to get a code. Sign in with the paired Google account, "
                 "then enter the code when you return here.")
        st.button("Continue with Google", key="login_developer_google", on_click=login)
        return
    if not is_paired_developer(user_id):
        st.info(local_developer_status(user_id) or DEV_CODE_MESSAGES["denied"])
        return
    if can_access_developer_tools(user_id):
        st.success("DEV enabled for this account.")
        return

    st.write("Enter the six-digit code shown in the THE AION — Local DEV terminal.")
    st.caption("Need a new code? Press N in that terminal.")
    with st.form("developer_code_form", clear_on_submit=True):
        candidate = st.text_input("Authorization code", type="password", max_chars=6)
        submitted = st.form_submit_button("AUTHORIZE ACCESS")
    if submitted:
        result = authorize_developer_session(user_id, candidate)
        if result == "accepted":
            close_account_panel()
            st.rerun()
        else:
            st.error(DEV_CODE_MESSAGES[result])


@st.dialog("LOG IN")
def show_sign_in(user_id, *, open_dev=False):
    mode_names = ("USER", "DEV") if is_local_developer_login() else ("USER",)
    default = "DEV" if open_dev and "DEV" in mode_names else "USER"
    signed_in = is_current_account(user_id)
    tabs = st.tabs(mode_names, default=default)
    with tabs[0]:
        if signed_in:
            st.success("Signed in with Google.")
        else:
            st.button("Continue with Google", key="login_user_google", on_click=login)
    if "DEV" in mode_names:
        with tabs[1]:
            render_developer_sign_in(user_id, signed_in)


@st.fragment(run_every=15)
def watch_developer_session(user_id):
    if not can_access_developer_tools(user_id):
        reason = "idle" if has_live_developer_grant(user_id) else "revoked"
        lock_developer_session(reason=reason)
        st.rerun()
        return
    activity = _dev_interaction(key="app_dev_interaction", on_activity_change=lambda: None)
    if activity.activity is True:
        touch_developer_session(user_id)


def render_global_account(usage_service, user_id):
    st.html(read_ui_asset("app/account_navigation.html"))
    if is_local_developer_login():
        signed_in = is_current_account(user_id)
        intent = _dev_sign_in_intent(
            key="app_dev_sign_in_intent",
            data={"signedIn": signed_in},
            on_resume_change=lambda: None,
        )
        if signed_in and intent.resume is True and not can_access_developer_tools(user_id):
            close_account_panel()
            show_sign_in(user_id, open_dev=True)
    if usage_service is not None and user_id is not None:
        render_tars_usage_launcher(usage_service, user_id)
    if st.session_state.get("account_developer_grant") is not None:
        watch_developer_session(user_id)
    if user_id is not None:
        render_developer_launcher(user_id)
        mount_developer_monitoring(user_id)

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
                developer_status = local_developer_status(user_id)
                if developer_status:
                    st.caption(developer_status)
                local_account_id = local_developer_account_id(user_id)
                if local_account_id is not None:
                    st.caption("Internal account ID for local DEV setup")
                    st.text(local_account_id)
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

            if user_id is not None:
                if can_access_developer_tools(user_id):
                    st.button(
                        "LOCK DEV", key="app_account_lock_dev", use_container_width=True,
                        on_click=lock_developer_session,
                    )
                elif is_paired_developer(user_id):
                    if st.button("UNLOCK DEV", key="app_account_unlock_dev", use_container_width=True):
                        show_sign_in(user_id, open_dev=True)
                render_account_button("app_account_auth")
            elif st.button("LOG IN", key="app_account_auth", use_container_width=True):
                show_sign_in(user_id)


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
