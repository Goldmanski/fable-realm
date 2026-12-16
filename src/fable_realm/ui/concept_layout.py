"""Concept workspace styling."""

from ._assets import read_ui_asset

import streamlit as st
from src.fable_realm.ui.coauthor_panel import gold_frame_corner_css





# ============================================================
# RENDER WORKSPACE STYLES
# ============================================================

def render_workspace_styles():
    st.html(read_ui_asset("concept_layout/workspace_layout.html"))

    concept_layout_styles = read_ui_asset("concept_layout/workspace_sidebar.html")
    concept_layout_styles = concept_layout_styles.replace(
        "</style>",
        gold_frame_corner_css(
            (".st-key-concept_sidebar", ".st-key-concept_conversation"), inner_radius=12,
        )
        + read_ui_asset("concept_layout/editor_styles.css")
        + "\n</style>",
        1,
    )
    st.html(concept_layout_styles)


# ============================================================
# MANUAL TESTS
# ============================================================
# 1. Resize the window with the outline and conversation visible.
# 2. Verify the input stays usable and the outline remains readable.
