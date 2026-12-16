"""Co-Author animation and workflow progress in the browser."""

import json

from ._assets import read_ui_asset
from .coauthor_theme import BIOS_MUTED, BIOS_TEXT

import streamlit as st
import streamlit.components.v1 as components


# ============================================================
# RENDER WORKFLOW PROGRESS PALETTE
# ============================================================

def render_workflow_progress_palette():
    """Match workflow upcoming arrows to the BIOS blue across app pages."""
    script = read_ui_asset("coauthor_runtime/render_workflow_progress_palette.html")
    components.html(script, width=1, height=0, scrolling=False)


# ============================================================
# RENDER COAUTHOR TYPEWRITER RUNTIME
# ============================================================

def coauthor_runtime_assets():
    script = read_ui_asset("coauthor_runtime/render_coauthor_typewriter_runtime.html")
    styles, markup = read_ui_asset("coauthor/setup.html").split("</style>", 1)
    styles = styles.replace("__BIOS_MUTED__", BIOS_MUTED).replace("__BIOS_TEXT__", BIOS_TEXT)
    setup_script = read_ui_asset("coauthor_runtime/setup.js")
    setup_script = setup_script.replace("__SETUP_MARKUP__", json.dumps(markup))
    script = script.replace("/* BIOS_SETUP */", setup_script)
    return styles.removeprefix("<style>"), script


def render_coauthor_typewriter_runtime():
    """Install one shared, rerun-safe irregular typewriter for all Co-Author views."""
    styles, script = coauthor_runtime_assets()
    st.html("<style>" + styles + "</style>")
    # This runtime controls the parent Streamlit document from its helper iframe.
    components.html(script, width=1, height=0, scrolling=False)



# ============================================================
# MANUAL TESTS
# ============================================================
# 1. Open a new suggestion, then rerun the page without changing it.
# 2. Verify the text animation runs once and the palette remains intact.
