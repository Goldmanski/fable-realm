"""Use Streamlit's verified OIDC identity and isolate account state per session."""

import logging

import streamlit as st
from streamlit.errors import StreamlitAPIException

from ..application.developer_authorization_code import revoke_developer_access


def clear_account_session():
    for key in list(st.session_state.keys()):
        del st.session_state[key]
    st.query_params.clear()


def verified_google_subject():
    identity = getattr(st, "user", None)
    if identity is None:
        identity = st.experimental_user

    subject = None
    # Streamlit 1.43 omits this claim when OIDC is not configured.
    if identity.get("is_logged_in") is True and identity.get("iss") in (
        "https://accounts.google.com", "accounts.google.com",
    ):
        subject = identity.get("sub")

    return subject if isinstance(subject, str) and subject else None


def is_current_account(user_id):
    """Match the server-resolved account to the verified subject for this request."""
    session = st.session_state
    if user_id is None or session.get("account_id") != user_id:
        return False
    subject = verified_google_subject()
    return subject is not None and subject == session.get("account_subject")


def resolve_account(repository):
    subject = verified_google_subject()
    session = st.session_state
    previous_subject = session.get("account_subject")
    if previous_subject is not None and previous_subject != subject:
        clear_account_session()

    if not isinstance(subject, str) or not subject:
        return None
    if subject == session.get("account_subject"):
        return session.get("account_id")

    identity = getattr(st, "user", None)
    if identity is None:
        identity = st.experimental_user
    email = identity.get("email") if identity.get("email_verified") is True else None
    name = identity.get("name")
    try:
        account_id = repository.sign_in(subject, email, name)
    except Exception:
        logging.getLogger(__name__).exception("Account could not be opened.")
        st.error("Could not open your account. Please try again.")
        st.button("TRY AGAIN", key="account_retry")
        return None

    session["account_subject"] = subject
    session["account_id"] = account_id
    session["account_display_name"] = name or email or "Storyteller"
    session["account_email"] = email
    return account_id


def login():
    try:
        st.login("google")
    except (StreamlitAPIException, FileNotFoundError):
        st.error("Google sign-in is unavailable. Check the application configuration.")


def render_account_button(key):
    if st.session_state.get("account_subject"):
        if st.button("LOG OUT", key=key, use_container_width=True):
            user_id = st.session_state.get("account_id")
            if is_current_account(user_id):
                revoke_developer_access(user_id)
            clear_account_session()
            st.logout()
    else:
        # Queue the OAuth redirect before rebuilding the current screen.
        st.button("LOG IN", key=key, use_container_width=True, on_click=login)


# ============================================================
# MANUAL TESTS
# ============================================================
# In the browser test fixture, swap the verified subject after opening a story.
# The project and all its widget state are gone before the new account opens.


if __name__ == "__main__":
    from unittest.mock import Mock, patch

    repository = Mock()
    session = {}
    with patch.object(st, "session_state", session), patch.object(st, "user", None, create=True):
        with patch.object(st, "experimental_user", {}, create=True):
            guest = resolve_account(repository)
            print("Guest without OIDC configuration:", guest)
            assert guest is None
            repository.sign_in.assert_not_called()

        identity = {"is_logged_in": True, "iss": "https://accounts.google.com", "sub": "test-subject"}
        repository.sign_in.return_value = "test-account"
        with patch.object(st, "user", identity, create=True):
            account = resolve_account(repository)
            print("Verified Google account:", account)
            assert account == "test-account"
            repository.sign_in.assert_called_once_with("test-subject", None, None)


    with patch.object(st, "session_state", {}), patch.object(st, "button") as button:
        with patch.object(st, "login") as google:
            render_account_button("home_login")
            google.assert_not_called()
            callback = button.call_args.kwargs["on_click"]
            assert callback is login
            callback()
            google.assert_called_once_with("google")
            print("Google redirect is registered as a button callback.")
