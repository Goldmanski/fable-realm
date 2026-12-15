"""Co-Author animation and workflow progress in the browser."""

import json

from ._assets import read_ui_asset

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

def render_coauthor_typewriter_runtime():
    """Install one shared, rerun-safe irregular typewriter for all Co-Author views."""
    script = read_ui_asset("coauthor_runtime/render_coauthor_typewriter_runtime.html")
    styles, markup = read_ui_asset("coauthor/setup.html").split("</style>", 1)
    st.html(styles + "</style>")
    setup_script = read_ui_asset("coauthor_runtime/setup.js")
    setup_script = setup_script.replace("__SETUP_MARKUP__", json.dumps(markup))
    script = script.replace("/* BIOS_SETUP */", setup_script)
    # Newer Streamlit versions can run this in the app document, which lets
    # autofocus work. Older versions do not accept unsafe_allow_javascript;
    # fall back to the component iframe so this runtime cannot abort the page
    # render (the iframe fallback still supports the shared animations).
    try:
        st.html(script, unsafe_allow_javascript=True)
    except TypeError as error:
        if "unsafe_allow_javascript" not in str(error):
            raise
        components.html(script, width=1, height=0, scrolling=False)


# ============================================================
# MANUAL TESTS
# ============================================================
# 1. Open a new suggestion, then rerun the page without changing it.
# 2. Verify the text animation runs once and the palette remains intact.
