"""Check developer authorization at every TARS entry point."""

import os
from time import monotonic

import streamlit as st

from ..application.developer_access_service import developer_access_allowed, is_local_installation
from ..application.developer_authorization_code import developer_grant_is_active, redeem_developer_code
from .account_session import is_current_account
from .coauthor_eidos_engine import render_eidos_engine
from .coauthor_eidos_analytics import render_eidos_analytics
from .coauthor_notifications import render_monitoring, show_new_notices


DEV_IDLE_SECONDS = 30 * 60
DEV_SESSION_MESSAGES = {
    "unlocked": "DEV unlocked. Developer tools are available.",
    "locked": "DEV locked. Developer monitoring stopped.",
    "idle": "DEV locked after 30 minutes of inactivity. Developer monitoring stopped.",
    "revoked": "DEV authorization was revoked. Developer monitoring stopped.",
}


def is_local_developer_login():
    return is_local_installation(os.getenv("FABLE_REALM_ENV"), st.get_option("server.address"))


def local_developer_account_id(user_id):
    """Identify the signed-in account for local setup, without granting access."""
    if is_local_developer_login() and is_current_account(user_id):
        return user_id
    return None


def local_developer_status(user_id):
    environment = os.getenv("FABLE_REALM_ENV")
    if environment != "local" or not is_current_account(user_id):
        return None
    address = st.get_option("server.address")
    if not is_local_installation(environment, address):
        return "DEV unavailable: start THE AION — Local DEV."
    allowed_account = os.getenv("FABLE_REALM_DEV_ACCOUNT_ID")
    if not allowed_account:
        return "DEV setup required: no developer account is configured."
    if user_id != allowed_account:
        return "DEV unavailable: a different account is configured."
    if can_access_developer_tools(user_id):
        return "DEV enabled for this account."
    return "DEV locked. Enter the launcher code to unlock."


def is_paired_developer(user_id):
    if not is_current_account(user_id):
        return False
    return developer_access_allowed(
        user_id,
        os.getenv("FABLE_REALM_DEV_ACCOUNT_ID"),
        os.getenv("FABLE_REALM_ENV"),
        st.get_option("server.address"),
    )


def has_live_developer_grant(user_id):
    if not is_paired_developer(user_id):
        return False
    identity = (user_id, st.session_state["account_subject"])
    grant = st.session_state.get("account_developer_grant")
    return (
        grant is not None and len(grant) == 3 and grant[:2] == identity
        and developer_grant_is_active(user_id, grant[2])
    )


def can_access_developer_tools(user_id):
    if not has_live_developer_grant(user_id):
        return False
    last_activity = st.session_state.get("account_developer_last_activity")
    return last_activity is not None and monotonic() - last_activity < DEV_IDLE_SECONDS


def lock_developer_session(*, reason="locked"):
    grant = st.session_state.pop("account_developer_grant", None)
    st.session_state.pop("account_developer_last_activity", None)
    if grant is not None:
        st.session_state["account_developer_notice"] = (grant[:2], reason)


def developer_session_message(user_id):
    notice = st.session_state.get("account_developer_notice")
    if notice is None or not is_paired_developer(user_id):
        return ""
    identity, transition = notice
    if identity != (user_id, st.session_state["account_subject"]):
        return ""
    if transition == "unlocked" and not can_access_developer_tools(user_id):
        return ""
    return DEV_SESSION_MESSAGES[transition]


def touch_developer_session(user_id):
    if can_access_developer_tools(user_id):
        st.session_state["account_developer_last_activity"] = monotonic()


def authorize_developer_session(user_id, candidate):
    if not is_paired_developer(user_id):
        return "denied"
    result, grant = redeem_developer_code(user_id, candidate)
    if result == "accepted":
        identity = (user_id, st.session_state["account_subject"])
        st.session_state["account_developer_grant"] = (*identity, grant)
        st.session_state["account_developer_last_activity"] = monotonic()
        st.session_state["account_developer_notice"] = (identity, "unlocked")
    return result


@st.fragment
def render_developer_launcher(user_id):
    if not can_access_developer_tools(user_id):
        return
    if st.button("Open developer tools", key="tars_developer_launcher"):
        show_developer_tools(user_id)


def mount_developer_monitoring(user_id):
    if can_access_developer_tools(user_id):
        poll_developer_monitoring(user_id)


@st.fragment(run_every=30)
def poll_developer_monitoring(user_id):
    if can_access_developer_tools(user_id):
        show_new_notices(user_id, is_authorized=lambda: can_access_developer_tools(user_id))


@st.dialog("Developer tools", width="large")
def show_developer_tools(user_id):
    if not can_access_developer_tools(user_id):
        st.info("Developer access is unavailable.")
        return
    with st.container(key="tars_developer_content"):
        panel = st.radio(
            "Developer panel", ("EIDOS ENGINE", "EIDOS ANALYTICS", "TARS MONITORING"), horizontal=True,
            label_visibility="collapsed", key="tars_developer_panel",
        )
        if panel == "TARS MONITORING":
            render_monitoring(user_id)
        elif panel == "EIDOS ANALYTICS":
            render_eidos_analytics()
        else:
            render_eidos_engine()
