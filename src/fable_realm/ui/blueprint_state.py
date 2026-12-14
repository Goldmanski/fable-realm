import streamlit as st
from ..domain.blueprint_section import BLUEPRINT_SECTIONS, LIST_SECTIONS, format_value
from ..application.coauthor_blueprint_service import DEFAULT_MODEL


# ============================================================
# PARSE VALUE
# ============================================================

def parse_value(section_name, value):

    if section_name in LIST_SECTIONS:
        # Read the for clause first. Keep non-blank lines and strip each before collecting it.
        return [
            line.strip()
            for line in value.splitlines()
            if line.strip()
        ]

    return value.strip()


def _select_blueprint_section(section_name):
    st.session_state["blueprint_active_section"] = section_name
    scroll_request = st.session_state.get("blueprint_editor_scroll_counter", 0) + 1
    st.session_state["blueprint_editor_scroll_counter"] = scroll_request
    st.session_state["blueprint_scroll_to_editor"] = scroll_request


def _request_blueprint_overview():
    scroll_request = st.session_state.get("blueprint_overview_scroll_counter", 0) + 1
    st.session_state["blueprint_overview_scroll_counter"] = scroll_request
    st.session_state["blueprint_scroll_to_overview"] = scroll_request


# ============================================================
# MANUAL TESTS
# ============================================================
# 1. Paste two names separated by a blank line. Verify only the two names remain after saving.
