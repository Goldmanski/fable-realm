"""Studio styles, transitions and panel layout."""

from ._assets import read_ui_asset

import streamlit as st
import streamlit.components.v1 as components
from src.fable_realm.ui.navigation import render_navigation
from src.fable_realm.ui.workflow_progress import (
    STUDIO_CHAPTER_TARGET,
    render_workflow_progress,
)
from src.fable_realm.ui.coauthor_panel import gold_frame_corner_css, render_workflow_progress_palette


# ============================================================
# RENDER STUDIO STYLES
# ============================================================

def _render_studio_styles():
    studio_styles = read_ui_asset("studio_layout/render_studio_styles.html")
    studio_styles = studio_styles.replace(
        "</style>",
        gold_frame_corner_css(
            (".st-key-studio_project_header",),
            inner_radius=12,
        )
        + gold_frame_corner_css(
            (
                ".st-key-studio_story_structure",
                ".st-key-studio_scene_workspace",
                ".st-key-studio_right_panel",
            ),
            inner_radius=11,
        )
        + read_ui_asset("studio_layout/panel_styles.css")
        + "\n</style>",
        1,
    )
    st.html(studio_styles)


# ============================================================
# RESTORE PREVIOUS STUDIO SCROLL LOCK
# ============================================================

def _restore_previous_studio_scroll_lock():
    """Remove inline viewport styles left by the earlier scroll-lock attempt."""
    script = r"""
      <script>
        (() => {
          let doc;
          try { doc = window.parent.document; }
          catch (error) { doc = document; }
          const appWindow = doc.defaultView || window;
          const state = appWindow.__fableStudioViewportLock;
          if (!state) return;
          state.observer?.disconnect();
          if (state.resizeHandler) {
            appWindow.removeEventListener('resize', state.resizeHandler);
          }
          state.restore?.();
          delete appWindow.__fableStudioViewportLock;
          [doc.scrollingElement, doc.body, doc.querySelector('[data-testid="stMain"]')]
            .filter(Boolean)
            .forEach((element) => { element.scrollTop = 0; });
          appWindow.scrollTo(0, 0);
        })();
      </script>
    """
    _run_layout_script(script)


# ============================================================
# RENDER STUDIO SCENE TRANSITION
# ============================================================

def _render_studio_scene_transition():
    """Animate only fully rendered scene changes, keeping Streamlit's row intact."""
    script = read_ui_asset("studio_layout/render_studio_scene_transition.html")
    with st.container(key="studio_scene_transition_helper"):
        components.html(script, width=1, height=0, scrolling=False)


# ============================================================
# RENDER STUDIO HEADER
# ============================================================

def _render_studio_header(chapter_count=None):
    """Render Studio navigation and workflow progress in the shared top header."""
    with st.container(key="studio_workspace_top"):
        render_navigation("studio")
        if chapter_count is not None:
            render_workflow_progress(
                active_step=3,
                completed_items=chapter_count,
                total_items=STUDIO_CHAPTER_TARGET,
            )
            render_workflow_progress_palette()


# ============================================================
# SYNC STUDIO SIDE PANEL HEIGHTS
# ============================================================

def _sync_studio_side_panel_heights():
    """Match the Co-Author panel to the scene height in window mode."""
    script = read_ui_asset("studio_layout/sync_studio_side_panel_heights.html")
    try:
        st.html(script, unsafe_allow_javascript=True)
    except TypeError:
        components.html(script, height=0)


# ============================================================
# SYNC STUDIO COAUTHOR WORKSPACE LAYOUT
# ============================================================

def _sync_studio_coauthor_workspace_layout():
    """Size Studio's existing Co-Author frame, then use Blueprint's grid."""
    script = read_ui_asset("studio_layout/sync_studio_coauthor_workspace_layout.html")
    _run_layout_script(script)


# ============================================================
# SYNC STUDIO SCENE PANEL TO IMAGE
# ============================================================

def _sync_studio_scene_panel_to_image():
    """Size the scene card from its image and auto-scroll when dialogue grows."""
    script = read_ui_asset("studio_layout/sync_studio_scene_panel_to_image.html")
    _run_layout_script(script)


# ============================================================
# SYNC STUDIO STRUCTURE PANEL TO SCENE
# ============================================================

def _sync_studio_structure_panel_to_scene():
    """Match Story Structure's height to the content-sized scene in window mode."""
    script = read_ui_asset("studio_layout/sync_studio_structure_panel_to_scene.html")
    _run_layout_script(script)


# ============================================================
# SYNC STUDIO VIEWPORT WORKBENCH HEIGHT
# ============================================================

def _sync_studio_viewport_workbench_height():
    """Size the desktop Studio panels to the shared viewport bottom margin."""
    script = read_ui_asset("studio_layout/sync_studio_viewport_workbench_height.html")
    _run_layout_script(script)


# ============================================================
# RUN LAYOUT SCRIPT
# ============================================================

def _run_layout_script(script):
    try:
        st.html(script, unsafe_allow_javascript=True)
    except TypeError as error:
        if "unsafe_allow_javascript" not in str(error):
            raise
        components.html(script, width=1, height=0, scrolling=False)


# ============================================================
# MANUAL TESTS
# ============================================================
# 1. Confirm Home and Map are available without Back. Open a scene with long dialogue and resize the window.
# 2. Check the panel heights and scroll to the final line.
