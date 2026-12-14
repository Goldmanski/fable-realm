"""Concept introduction and stage selection."""

from ._assets import read_ui_asset

from pathlib import Path
import base64
import json
import streamlit as st
import streamlit.components.v1 as components
from src.fable_realm.ui.navigation import render_navigation
from src.fable_realm.ui.buttons import BUTTON_GOLD_MOVING, BUTTON_ICON_CLOSE, render_button_system
from .concept_map import build_intro_map
from .concept_state import (
    _continue_to_blueprint,
    _continue_to_final_story,
    _continue_to_studio,
    _open_concept_intro_stage,
    _return_to_home,
    _signal_concept_render_ready,
)


# ============================================================
# LOAD CONCEPT BACKGROUND
# ============================================================

def load_concept_background():

    image_path = Path(__file__).parent / "assets" / "concept_map.png"

    if not image_path.exists():
        return None

    image_data = base64.b64encode(
        image_path.read_bytes()
    ).decode("utf-8")

    return f"data:image/webp;base64,{image_data}"


# ============================================================
# RENDER INTRO
# ============================================================

def render_intro(services, user_id, project_id, intro_stage_states, default_intro_stage, start_error):
    background_image = load_concept_background()

    if background_image:

        background = (
            "linear-gradient("
            "rgba(8, 10, 15, 0.18), "
            "rgba(8, 10, 15, 0.24)"
            f"), url('{background_image}')"
        )

    else:

        background = (
            "linear-gradient(135deg, #10141d, #27231d, #0b0e14)"
        )

    st.html(
                read_ui_asset("concept_intro/background.html").replace(
                    "__CONCEPT_BACKGROUND__", background, 1
                )
    )

    st.html(read_ui_asset("concept_intro/intro_styles.html"))

    # INTRODUCTION SCREEN

    with st.container(key="concept_start_screen"):

        map_document = build_intro_map(intro_stage_states, default_intro_stage)

        with st.container(key="concept_map_overlay"):
            components.html(
                map_document,
                height=1080,
                scrolling=False,
            )

        render_navigation("concept", back_page="journey")

        with st.container(key="concept_intro_info_panel"):
            # The selected description is created by the map controller in
            # this stable panel. This avoids Streamlit reusing an empty st.html
            # child when the user returns from the Concept workspace.
            pass

            with st.container(key="concept_intro_action_get_started"):
                st.html(
                    '<span class="concept-intro-action-state-marker '
                    'concept-intro-action-state-marker--ready" aria-hidden="true"></span>'
                )
                st.button(
                    "BACK TO HOME PAGE  →",
                    type="secondary",
                        key="concept_intro_action_button_get_started",
                    use_container_width=True,
                    on_click=_return_to_home,
                )

            with st.container(key="concept_intro_action_concept"):
                concept_action_state = intro_stage_states.get("concept", "locked")
                if concept_action_state != "locked":
                    if intro_stage_states.get("read_only"):
                        concept_action_label = "VIEW ORIGINAL CONCEPT  →"
                    elif project_id is not None:
                        concept_action_label = 'BACK TO CONCEPT  →'
                    else:
                        concept_action_label = 'START WITH A CONCEPT  →'
                    st.button(
                        concept_action_label,
                        type="secondary",
                        key="concept_intro_action_button_concept",
                        use_container_width=True,
                        on_click=_open_concept_intro_stage,
                        args=(services, user_id, False),
                    )

            with st.container(key="concept_intro_action_blueprint"):
                blueprint_action_state = intro_stage_states.get("blueprint", "locked")
                if blueprint_action_state != "locked":
                    if intro_stage_states.get("read_only"):
                        blueprint_action_label = "VIEW ORIGINAL BLUEPRINT  →"
                    elif blueprint_action_state == 'completed':
                        blueprint_action_label = 'BACK TO BLUEPRINT  →'
                    else:
                        blueprint_action_label = 'CONTINUE TO BLUEPRINT  →'
                    st.button(
                        blueprint_action_label,
                        type="secondary",
                        key="concept_intro_action_button_blueprint",
                        use_container_width=True,
                        on_click=_continue_to_blueprint,
                    )

            with st.container(key="concept_intro_action_studio"):
                studio_action_state = intro_stage_states.get("studio", "locked")
                if studio_action_state != "locked":
                    if intro_stage_states.get("read_only"):
                        studio_action_label = "CONTINUE WRITING  →"
                    elif studio_action_state == 'completed':
                        studio_action_label = 'BACK TO STUDIO  →'
                    else:
                        studio_action_label = 'CONTINUE TO STUDIO  →'
                    st.button(
                        studio_action_label,
                        type="secondary",
                        key="concept_intro_action_button_studio",
                        use_container_width=True,
                        on_click=_continue_to_studio,
                    )

            with st.container(key="concept_intro_action_final_story"):
                final_story_action_state = intro_stage_states.get("final-story", "locked")
                if final_story_action_state != "locked":
                    if final_story_action_state == 'completed':
                        final_story_action_label = 'BACK TO FINAL STORY  →'
                    else:
                        final_story_action_label = 'CONTINUE TO FINAL STORY  →'
                    st.button(
                        final_story_action_label,
                        type="secondary",
                        key="concept_intro_action_button_final_story",
                        use_container_width=True,
                        on_click=_continue_to_final_story,
                    )

        render_button_system(
            [
                {
                    "selector": (
                        ".st-key-concept_intro_info_panel "
                        "[class*=st-key-concept_intro_action_].is-visible "
                        "[data-testid=stButton] button"
                    ),
                    "variant": BUTTON_GOLD_MOVING,
                },
                {
                    "selector": ".st-key-concept_intro_info_panel .concept-info-close",
                    "variant": BUTTON_ICON_CLOSE,
                },
            ],
            helper_key="concept_intro_button_system",
        )

        # The Blueprint action on the intro map uses the same server-side
        # callback as Concept's CONTINUE TO BLUEPRINT button, but it is
        # outside the Concept workspace click handler. Install the same
        # pre-rerun cover for this route so the intro map cannot flash
        # while Streamlit mounts the Blueprint page.
        original_plan = bool(intro_stage_states.get("read_only"))
        blueprint_transition = read_ui_asset("concept_intro/intro_transition.html")
        blueprint_transition = blueprint_transition.replace("__ORIGINAL_PLAN__", json.dumps(original_plan), 1)
        components.html(
            blueprint_transition,
            width=1,
            height=1,
            scrolling=False,
        )

    if start_error:
        _signal_concept_render_ready()


# ============================================================
# MANUAL TESTS
# ============================================================
# 1. Open the map before creation and again after saving a story.
# 2. Open each original plan from a fresh visit to the map after creation.
#    Each summary remains visible without the editor loading overlay.
