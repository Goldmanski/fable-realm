"""An isolated Streamlit fragment commits BIOS preferences without submitting a story draft."""

from html import escape
import json

import streamlit as st

from ..ai.coauthor_calibration import setup_response
from ..ai.coauthor_personalities import TARS, activate_tars
from ..infrastructure.coauthor_preferences import preference_path, read_preferences, write_preferences


# ============================================================
# SESSION INITIALIZATION
# ============================================================

DEFAULTS = (TARS.humor, TARS.honesty)


def initialize_personality(user_id):
    path = preference_path(user_id, "tars")
    session = st.session_state
    if session.get("bios_owner") != user_id:
        session["bios_owner"] = user_id
        session["bios_values"] = DEFAULTS
        session["bios_reply"] = ""
        try:
            values = read_preferences(path, DEFAULTS)
            activate_tars(*values)
            session["bios_values"] = values
        except (ValueError, OSError):
            session["bios_reply"] = "Could not read settings. Using defaults."
    activate_tars(*session["bios_values"])


def commit_settings(payload):
    session = st.session_state
    previous = session["bios_values"]
    path = preference_path(session["bios_owner"], "tars")
    if len(payload) > 160:
        raise ValueError("Invalid settings")
    request = json.loads(payload)
    if not isinstance(request, dict):
        raise ValueError("Invalid request")
    humor = request.get("humor")
    honesty = request.get("honesty")
    activate_tars(humor, honesty)
    try:
        write_preferences(path, humor, honesty)
    except OSError:
        activate_tars(*previous)
        raise
    session["bios_values"] = (humor, honesty)
    bags = session.setdefault("coauthor_reaction_bags", {})
    return setup_response(previous, humor, honesty, request.get("reset") is True, bags)


# ============================================================
# BROWSER BRIDGE
# ============================================================

@st.fragment
def render_setup_bridge():
    session = st.session_state
    with st.container(key="coauthor_bios_bridge"):
        with st.form("bios_preferences", clear_on_submit=True):
            payload = st.text_input("BIOS configuration", max_chars=160)
            apply = st.form_submit_button("Apply BIOS settings")

        if apply:
            try:
                session["bios_reply"] = commit_settings(payload)
            except (OSError, ValueError):
                session["bios_reply"] = "Save failed. Previous settings retained."
            session["bios_sequence"] = session.get("bios_sequence", 0) + 1

        humor, honesty = session.get("bios_values", DEFAULTS)
        reply = escape(session.get("bios_reply", ""), quote=True)
        sequence = session.get("bios_sequence", 0)
        st.html(
            f'<span data-bios-sequence="{sequence}" data-humor="{humor}" data-honesty="{honesty}" '
            f'data-default-humor="{TARS.humor}" data-default-honesty="{TARS.honesty}" '
            f'data-reply="{reply}"></span>'
        )


# ============================================================
# MANUAL TESTS
# ============================================================
# Open BIOS while editing a draft. Apply settings and verify the draft and scroll survive.
# Reopen the project and verify both stored values. Discard must not change either value.
