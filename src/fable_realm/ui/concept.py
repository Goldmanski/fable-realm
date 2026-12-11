from uuid import uuid4
from html import escape
from pathlib import Path
import base64
import json
import hashlib

import streamlit as st
import streamlit.components.v1 as components

from src.fable_realm.ui.navigation import render_navigation
from src.fable_realm.ui.loading_screen import fullscreen_loading_screen
from src.fable_realm.ui.workflow_progress import render_workflow_progress
from src.fable_realm.ui.ai_coauthor import (
    COAUTHOR_STARTUP_MESSAGE,
    gold_frame_corner_css,
    render_coauthor_header,
    render_coauthor_workspace,
    render_workflow_progress_palette,
)
from src.fable_realm.ui.buttons import (
    BUTTON_GOLD_MOVING,
    BUTTON_INACTIVE,
    BUTTON_ICON_CLOSE,
    BUTTON_TILE,
    BUTTON_TILE_ACTIVE_CLASS,
    BUTTON_TILE_INACTIVE_CLASS,
    BUTTON_RUNTIME_JS,
    BUTTON_STYLES,
    button_class,
    render_button_system,
)

DEFAULT_MODEL = "gpt-4o"

CONCEPT_SECTIONS = {
    "story_idea": "Story Idea",
    "genre": "Genre",
    "world": "World",
    "main_characters": "Main Characters",
    "atmosphere": "Atmosphere",
    "main_conflict": "Main Conflict",
    "story_direction": "Story Direction",
}


def _start_concept_workspace(services, user_id):
    try:
        if st.session_state.get("concept_project_id") is None:
            create_concept_project(services=services, user_id=user_id)

        st.session_state["concept_workspace_active"] = True
        st.session_state.pop("concept_start_error", None)
    except Exception as error:
        st.session_state["concept_start_error"] = (
            f"Could not create the project: {error}"
        )


def _return_to_home():
    st.session_state["concept_workspace_active"] = False
    st.session_state["current_page"] = "home"


def _continue_to_blueprint(is_locked=False):
    if is_locked:
        return
    st.session_state["blueprint_scroll_reset_token"] = (
        st.session_state.get("blueprint_scroll_reset_token", 0) + 1
    )
    st.session_state["current_page"] = "blueprint"


def _open_concept_intro_stage(services, user_id, is_locked=False):
    if is_locked:
        return

    # The Concept stage is the first step after the intro map. Create the
    # project here when the user has not started one from Home yet.
    _start_concept_workspace(services, user_id)

    if st.session_state.get("concept_workspace_active"):
        st.session_state["current_page"] = "concept"


def _continue_to_studio(is_locked=False):
    if is_locked:
        return
    st.session_state["current_page"] = "studio"


def _continue_to_final_story(is_locked=False):
    if is_locked:
        return
    st.session_state["current_page"] = "final_story"


def _signal_concept_render_ready():
    """Release the intro-map transition after the Concept workspace is ready.

    This follows the same page-swap and layout-stability handshake used by
    Blueprint. The helper is also called on error returns so the loading layer
    cannot hide a visible Streamlit error indefinitely.
    """
    with st.container(key="concept_render_ready_helper"):
        components.html(
            r"""
            <script>
            (() => {
              const appDocument = (() => {
                try { return window.parent.document; }
                catch (error) { return document; }
              })();
              const appWindow = appDocument.defaultView || window;
              const overlayId = "fable-concept-intro-transition-overlay";
              const transitionClass = "fable-concept-intro-transition";

              // There is nothing to release during an ordinary Concept render.
              if (!appDocument.getElementById(overlayId)) return;

              let attempts = 0;
              let firstLayoutSeenAt = null;
              let lastLayoutChangeAt = null;
              let previousLayoutSignature = null;
              let stableFrameCount = 0;
              let fallbackTimeoutId = null;

              const requiredSelectors = [
                ".st-key-concept_workspace",
                ".st-key-concept_workspace_top",
                ".st-key-concept_workspace_top .fable-workflow-progress",
                ".st-key-concept_sidebar",
                ".st-key-concept_sidebar .concept-section-list",
                ".st-key-concept_conversation",
                '[data-testid="stMain"]',
              ];

              const removeOverlay = () => {
                if (fallbackTimeoutId !== null) {
                  appWindow.clearTimeout(fallbackTimeoutId);
                  fallbackTimeoutId = null;
                }
                appDocument.getElementById(overlayId)?.remove();
                appDocument.body.classList.remove(transitionClass);
              };

              const getLayoutSignature = () => {
                const elements = requiredSelectors.map((selector) =>
                  appDocument.querySelector(selector)
                );
                if (elements.some((element) => !element)) return null;

                const measurements = elements.map((element) => {
                  const rect = element.getBoundingClientRect();
                  if (rect.width <= 0 || rect.height <= 0) return null;
                  return [
                    rect.top,
                    rect.left,
                    rect.width,
                    rect.height,
                    element.scrollHeight,
                  ].map((value) => Math.round(value * 10) / 10);
                });

                if (measurements.some((measurement) => measurement === null)) {
                  return null;
                }

                const main = appDocument.querySelector('[data-testid="stMain"]');
                measurements.push([
                  main ? main.scrollTop : null,
                  main ? main.scrollHeight : null,
                  main ? main.clientHeight : null,
                ]);
                return JSON.stringify(measurements);
              };

              const releaseOverlay = () => {
                const overlay = appDocument.getElementById(overlayId);
                if (!overlay) return true;

                const conceptMounted = Boolean(
                  appDocument.querySelector(".st-key-concept_workspace")
                );
                const errorVisible = Boolean(
                  appDocument.querySelector('[data-testid="stAlert"]') ||
                  appDocument.querySelector('[data-testid="stException"]')
                );

                // Show errors instead of leaving the user behind the overlay.
                if (errorVisible && !conceptMounted) {
                  removeOverlay();
                  return true;
                }
                if (!conceptMounted) return false;

                const signature = getLayoutSignature();
                if (signature === null) {
                  previousLayoutSignature = null;
                  lastLayoutChangeAt = null;
                  stableFrameCount = 0;
                  return false;
                }

                const now = appWindow.performance.now();
                if (firstLayoutSeenAt === null) firstLayoutSeenAt = now;
                if (signature === previousLayoutSignature) {
                  stableFrameCount += 1;
                } else {
                  previousLayoutSignature = signature;
                  lastLayoutChangeAt = now;
                  stableFrameCount = 0;
                }

                const layoutHasSettled =
                  now - firstLayoutSeenAt >= 650 &&
                  now - lastLayoutChangeAt >= 220 &&
                  stableFrameCount >= 8;

                if (!layoutHasSettled) return false;
                removeOverlay();
                return true;
              };

              const waitForPageSwap = () => {
                if (releaseOverlay()) return;

                attempts += 1;
                if (attempts >= 900) {
                  const conceptMounted = Boolean(
                    appDocument.querySelector(".st-key-concept_workspace")
                  );
                  const errorVisible = Boolean(
                    appDocument.querySelector('[data-testid="stAlert"]') ||
                    appDocument.querySelector('[data-testid="stException"]')
                  );
                  if (conceptMounted || errorVisible) {
                    removeOverlay();
                  }
                  return;
                }
                appWindow.requestAnimationFrame(waitForPageSwap);
              };

              // Same conditional 12-second safety release as Blueprint:
              // remove the overlay as soon as the destination workspace
              // (or a visible Streamlit error) exists, even if Streamlit
              // keeps the outgoing intro container mounted temporarily.
              fallbackTimeoutId = appWindow.setTimeout(() => {
                const conceptMounted = Boolean(
                  appDocument.querySelector(".st-key-concept_workspace")
                );
                const errorVisible = Boolean(
                  appDocument.querySelector('[data-testid="stAlert"]') ||
                  appDocument.querySelector('[data-testid="stException"]')
                );
                if (conceptMounted || errorVisible) {
                  console.warn(
                    "[FABLE_CONCEPT_TRANSITION] Releasing overlay via Blueprint-style safety timeout."
                  );
                  removeOverlay();
                }
              }, 12000);

              appWindow.requestAnimationFrame(() =>
                appWindow.requestAnimationFrame(waitForPageSwap)
              );
            })();
            </script>
            """,
            height=0,
            scrolling=False,
        )


def _get_intro_stage_states(services, user_id, project_id):
    """Return stage access based on the saved Concept and Blueprint progress."""
    states = {
        # Reaching the intro map means the Get Started step is complete.
        # This is independent of whether the user has completed Concept.
        "get-started": "completed",
        "concept": "available",
        "blueprint": "locked",
        "studio": "locked",
        "final-story": "locked",
    }

    # Concept is always the first accessible stage, even before a project
    # exists. Its action creates the project before opening the workspace.
    if project_id is None:
        return states

    try:
        concept, _ = services["concept_service"].get_concept(
            project_id=project_id,
            user_id=user_id,
        )
    except Exception:
        return states

    if concept is None:
        return states

    if getattr(concept, "status", None) != "Ready":
        return states

    states["concept"] = "completed"
    states["blueprint"] = "available"

    try:
        blueprint = services["blueprint_service"].get_blueprint(
            project_id=project_id,
            user_id=user_id,
        )
    except Exception:
        return states

    if blueprint is None:
        return states

    blueprint_sections = (
        "title",
        "synopsis",
        "genre",
        "world",
        "main_characters",
        "atmosphere",
        "main_conflict",
        "plot_outline",
        "story_direction",
    )

    if all(
        getattr(blueprint, section_name).accepted
        for section_name in blueprint_sections
    ):
        states["blueprint"] = "completed"
        states["studio"] = "available"

    return states


def create_concept_project(services, user_id):

    project, concept = services["project_creation_service"].create_concept_project(
        project_id=str(uuid4()),
        project_title="Untitled Story",
        user_id=user_id,
    )

    st.session_state["concept_project_id"] = project.id


# ============================================================
# LOAD INTRODUCTION BACKGROUND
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
# FORMAT HTML VALUES
# ============================================================

def format_html_value(value):

    if isinstance(value, list):
        value = "\n".join(value)

    return escape(str(value or "")).replace("\n", "<br>")


# ============================================================
# CONCEPT OVERVIEW
# ============================================================

@st.dialog("Concept Overview", width="large")
def show_concept_overview(concept):

    sections_html = []

    for section_name, label in CONCEPT_SECTIONS.items():

        section = getattr(concept, section_name)

        if section.value:

            value_html = format_html_value(section.value)

            if section.source == "ai":

                if section.accepted:
                    status = "Accepted by you"
                    status_class = "accepted"
                else:
                    status = "Awaiting confirmation"
                    status_class = "review"

            else:
                status = "Provided by you"
                status_class = "accepted"

        else:

            value_html = "Not collected yet."
            status = "Incomplete"
            status_class = "empty"

        sections_html.append(
            f"""
            <div class="overview-section">

                <div class="overview-section-header">

                    <div class="overview-section-title">
                        {escape(label)}
                    </div>

                    <span class="overview-status {status_class}">
                        {status}
                    </span>

                </div>

                <div class="overview-section-content">
                    {value_html}
                </div>

            </div>
            """
        )

    st.html("""
    <style>

    .overview-intro {
        color: #A5A5AA;
        font-size: 13px;
        margin-bottom: 22px;
    }

    .overview-section {
        padding: 17px 0;
        border-bottom: 1px solid rgba(255,255,255,0.09);
    }

    .overview-section-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        gap: 12px;
        margin-bottom: 12px;
    }

    .overview-section-title {
        font-size: 15px;
        font-weight: 650;
        color: #F2F0EC;
    }

    .overview-status {
        font-size: 10px;
        letter-spacing: 0.5px;
        padding: 5px 9px;
        border-radius: 20px;
        white-space: nowrap;
    }

    .overview-status.accepted {
        color: #A7C9AD;
        background: rgba(80,150,95,0.13);
    }

    .overview-status.review {
        color: #D6B77E;
        background: rgba(184,154,98,0.13);
    }

    .overview-status.empty {
        color: #999999;
        background: rgba(255,255,255,0.06);
    }

    .overview-section-content {
        color: #B8B8BE;
        font-size: 13px;
        line-height: 1.8;
    }

    </style>
    """)

    st.html(
        '<div class="overview-intro">'
        'A summary of your story concept and the decisions made during your conversation.'
        '</div>'
    )

    st.html("\n".join(sections_html))


# ============================================================
# RENDER CONCEPT
# ============================================================

def render_concept(services, user_id):

    start_error = st.session_state.pop("concept_start_error", None)
    if start_error:
        st.error(start_error)

    project_id = st.session_state.get("concept_project_id")

    workspace_active = st.session_state.get(
        "concept_workspace_active",
        False,
    )

    intro_stage_states = (
        _get_intro_stage_states(services, user_id, project_id)
        if not workspace_active
        else {}
    )
    default_intro_stage = next(
        (
            stage_key
            for stage_key in ("concept", "blueprint", "studio", "final-story")
            if intro_stage_states.get(stage_key) == "available"
        ),
        "concept",
    )

    # ========================================================
    # CONCEPT INTRODUCTION
    # ========================================================

    if not workspace_active:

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
            f"""
            <style>

            /* APPLICATION BACKGROUND */

            [data-testid="stMainBlockContainer"],
            .block-container {{
                max-width: none !important;
                width: 100% !important;
                padding: 0 !important;
                margin: 0 !important;
            }}

            [data-testid="stAppViewContainer"] {{
                background: #080b11;
                overflow: hidden;
            }}

            /* FULLSCREEN CONCEPT SCREEN - SAME STRUCTURE AS HOME */

            .st-key-concept_start_screen {{
                position: fixed !important;
                top: 0 !important;
                left: 0 !important;

                width: 100vw !important;
                height: 100vh !important;
                min-height: 100vh !important;
                max-height: 100vh !important;

                margin: 0 !important;
                padding: clamp(20px, 3vw, 48px) clamp(24px, 5vw, 64px);

                box-sizing: border-box;
                border: none;
                border-radius: 0;

                background-image: {background};
                background-size: cover;
                background-position: center;
                background-repeat: no-repeat;

                overflow: hidden;
                z-index: 1;
            }}

            .st-key-concept_start_screen > [data-testid="stVerticalBlock"] {{
                position: relative;
                z-index: 1;
                height: 100%;
                min-height: 0;
                justify-content: space-between;
            }}

            /*
             * In a normal browser window, keep the map viewport in place but
             * let the intro content scroll inside it. Fullscreen keeps the
             * original fixed, non-scrolling composition.
             */
            @media screen and (min-width: 801px) {{
                html:not(.fable-app-fullscreen) .st-key-concept_start_screen {{
                    overflow-x: hidden !important;
                    overflow-y: auto !important;
                    overscroll-behavior-y: contain;
                    scrollbar-width: thin;
                    scrollbar-color: rgba(214,183,126,.45) transparent;
                    padding-bottom: clamp(360px, 45vh, 440px) !important;
                }}

                html:not(.fable-app-fullscreen) .st-key-concept_start_screen > [data-testid="stVerticalBlock"] {{
                    height: auto !important;
                    min-height: 100vh !important;
                    overflow: visible !important;
                }}
            }}

            .st-key-concept_map_overlay {{
                position: fixed !important;
                inset: 0 !important;
                z-index: 2 !important;
                width: 100vw !important;
                height: 100vh !important;
                overflow: visible !important;
                pointer-events: none !important;
            }}

            .st-key-concept_map_overlay iframe {{
                position: fixed !important;
                inset: 0 !important;
                width: 100vw !important;
                height: 100vh !important;
                border: 0 !important;
                pointer-events: auto !important;
            }}

            /* TOP BAR - SAME BRANDING AS HOME */

            .concept-start-brand {{
                color: #D6B77E;
                font-family: Georgia, serif;
                font-size: 17px;
                letter-spacing: 4px;
                margin-top: 5px;
            }}

            /* JOURNEY BACK BUTTON */

            .st-key-concept_intro_back_button {{
                display: flex !important;
                justify-content: flex-end !important;
            }}

            .st-key-concept_intro_back_button button {{
                width: auto !important;
                min-height: 42px !important;
                padding: 10px 14px !important;

                background: rgba(8, 10, 15, 0.25) !important;
                color: #D6B77E !important;

                border: 1px solid rgba(184, 154, 98, 0.35) !important;
                border-radius: 6px !important;

                font-size: 12px !important;
                font-weight: 600 !important;
                letter-spacing: 1px !important;
                white-space: nowrap !important;

                box-shadow: none !important;
                transition:
                    color 0.2s ease,
                    border-color 0.2s ease,
                    background 0.2s ease,
                    transform 0.22s ease !important;
            }}

            .st-key-concept_intro_back_button button:hover {{
                color: #E3C995 !important;
                border-color: #D6B77E !important;
                background: rgba(184, 154, 98, 0.12) !important;

                transform: translateY(-2px) !important;
                filter: none !important;
                box-shadow: none !important;
            }}

            .st-key-concept_intro_back_button button:active:not(:disabled) {{
                transform: translateY(0) scale(0.98) !important;
            }}

            .st-key-concept_intro_back_button button:focus,
            .st-key-concept_intro_back_button button:focus-visible {{
                outline: none !important;
                box-shadow: none !important;
                border-color: rgba(214, 183, 126, 0.72) !important;
                color: #D6B77E !important;
                background: rgba(8, 10, 15, 0.25) !important;
            }}

            .concept-map-marker-halo {{
                fill: rgba(255, 190, 76, 0.16);
                stroke: rgba(255, 218, 155, 0.58);
                stroke-width: 2;
            }}

            .concept-map-marker {{
                fill: #24180f;
                stroke: rgba(255, 218, 155, 0.72);
                stroke-width: 4;
            }}

            .concept-map-marker.completed {{
                fill: #D6B77E;
                stroke: #FFE0A0;
            }}

            .concept-map-marker.active {{
                fill: #FFF0C9;
                stroke: #FFB347;
                filter: drop-shadow(0 0 9px rgba(255, 168, 55, 1));
            }}

            .concept-map-marker-pulse {{
                fill: none;
                stroke: rgba(255, 190, 76, 0.95);
                stroke-width: 3;
                transform-box: fill-box;
                transform-origin: center;
                animation: conceptMapMarkerPulse 2.2s ease-out infinite;
            }}

            .concept-map-label {{
                fill: rgba(241, 230, 210, 0.9);
                stroke: rgba(35, 21, 10, 0.92);
                stroke-width: 5px;
                paint-order: stroke fill;
                filter: drop-shadow(0 2px 3px rgba(0, 0, 0, 0.85));
                font-family: Georgia, serif;
                font-size: 19px;
                font-weight: 600;
                letter-spacing: 1px;
                text-anchor: middle;
            }}

            .concept-map-label.completed {{
                fill: #D6B77E;
            }}

            .concept-map-label.active {{
                fill: #FFE0A0;
                font-weight: 700;
            }}
            @keyframes conceptMapMarkerPulse {{
                0% {{ transform: scale(0.75); opacity: 0.9; }}
                100% {{ transform: scale(2.3); opacity: 0; }}
            }}

            @media (prefers-reduced-motion: reduce) {{
                .concept-map-route-future-glow,
                .concept-map-route-future,
                .concept-map-marker-pulse {{
                    animation: none;
                    stroke-dashoffset: 0;
                }}
            }}

            /* GRID */

            .concept-process-steps {{
                display: grid;
                grid-template-columns: repeat(3, minmax(0, 1fr));
                align-items: start;
                gap: 24px;
                width: 100%;
            }}

            /* BASE CARD - FIXED HEIGHT */

            .concept-process-card {{
                appearance: none;
                -webkit-appearance: none;
                font: inherit;
                color: inherit;
                text-decoration: none !important;
                cursor: pointer;

                position: relative;
                height: 285px;
                min-height: 285px;
                max-height: 285px;
                padding: 34px 28px 30px;
                box-sizing: border-box;
                overflow: hidden;

                display: flex;
                flex-direction: column;
                align-items: center;
                justify-content: center;
                text-align: center;

                background: rgba(8, 11, 17, 0.46);
                border: 1px solid rgba(255,255,255,0.16);
                border-radius: 10px;

                box-shadow: 0 8px 28px rgba(0,0,0,0.16);
                backdrop-filter: blur(2px);
                -webkit-backdrop-filter: blur(2px);

                transition:
                    transform 0.25s ease,
                    border-color 0.25s ease,
                    background 0.25s ease,
                    box-shadow 0.25s ease;
            }}

            /* HOVER EFFECT */

            .concept-process-card:hover {{
                transform: translateY(-5px);
                border-color: rgba(214,183,126,0.75);
                background: rgba(15, 17, 22, 0.64);

                box-shadow:
                    0 12px 30px rgba(0,0,0,0.3),
                    0 0 18px rgba(214,183,126,0.10);
            }}

            /* A clicked card keeps the subtle gold selection border. */
            .concept-process-card.selected {{
                border-color: rgba(238, 198, 126, 0.82);
                box-shadow:
                    0 0 0 1px rgba(238, 198, 126, 0.18),
                    0 0 15px rgba(214, 183, 126, 0.09);
                z-index: 1;
            }}

            /* The focused card receives the same subtle gold border. */
            .concept-process-card:focus {{
                outline: none;
                border-color: rgba(238, 198, 126, 0.82);
                box-shadow:
                    0 0 0 1px rgba(238, 198, 126, 0.18),
                    0 0 15px rgba(214, 183, 126, 0.09);
                z-index: 1;
            }}

            .concept-process-card:focus-visible {{
                outline: 1px solid rgba(255, 215, 150, 0.55);
                outline-offset: 3px;
            }}

            .concept-process-card:active {{
                transform: translateY(0) scale(0.98);
            }}


            /* ACTIVE CARD - CONCEPT */

            .concept-process-card.active {{
                height: 285px;
                min-height: 285px;
                max-height: 285px;
                overflow: hidden;

                background: rgba(35, 31, 24, 0.48);
                border-color: rgba(255,255,255,0.16);
                box-shadow: 0 0 18px rgba(214,183,126,0.10);
            }}

            .concept-process-card.active:hover {{
                background: rgba(35, 31, 24, 0.60);
            }}

            /* A selected card keeps the subtle gold selection border. */
            .concept-process-card.active.selected {{
                border-color: rgba(238, 198, 126, 0.82);
                box-shadow:
                    0 0 0 1px rgba(238, 198, 126, 0.18),
                    0 0 15px rgba(214, 183, 126, 0.09);
            }}

            /* INACTIVE CARDS - keep the same warm, full-brightness look as Concept */

            .concept-process-card:not(.active) {{
                background: rgba(35, 31, 24, 0.48);
                border-color: rgba(255,255,255,0.16);
                box-shadow: 0 0 18px rgba(214,183,126,0.10);
            }}

            .concept-process-card:not(.active):hover {{
                background: rgba(35, 31, 24, 0.60);
            }}

            /* NUMBER */

            .concept-process-number {{
                color: #D6B77E;
                font-family: Arial, sans-serif;
                font-size: 10px;
                font-weight: 700;
                letter-spacing: 2px;
                line-height: 1;
                margin-bottom: 15px;
                text-transform: uppercase;
                text-shadow: 0 2px 12px rgba(0,0,0,0.45);
                transition: transform 0.25s ease;
            }}

            .concept-process-card:not(.active) .concept-process-number {{
                color: #D6B77E;
            }}

            /* TITLE */

            .concept-process-title {{
                color: #F1E6D2;
                font-family: Georgia, serif;
                font-size: 24px;
                font-weight: 500;
                letter-spacing: 1.5px;
                margin-bottom: 15px;
                transition: transform 0.25s ease;
            }}

            .concept-process-card:not(.active) .concept-process-title {{
                color: #F1E6D2;
            }}

            /* CURRENT STEP INDICATOR */

            .concept-process-current {{
                display: flex;
                align-items: center;
                justify-content: center;
                gap: 7px;
                margin-bottom: 15px;

                color: rgba(214,183,126,0.82);
                font-family: Georgia, serif;
                font-size: 9px;
                font-weight: 600;
                letter-spacing: 1.7px;
                line-height: 1.2;

                transition: transform 0.25s ease;
            }}

            .concept-process-current-dot {{
                width: 5px;
                height: 5px;
                flex: 0 0 5px;
                border-radius: 50%;
                background: #D6B77E;
                box-shadow: 0 0 7px rgba(214,183,126,0.45);
            }}

            /* DIVIDER */

            .concept-process-rule {{
                width: 42px;
                height: 1px;
                background: rgba(214,183,126,0.65);
                margin-bottom: 17px;
                transition:
                    width 0.25s ease,
                    transform 0.25s ease;
            }}

            .concept-process-card:not(.active) .concept-process-rule {{
                background: rgba(214,183,126,0.65);
            }}

            .concept-process-card:hover .concept-process-rule {{
                width: 76px;
            }}

            /* DESCRIPTION - SAME FLOW AND POSITION FOR HOVER, CLICK AND FOCUS */

            .concept-process-description {{
                position: static;
                width: auto;
                max-width: 285px;
                margin: 0;
                color: #D0CBC2;
                font-family: Georgia, serif;
                font-size: 14px;
                line-height: 1.65;
                text-align: center;

                opacity: 0;
                visibility: hidden;
                max-height: 0;
                overflow: hidden;
                transform: translateY(7px);

                transition:
                    opacity 0.22s ease,
                    transform 0.22s ease,
                    max-height 0.22s ease,
                    margin 0.22s ease,
                    visibility 0.22s ease;
            }}

            .concept-process-card:hover .concept-process-description,
            .concept-process-card.selected .concept-process-description,
            .concept-process-card:focus .concept-process-description {{
                opacity: 1;
                visibility: visible;
                max-height: 90px;
                margin-top: 2px;
                transform: translateY(0);
            }}

            /* MOBILE */

            @media (max-width: 800px) {{

                .concept-process-area {{
                    transform: none;
                }}

                .concept-map {{
                    height: 150px;
                    margin-bottom: 18px;
                }}

                .concept-process-area {{
                    padding: 18px 0 25px;
                }}

                .concept-process-steps {{
                    grid-template-columns: 1fr;
                    gap: 14px;
                }}

                .concept-process-card {{
                    height: auto;
                    min-height: 190px;
                    max-height: none;
                    overflow: visible;
                    padding: 24px 18px;
                }}

                .concept-process-number {{
                    font-size: 10px;
                    margin-bottom: 12px;
                }}

                .concept-process-title {{
                    font-size: 21px;
                    margin-bottom: 10px;
                }}

                .concept-process-card .concept-process-description {{
                    position: static;
                    opacity: 1;
                    visibility: visible;
                    max-height: 90px;
                    margin-top: 2px;
                    transform: none;
                }}

                .concept-process-card.active .concept-process-description {{
                    position: static;
                    transform: none;
                }}

                .concept-process-card.active:hover .concept-process-number,
                .concept-process-card.active:hover .concept-process-title,
                .concept-process-card.active:hover .concept-process-current,
                .concept-process-card.active:hover .concept-process-rule {{
                    transform: none;
                }}

            }}


            /* Keep the gold selection border consistent on all three cards. */
            .concept-process-card:focus {{
                border-color: rgba(238, 198, 126, 0.82) !important;
                box-shadow:
                    0 0 0 1px rgba(238, 198, 126, 0.18),
                    0 0 15px rgba(214, 183, 126, 0.09) !important;
            }}

            @media (max-width: 800px) {{

                .st-key-concept_start_screen {{
                    position: absolute !important;
                    min-height: 100vh !important;
                    height: auto !important;
                    max-height: none !important;
                    overflow-y: auto;
                    padding: 24px 22px;
                }}

                .st-key-concept_start_screen > [data-testid="stVerticalBlock"] {{
                    min-height: calc(100vh - 48px);
                    gap: 28px;
                }}

            }}

            </style>
            """
        )

        st.html("""
        <style>
        /* Compact stage navigation: preserve the dark-and-gold language used elsewhere. */
        .concept-process-area {
            position: fixed !important;
            left: 50% !important;
            /* Center the 76px tiles on Home's 52px GET STARTED button. */
            bottom: calc(clamp(48px, 8vh, 88px) - 12px) !important;
            transform: translateX(-50%) !important;
            width: min(1160px, calc(100vw - 64px)) !important;
            margin: 0 !important;
            padding: 0 !important;
            z-index: 1000004 !important;
        }

        .concept-process-steps {
            display: grid !important;
            grid-template-columns: repeat(5, minmax(0, 1fr)) !important;
            align-items: stretch !important;
            gap: clamp(7px, 1vw, 14px) !important;
            width: 100% !important;
        }

        .concept-process-card {
            appearance: none !important;
            -webkit-appearance: none !important;
            box-sizing: border-box !important;
            width: 100% !important;
            min-width: 0 !important;
            height: 76px !important;
            min-height: 76px !important;
            max-height: 76px !important;
            padding: 8px 7px 7px !important;
            display: flex !important;
            flex-direction: column !important;
            align-items: center !important;
            justify-content: center !important;
            gap: 4px !important;
            overflow: hidden !important;
            cursor: pointer !important;
            color: #F1E6D2 !important;
            background: rgba(15, 16, 18, .34) !important;
            border: 1px solid rgba(184, 154, 98, .46) !important;
            border-radius: 8px !important;
            box-shadow: 0 5px 18px rgba(0,0,0,.24) !important;
            backdrop-filter: blur(3px) saturate(1.08);
            -webkit-backdrop-filter: blur(3px) saturate(1.08);
            font-family: Georgia, serif !important;
            transition: transform .22s ease, border-color .22s ease,
                        background .22s ease, box-shadow .22s ease !important;
        }

        .concept-process-card:hover {
            transform: translateY(-3px) !important;
            border-color: rgba(214,183,126,.86) !important;
            background: rgba(36, 30, 21, .46) !important;
            box-shadow: 0 8px 22px rgba(0,0,0,.32),
                        0 0 13px rgba(214,183,126,.10) !important;
        }

        .concept-process-card:active {
            transform: translateY(0) scale(.98) !important;
        }

        .concept-process-card:focus,
        .concept-process-card:focus-visible {
            outline: none !important;
            border-color: rgba(238,198,126,.9) !important;
            box-shadow: 0 0 0 1px rgba(238,198,126,.18),
                        0 0 15px rgba(214,183,126,.12) !important;
        }

        .concept-process-icon {
            color: #D6B77E;
            font-size: 20px;
            line-height: 1;
            text-shadow: 0 0 10px rgba(214,183,126,.18);
        }

        .concept-process-title {
            color: #F1E6D2;
            font: 500 clamp(10px, .95vw, 13px)/1.15 Georgia, serif;
            letter-spacing: .35px;
            text-align: center;
            white-space: nowrap;
        }

        .concept-process-status {
            color: #D6B77E;
            font: 700 7px/1 Arial, sans-serif;
            letter-spacing: 1px;
            text-transform: uppercase;
        }

        .concept-process-card.completed .concept-process-status {
            color: #D6B77E;
            text-shadow: 0 0 7px rgba(229, 201, 143, 0.22);
        }

        .concept-process-card.locked {
            color: #99938A !important;
            border-color: rgba(142,138,131,.32) !important;
            background: rgba(12,13,16,.32) !important;
        }

        .concept-process-card.locked .concept-process-icon,
        .concept-process-card.locked .concept-process-title,
        .concept-process-card.locked .concept-process-status {
            color: #9B958B !important;
            text-shadow: none !important;
        }

        .concept-process-card.selected,
        .concept-process-card.active {
            border-color: #D6B77E !important;
            background: linear-gradient(145deg, rgba(68,48,22,.52), rgba(20,18,16,.48)) !important;
            box-shadow: 0 0 0 1px rgba(214,183,126,.2),
                        0 0 17px rgba(214,183,126,.18) !important;
        }

        .concept-process-card.selected .concept-process-icon,
        .concept-process-card.active .concept-process-icon {
            color: #FFE0A0;
            text-shadow: 0 0 12px rgba(255,190,76,.6);
        }

        /* Small stage-information panel, opened from a map marker or bottom tile. */
        .st-key-concept_intro_info_panel {
            display: none !important;
            position: fixed !important;
            top: 16px !important;
            left: 16px !important;
            right: auto !important;
            bottom: auto !important;
            transform: none !important;
            width: min(340px, calc(100vw - 32px)) !important;
            max-height: min(440px, 58vh) !important;
            box-sizing: border-box !important;
            overflow-y: auto !important;
            padding: 18px 20px 20px !important;
            margin: 0 !important;
            border: 1px solid rgba(214,183,126,.52) !important;
            border-radius: 10px !important;
            /* Let the illustrated map remain visible beneath the stage panel. */
            background: linear-gradient(145deg, rgba(24,22,18,.70), rgba(8,11,17,.64)) !important;
            box-shadow: 0 14px 36px rgba(0,0,0,.24),
                        0 0 20px rgba(214,183,126,.07) !important;
            backdrop-filter: blur(3px) saturate(1.05);
            -webkit-backdrop-filter: blur(3px) saturate(1.05);
            z-index: 1000010 !important;
        }

        .st-key-concept_intro_info_panel.is-open {
            display: block !important;
            pointer-events: auto !important;
        }

        /* Keep the panel invisible only while its first map-anchored position
           is being calculated. This prevents a one-frame flash at top-left. */
        .st-key-concept_intro_info_panel.is-open.is-positioning {
            visibility: hidden !important;
            pointer-events: none !important;
        }

        .st-key-concept_intro_info_panel > [data-testid="stVerticalBlock"] {
            gap: 0 !important;
        }

        .concept-stage-info-shell {
            position: relative;
            width: 100% !important;
            box-sizing: border-box !important;
            padding-right: 22px;
            pointer-events: auto !important;
        }

        /* BUTTON_ICON_CLOSE in buttons.py owns the original compact close
           button appearance and top-right placement. */

        .concept-stage-info-content {
            display: none;
        }

        .concept-stage-info-content.is-active {
            display: block;
            position: relative;
            z-index: 1;
        }

        .concept-info-eyebrow {
            color: #D6B77E;
            font: 700 9px Arial, sans-serif;
            letter-spacing: 1.7px;
            text-transform: uppercase;
            margin: 0 0 8px;
        }

        .concept-info-title {
            color: #FFF4E2;
            text-shadow: 0 1px 3px rgba(0,0,0,.55);
            font: 500 25px/1.2 Georgia, serif;
            margin: 0 28px 12px 0;
        }

        .concept-info-description {
            color: #E6E0D6;
            text-shadow: 0 1px 3px rgba(0,0,0,.65);
            font: 14px/1.65 Georgia, serif;
            margin: 0 0 17px;
        }

        .concept-info-status {
            padding-top: 11px;
            border-top: 1px solid rgba(214,183,126,.30);
            color: #D6B77E;
            text-shadow: 0 1px 3px rgba(0,0,0,.65);
            font: 700 9px Arial, sans-serif;
            letter-spacing: 1.2px;
            text-transform: uppercase;
        }

        .concept-info-status.available,
        .concept-info-status.completed {
            color: #D6B77E;
            text-shadow: 0 0 7px rgba(229, 201, 143, 0.22);
        }
        .concept-info-status.locked { color: #9B958B; }

        .st-key-concept_intro_action_get_started,
        .st-key-concept_intro_action_concept,
        .st-key-concept_intro_action_blueprint,
        .st-key-concept_intro_action_studio,
        .st-key-concept_intro_action_final_story {
            display: none !important;
            margin-top: 16px !important;
        }

        .st-key-concept_intro_action_get_started.is-visible,
        .st-key-concept_intro_action_concept.is-visible,
        .st-key-concept_intro_action_blueprint.is-visible,
        .st-key-concept_intro_action_studio.is-visible,
        .st-key-concept_intro_action_final_story.is-visible {
            display: block !important;
        }

        /* The state marker is present for CSS only, just like Blueprint's
           Accept This Section marker. It must not consume panel space. */
        .st-key-concept_intro_info_panel [data-testid="stElementContainer"]:has(.concept-intro-action-state-marker) {
            display: none !important;
        }

        /* Popup button layout only. Appearance and interaction are owned by buttons.py. */
        .st-key-concept_intro_info_panel [class*="st-key-concept_intro_action_"] [data-testid="stButton"] button {
            box-sizing: border-box !important;
            width: 100% !important;
            min-height: 52px !important;
            margin: 0 !important;
            padding: 0 18px !important;
            white-space: nowrap !important;
        }

        @media (max-width: 800px) {
            .concept-process-area {
                width: calc(100vw - 20px) !important;
                /* Center the 66px mobile tiles on Home's 52px button (bottom: 36px). */
                bottom: 29px !important;
                overflow-x: auto !important;
                scrollbar-width: none;
            }

            .concept-process-steps {
                grid-template-columns: repeat(5, minmax(78px, 1fr)) !important;
                gap: 5px !important;
            }

            .concept-process-card {
                height: 66px !important;
                min-height: 66px !important;
                max-height: 66px !important;
                padding: 5px 3px !important;
            }

            .concept-process-icon { font-size: 17px; }
            .concept-process-title { font-size: 9px; white-space: normal; }
            .concept-process-status { font-size: 6px; letter-spacing: .5px; }

            .st-key-concept_intro_info_panel {
                width: min(340px, calc(100vw - 20px)) !important;
                max-height: 42vh !important;
            }
        }
        </style>
        """)

        # INTRODUCTION SCREEN

        with st.container(key="concept_start_screen"):

            map_css = r"""

                        .concept-map-svg {
                            position: fixed;
                            inset: 0;
                            display: block;
                            width: 100vw;
                            height: 100vh;
                            overflow: visible;
                            pointer-events: none;
                        }

                        .route-highlight {
                            fill: none;
                            stroke: #F1E6D2;
                            stroke-width: 8;
                            stroke-linecap: butt;
                            stroke-linejoin: miter;
                            stroke-dasharray: 23 16;
                            stroke-dashoffset: 0;
                            opacity: 0;
                            filter: none;
                            transition: opacity 0.3s ease;
                        }

                        /* This separate mask draws the route only after a card click. */
                        .route-reveal-mask {
                            fill: none;
                            stroke: white;
                            stroke-width: 18;
                            stroke-linecap: round;
                            stroke-dasharray: 1000 1000;
                            stroke-dashoffset: 1000;
                        }

                        .marker-halo {
                            fill: rgba(214, 183, 126, 0.13);
                            stroke: rgba(214, 183, 126, 0.58);
                            stroke-width: 2;
                            transition:
                                fill 0.25s ease,
                                stroke 0.25s ease,
                                stroke-width 0.25s ease,
                                filter 0.25s ease;
                        }

                        /* Keep inactive marker centers dark; gold is reserved for the ring. */
                        .marker {
                            fill: #080b11;
                            stroke: #F0D39A;
                            stroke-width: 4;
                            transition: fill 0.25s ease, filter 0.25s ease;
                        }

                        .marker.completed {
                            fill: #080b11;
                            stroke: #F0D39A;
                        }

                        /* Active appearance is applied only by the selected-stage state below. */

                        .marker-pulse-interactive {
                            fill: none;
                            stroke: rgba(255, 190, 76, 0.98);
                            stroke-width: 3;
                            opacity: 0;
                            transform-box: fill-box;
                            transform-origin: center;
                            pointer-events: none;
                        }

                        .map-label {
                            fill: rgba(255, 240, 210, 0.96);
                            stroke: rgba(35, 21, 10, 0.98);
                            stroke-width: 6px;
                            paint-order: stroke fill;
                            filter: drop-shadow(0 2px 4px rgba(0, 0, 0, 0.95));
                            font-family: Georgia, serif;
                            font-size: 19px;
                            font-weight: 700;
                            letter-spacing: 1px;
                            text-anchor: middle;
                            transition: fill 0.25s ease, filter 0.25s ease;
                        }

                        .map-label.active {
                            fill: #FFE0A0;
                        }

                        @keyframes selectedMarkerPulse {
                            0% { transform: scale(0.65); opacity: 0.95; }
                            100% { transform: scale(4.5); opacity: 0; }
                        }

                        @keyframes markerFlash {
                            0% {
                                transform: scale(0.75);
                                filter: drop-shadow(0 0 2px rgba(255,190,76,0.5));
                            }
                            38% {
                                transform: scale(1.75);
                                filter:
                                    drop-shadow(0 0 12px rgba(255,220,145,1))
                                    drop-shadow(0 0 24px rgba(255,150,35,0.95));
                            }
                            100% {
                                transform: scale(1);
                                fill: #FFF4D5;
                                filter:
                                    drop-shadow(0 0 8px rgba(255,220,145,1))
                                    drop-shadow(0 0 16px rgba(255,168,55,0.9));
                            }
                        }

                        /* The Intro starts at GET STARTED. Keep the route hidden until a card is clicked. */
                        body.intro-initial #marker-get-started-halo {
                            fill: rgba(255,190,76,0.38);
                            stroke: #FFE0A0;
                            stroke-width: 3;
                            filter: drop-shadow(0 0 12px rgba(255,174,55,0.85));
                        }
                        body.intro-initial #marker-get-started-core {
                            fill: #FFF4D5;
                            stroke: #FFE0A0;
                            filter:
                                drop-shadow(0 0 8px rgba(255,220,145,1))
                                drop-shadow(0 0 16px rgba(255,168,55,0.9));
                            animation: markerFlash 0.65s ease-out 1;
                            transform-box: fill-box;
                            transform-origin: center;
                        }
                        body.intro-initial #marker-get-started-label {
                            fill: #FFE0A0;
                            filter: drop-shadow(0 0 8px rgba(255,174,55,0.9));
                        }
                        body.intro-initial #pulse-get-started-1,
                        body.intro-initial #pulse-get-started-2,
                        body.intro-initial #pulse-get-started-3 {
                            animation: selectedMarkerPulse 3.2s ease-out infinite;
                        }
                        /* Match the staggered ring timing used after selecting a card. */
                        body.intro-initial #pulse-get-started-2 {
                            animation-delay: 0.8s !important;
                        }
                        body.intro-initial #pulse-get-started-3 {
                            animation-delay: 1.6s !important;
                        }

                        /* CONCEPT selection */
                        body.selected-concept #route-highlight-concept {
                            opacity: 0.92;
                        }
                        body.selected-concept #marker-concept-halo {
                            fill: rgba(255,190,76,0.38);
                            stroke: #FFE0A0;
                            stroke-width: 3;
                            filter: drop-shadow(0 0 12px rgba(255,174,55,0.85));
                        }
                        body.selected-concept #marker-concept-core {
                            fill: #FFF4D5;
                            stroke: #FFE0A0;
                            filter:
                                drop-shadow(0 0 8px rgba(255,220,145,1))
                                drop-shadow(0 0 16px rgba(255,168,55,0.9));
                            animation: markerFlash 0.65s ease-out 1;
                            transform-box: fill-box;
                            transform-origin: center;
                        }
                        body.selected-concept #marker-concept-label {
                            fill: #FFE0A0;
                            filter: drop-shadow(0 0 8px rgba(255,174,55,0.9));
                        }

                        /* BLUEPRINT selection */
                        body.selected-blueprint #route-highlight-blueprint {
                            opacity: 0.92;
                        }
                        body.selected-blueprint #marker-blueprint-halo {
                            fill: rgba(255,190,76,0.38);
                            stroke: #FFE0A0;
                            stroke-width: 3;
                            filter: drop-shadow(0 0 12px rgba(255,174,55,0.85));
                        }
                        body.selected-blueprint #marker-blueprint-core {
                            fill: #FFF4D5;
                            stroke: #FFE0A0;
                            filter:
                                drop-shadow(0 0 8px rgba(255,220,145,1))
                                drop-shadow(0 0 16px rgba(255,168,55,0.9));
                            animation: markerFlash 0.65s ease-out 1;
                            transform-box: fill-box;
                            transform-origin: center;
                        }
                        body.selected-blueprint #marker-blueprint-label {
                            fill: #FFE0A0;
                            filter: drop-shadow(0 0 8px rgba(255,174,55,0.9));
                        }

                        /* STORYTELLING STUDIO selection */
                        body.selected-studio #route-highlight-studio {
                            opacity: 0.92;
                        }
                        body.selected-final-story #route-highlight-final {
                            opacity: 0.92;
                        }
                        body.selected-studio #marker-studio-halo {
                            fill: rgba(255,190,76,0.38);
                            stroke: #FFE0A0;
                            stroke-width: 3;
                            filter: drop-shadow(0 0 12px rgba(255,174,55,0.85));
                        }
                        body.selected-studio #marker-studio-core {
                            fill: #FFF4D5;
                            stroke: #FFE0A0;
                            filter:
                                drop-shadow(0 0 8px rgba(255,220,145,1))
                                drop-shadow(0 0 16px rgba(255,168,55,0.9));
                            animation: markerFlash 0.65s ease-out 1;
                            transform-box: fill-box;
                            transform-origin: center;
                        }
                        body.selected-studio #marker-studio-label {
                            fill: #FFE0A0;
                            filter: drop-shadow(0 0 8px rgba(255,174,55,0.9));
                        }

                        body.finishing-story #route-highlight-final {
                            opacity: 0.92;
                        }

                        body.final-story-reached #marker-final-story-halo {
                            fill: rgba(255,190,76,0.38);
                            stroke: #FFE0A0;
                            stroke-width: 3;
                            filter: drop-shadow(0 0 12px rgba(255,174,55,0.85));
                        }
                        body.final-story-reached #marker-final-story-core {
                            fill: #FFF4D5;
                            stroke: #FFE0A0;
                            filter:
                                drop-shadow(0 0 8px rgba(255,220,145,1))
                                drop-shadow(0 0 16px rgba(255,168,55,0.9));
                            animation: markerFlash 0.65s ease-out 1;
                            transform-box: fill-box;
                            transform-origin: center;
                        }
                        body.final-story-reached #marker-final-story-label {
                            fill: #FFE0A0;
                            filter: drop-shadow(0 0 8px rgba(255,174,55,0.9));
                        }
                        body.final-story-reached #pulse-final-story-1,
                        body.final-story-reached #pulse-final-story-2,
                        body.final-story-reached #pulse-final-story-3 {
                            animation: selectedMarkerPulse 3.2s ease-out infinite;
                        }
                        body.final-story-reached #pulse-final-story-2 {
                            animation-delay: 0.8s !important;
                        }
                        body.final-story-reached #pulse-final-story-3 {
                            animation-delay: 1.6s !important;
                        }

                        /* Three staggered light rings for the selected destination. */
                        body.selected-concept #pulse-concept-1,
                        body.selected-concept #pulse-concept-2,
                        body.selected-concept #pulse-concept-3,
                        body.selected-blueprint #pulse-blueprint-1,
                        body.selected-blueprint #pulse-blueprint-2,
                        body.selected-blueprint #pulse-blueprint-3,
                        body.selected-studio #pulse-studio-1,
                        body.selected-studio #pulse-studio-2,
                        body.selected-studio #pulse-studio-3,
                        body.selected-final-story #pulse-final-story-1,
                        body.selected-final-story #pulse-final-story-2,
                        body.selected-final-story #pulse-final-story-3 {
                            animation: selectedMarkerPulse 3.2s ease-out infinite;
                        }

#pulse-concept-2, #pulse-blueprint-2, #pulse-studio-2, #pulse-final-story-2 {
                            animation-delay: 0.8s !important;
                        }

                        #pulse-concept-3, #pulse-blueprint-3, #pulse-studio-3, #pulse-final-story-3 {
                            animation-delay: 1.6s !important;
                        }

                        @media (prefers-reduced-motion: reduce) {
                            .route-highlight,
                            .route-reveal-mask,
                            .marker-pulse-interactive {
                                animation: none !important;
                            }
                            .route-reveal-mask {
                                stroke-dashoffset: 0;
                            }
                        }
                    
            """
            map_css += r"""
                .marker-halo, .marker, .map-label {
                    pointer-events: all !important;
                    cursor: pointer;
                }
                body.selected-final-story #marker-final-story-halo {
                    fill: rgba(255,190,76,0.38);
                    stroke: #FFE0A0;
                    stroke-width: 3;
                    filter: drop-shadow(0 0 12px rgba(255,174,55,0.85));
                }
                body.selected-final-story #marker-final-story-core {
                    fill: #FFF4D5;
                    stroke: #FFE0A0;
                    filter: drop-shadow(0 0 8px rgba(255,220,145,1))
                            drop-shadow(0 0 16px rgba(255,168,55,0.9));
                    animation: markerFlash 0.65s ease-out 1;
                    transform-box: fill-box;
                    transform-origin: center;
                }
                body.selected-final-story #marker-final-story-label {
                    fill: #FFE0A0;
                }

                /* ---------------------------------------------------------
                   LIVE CSS CANDLE FLAME
                   Its wrapper is placed in the map SVG viewBox so it follows
                   the exact same preserveAspectRatio crop as the candle art.
                   --------------------------------------------------------- */

                .candle-flame {
                    /*
                     * The flame lives inside the map SVG's viewBox through a
                     * foreignObject. Its position and dimensions therefore
                     * use the same preserveAspectRatio="xMidYMid slice"
                     * transform as the candle artwork, including in a wide
                     * normal browser window.
                     */
                    position: relative;
                    display: block;
                    width: 100%;
                    height: 100%;
                    overflow: visible;
                    pointer-events: none;
                    transform-origin: 50% 100%;
                    animation: candle-flame-drift 2.6s ease-in-out infinite;
                    filter:
                        drop-shadow(0 0 5px rgba(255, 153, 35, .9))
                        drop-shadow(0 0 13px rgba(255, 105, 10, .48));
                }

                .candle-flame__shape {
                    position: absolute;
                    left: 50%;
                    bottom: 0;
                    transform: translateX(-50%);
                    transform-origin: 50% 100%;
                    border-radius: 50% 50% 45% 45% / 72% 72% 28% 28%;
                    will-change: transform, border-radius, opacity;
                }

                .candle-flame__outer {
                    width: 100%;
                    height: 100%;
                    background:
                        radial-gradient(
                            ellipse at 50% 76%,
                            rgba(255, 247, 185, .98) 0%,
                            rgba(255, 194, 66, .98) 24%,
                            rgba(255, 112, 17, .96) 58%,
                            rgba(220, 54, 5, .82) 78%,
                            rgba(220, 54, 5, 0) 100%
                        );
                    animation: candle-flame-outer 1.35s ease-in-out infinite;
                }

                .candle-flame__middle {
                    width: 69%;
                    height: 78%;
                    background:
                        radial-gradient(
                            ellipse at 50% 78%,
                            #fff9d1 0%,
                            #ffe98a 35%,
                            #ffb52e 68%,
                            rgba(255, 133, 18, 0) 100%
                        );
                    animation: candle-flame-middle 1.05s ease-in-out infinite;
                }

                .candle-flame__inner {
                    width: 39%;
                    height: 57%;
                    background:
                        linear-gradient(
                            to top,
                            rgba(255, 255, 226, .98) 0%,
                            rgba(255, 249, 190, .98) 45%,
                            rgba(255, 220, 112, .9) 78%,
                            rgba(255, 190, 65, 0) 100%
                        );
                    filter: blur(.45px);
                    animation: candle-flame-inner .85s ease-in-out infinite;
                }

                .candle-flame__core {
                    position: absolute;
                    left: 50%;
                    bottom: 0;
                    width: 17%;
                    height: 31%;
                    transform: translateX(-50%);
                    border-radius: 50% 50% 42% 42%;
                    background: #fffde8;
                    filter: blur(1px);
                    box-shadow:
                        0 0 5px rgba(255, 255, 220, .95),
                        0 0 11px rgba(255, 221, 130, .72);
                }

                .candle-flame__glow {
                    position: absolute;
                    left: 50%;
                    bottom: -7%;
                    width: 190%;
                    height: 48%;
                    transform: translateX(-50%);
                    border-radius: 50%;
                    background: rgba(255, 143, 28, .22);
                    filter: blur(13px);
                    animation: candle-flame-glow 2.1s ease-in-out infinite;
                }

                @keyframes candle-flame-drift {
                    0%, 100% {
                        transform: rotate(-.7deg) scale(.99, 1);
                        filter: brightness(1);
                    }
                    30% {
                        transform: translateX(1px) rotate(.9deg) scale(1.01, 1.025);
                        filter: brightness(1.04);
                    }
                    62% {
                        transform: translateX(-1px) rotate(-1deg) scale(.985, .99);
                        filter: brightness(.99);
                    }
                    82% {
                        transform: rotate(.5deg) scale(1.005, 1.015);
                        filter: brightness(1.02);
                    }
                }

                @keyframes candle-flame-outer {
                    0%, 100% {
                        border-radius: 48% 52% 45% 45% / 70% 76% 24% 30%;
                        transform: translateX(-50%) skewX(-1.5deg) scaleX(.98) scaleY(.99);
                    }
                    50% {
                        border-radius: 52% 48% 45% 45% / 73% 72% 28% 27%;
                        transform: translateX(-50%) skewX(2deg) scaleX(1.015) scaleY(1.025);
                    }
                }

                @keyframes candle-flame-middle {
                    0%, 100% {
                        transform: translateX(-50%) skewX(1deg) scaleX(.985) scaleY(.99);
                    }
                    50% {
                        transform: translateX(-50%) skewX(-2deg) scaleX(1.02) scaleY(1.02);
                    }
                }

                @keyframes candle-flame-inner {
                    0%, 100% {
                        transform: translateX(-50%) scaleX(.97) scaleY(.985);
                        opacity: .94;
                    }
                    50% {
                        transform: translateX(-50%) scaleX(1.025) scaleY(1.02);
                        opacity: 1;
                    }
                }

                @keyframes candle-flame-glow {
                    0%, 100% {
                        opacity: .62;
                        transform: translateX(-50%) scale(.98);
                    }
                    50% {
                        opacity: .82;
                        transform: translateX(-50%) scale(1.035);
                    }
                }

                @media (prefers-reduced-motion: reduce) {
                    .candle-flame,
                    .candle-flame__shape,
                    .candle-flame__glow {
                        animation: none !important;
                    }
                }
            """

            map_svg = r"""
<svg
                        id="concept-map-svg"
                        class="concept-map-svg"
                        viewBox="0 0 1675 939"
                        preserveAspectRatio="xMidYMid slice"
                        aria-hidden="true"
                    >
                        <defs>
                            <mask id="route-mask-concept" maskUnits="userSpaceOnUse" x="0" y="0" width="1675" height="939">
                                <path id="route-reveal-concept" class="route-reveal-mask" pathLength="1000"
                                    d="M 462 581 C 442 578 424 563 423 542 C 422 521 434 499 449 479 C 466 457 488 437 507 415 C 522 398 535 378 546 360" />
                            </mask>
                            <mask id="route-mask-blueprint" maskUnits="userSpaceOnUse" x="0" y="0" width="1675" height="939">
                                <path id="route-reveal-blueprint" class="route-reveal-mask" pathLength="1000"
                                    d="M 462 581 C 442 578 424 563 423 542 C 422 521 434 499 449 479 C 466 457 488 437 507 415 C 522 398 535 378 546 360 C 577 374 601 390 625 390 C 648 390 665 370 687 361 C 708 352 729 355 750 365 C 774 376 800 381 820 380 C 830 380 832 380 834 380" />
                            </mask>
                            <mask id="route-mask-studio" maskUnits="userSpaceOnUse" x="0" y="0" width="1675" height="939">
                                <path id="route-reveal-studio" class="route-reveal-mask" pathLength="1000"
                                    d="M 462 581 C 442 578 424 563 423 542 C 422 521 434 499 449 479 C 466 457 488 437 507 415 C 522 398 535 378 546 360 C 577 374 601 390 625 390 C 648 390 665 370 687 361 C 708 352 729 355 750 365 C 774 376 800 381 820 380 C 830 380 832 380 834 380 C 850 366 865 345 886 331 C 908 317 933 309 956 310 C 972 311 979 327 970 345 C 962 363 954 378 967 392 C 989 412 1034 414 1085 405" />
                            </mask>
                            <mask id="route-mask-final" maskUnits="userSpaceOnUse" x="0" y="0" width="1675" height="939">
                                <path id="route-reveal-final" class="route-reveal-mask" pathLength="1000"
                                    d="M 462 581 C 442 578 424 563 423 542 C 422 521 434 499 449 479 C 466 457 488 437 507 415 C 522 398 535 378 546 360 C 577 374 601 390 625 390 C 648 390 665 370 687 361 C 708 352 729 355 750 365 C 774 376 800 381 820 380 C 830 380 832 380 834 380 C 850 366 865 345 886 331 C 908 317 933 309 956 310 C 972 311 979 327 970 345 C 962 363 954 378 967 392 C 989 412 1034 414 1085 405 C 1098 405 1138 414 1153 432 C 1163 451 1139 468 1105 479 C 1072 489 1040 487 1005 495 C 971 503 942 514 916 527 C 887 541 863 563 844 593" />
                            </mask>
                        </defs>

                        <path id="route-highlight-concept" class="route-highlight" mask="url(#route-mask-concept)"
                            d="M 462 581 C 442 578 424 563 423 542 C 422 521 434 499 449 479 C 466 457 488 437 507 415 C 522 398 535 378 546 360" />
                        <path id="route-highlight-blueprint" class="route-highlight" mask="url(#route-mask-blueprint)"
                            d="M 462 581 C 442 578 424 563 423 542 C 422 521 434 499 449 479 C 466 457 488 437 507 415 C 522 398 535 378 546 360 C 577 374 601 390 625 390 C 648 390 665 370 687 361 C 708 352 729 355 750 365 C 774 376 800 381 820 380 C 830 380 832 380 834 380" />
                        <path id="route-highlight-studio" class="route-highlight" mask="url(#route-mask-studio)"
                            d="M 462 581 C 442 578 424 563 423 542 C 422 521 434 499 449 479 C 466 457 488 437 507 415 C 522 398 535 378 546 360 C 577 374 601 390 625 390 C 648 390 665 370 687 361 C 708 352 729 355 750 365 C 774 376 800 381 820 380 C 830 380 832 380 834 380 C 850 366 865 345 886 331 C 908 317 933 309 956 310 C 972 311 979 327 970 345 C 962 363 954 378 967 392 C 989 412 1034 414 1085 405" />


                        <path id="route-highlight-final" class="route-highlight" mask="url(#route-mask-final)"
                            d="M 462 581 C 442 578 424 563 423 542 C 422 521 434 499 449 479 C 466 457 488 437 507 415 C 522 398 535 378 546 360 C 577 374 601 390 625 390 C 648 390 665 370 687 361 C 708 352 729 355 750 365 C 774 376 800 381 820 380 C 830 380 832 380 834 380 C 850 366 865 345 886 331 C 908 317 933 309 956 310 C 972 311 979 327 970 345 C 962 363 954 378 967 392 C 989 412 1034 414 1085 405 C 1098 405 1138 414 1153 432 C 1163 451 1139 468 1105 479 C 1072 489 1040 487 1005 495 C 971 503 942 514 916 527 C 887 541 863 563 844 593" />

                        <circle id="pulse-get-started-1" class="marker-pulse-interactive" cx="462" cy="581" r="9" />
                        <circle id="pulse-get-started-2" class="marker-pulse-interactive" cx="462" cy="581" r="9" />
                        <circle id="pulse-get-started-3" class="marker-pulse-interactive" cx="462" cy="581" r="9" />
                        <circle id="marker-get-started-halo" class="marker-halo" cx="462" cy="581" r="13" />
                        <circle id="marker-get-started-core" class="marker completed" cx="462" cy="581" r="7" />
                        <text id="marker-get-started-label" class="map-label" x="462" y="619">GET STARTED</text>

                        <circle id="pulse-concept-1" class="marker-pulse-interactive" cx="546" cy="360" r="9" />
                        <circle id="pulse-concept-2" class="marker-pulse-interactive" cx="546" cy="360" r="9" />
                        <circle id="pulse-concept-3" class="marker-pulse-interactive" cx="546" cy="360" r="9" />
                        <circle id="marker-concept-halo" class="marker-halo" cx="546" cy="360" r="15" />
                        <circle id="marker-concept-core" class="marker" cx="546" cy="360" r="7" />
                        <text id="marker-concept-label" class="map-label" x="546" y="332">CONCEPT</text>

                        <circle id="pulse-blueprint-1" class="marker-pulse-interactive" cx="834" cy="380" r="9" />
                        <circle id="pulse-blueprint-2" class="marker-pulse-interactive" cx="834" cy="380" r="9" />
                        <circle id="pulse-blueprint-3" class="marker-pulse-interactive" cx="834" cy="380" r="9" />
                        <circle id="marker-blueprint-halo" class="marker-halo" cx="834" cy="380" r="13" />
                        <circle id="marker-blueprint-core" class="marker" cx="834" cy="380" r="7" />
                        <text id="marker-blueprint-label" class="map-label" x="834" y="422">BLUEPRINT</text>

                        <circle id="pulse-studio-1" class="marker-pulse-interactive" cx="1085" cy="405" r="9" />
                        <circle id="pulse-studio-2" class="marker-pulse-interactive" cx="1085" cy="405" r="9" />
                        <circle id="pulse-studio-3" class="marker-pulse-interactive" cx="1085" cy="405" r="9" />
                        <circle id="marker-studio-halo" class="marker-halo" cx="1085" cy="405" r="13" />
                        <circle id="marker-studio-core" class="marker" cx="1085" cy="405" r="7" />
                        <text id="marker-studio-label" class="map-label" x="1085" y="375">STUDIO</text>

                        <circle id="pulse-final-story-1" class="marker-pulse-interactive" cx="844" cy="593" r="9" />
                        <circle id="pulse-final-story-2" class="marker-pulse-interactive" cx="844" cy="593" r="9" />
                        <circle id="pulse-final-story-3" class="marker-pulse-interactive" cx="844" cy="593" r="9" />
                        <circle id="marker-final-story-halo" class="marker-halo" cx="844" cy="593" r="13" />
                        <circle id="marker-final-story-core" class="marker" cx="844" cy="593" r="7" />
                        <text id="marker-final-story-label" class="map-label" x="844" y="559">FINAL STORY</text>
                    </svg>
            """
            # Keep the animated flame in the same SVG viewBox coordinate system
            # as the candle artwork. This prevents vertical drift when
            # background-size: cover / preserveAspectRatio: slice crops the map
            # in a wide, non-fullscreen browser window.
            candle_flame_svg = r"""
                    <foreignObject
                        id="concept-map-candle-flame"
                        x="249"
                        y="95"
                        width="42"
                        height="115"
                        overflow="visible"
                    >
                        <div xmlns="http://www.w3.org/1999/xhtml" class="candle-flame" aria-hidden="true">
                            <div class="candle-flame__glow"></div>
                            <div class="candle-flame__shape candle-flame__outer"></div>
                            <div class="candle-flame__shape candle-flame__middle"></div>
                            <div class="candle-flame__shape candle-flame__inner"></div>
                            <div class="candle-flame__core"></div>
                        </div>
                    </foreignObject>
            """
            map_svg = map_svg.replace("</svg>", candle_flame_svg + "\n</svg>", 1)
            stage_tiles = (
                ("get-started", "⚑", "GET STARTED"),
                ("concept", "✧", "CONCEPT"),
                ("blueprint", "⊙", "BLUEPRINT"),
                ("studio", "✒", "STUDIO"),
                ("final-story", "▤", "FINAL STORY"),
            )

            status_icon_svg = {
                "completed": (
                    '<span class="concept-process-status-check" '
                    'aria-hidden="true">✓</span>'
                ),
                "available": (
                    '<svg viewBox="0 0 12 12" aria-hidden="true" focusable="false">'
                    '<path d="M9.6 4.1A4.1 4.1 0 1 0 10 7" />'
                    '<path d="M9.6 1.5v2.8H6.8" /></svg>'
                ),
                "locked": (
                    '<svg viewBox="0 0 12 12" aria-hidden="true" focusable="false">'
                    '<path d="M3.3 5V3.7a2.7 2.7 0 0 1 5.4 0V5" />'
                    '<rect x="2.1" y="5" width="7.8" height="5.6" rx="1" />'
                    '</svg>'
                ),
            }

            tile_items = []
            for index, (stage_key, stage_icon, stage_label) in enumerate(stage_tiles):
                stage_status = intro_stage_states.get(stage_key, "locked")
                selected_class = (
                    " selected active" if stage_key == default_intro_stage else ""
                )
                status_icon = status_icon_svg.get(stage_status, "")
                status_label = stage_status.replace("-", " ")
                # Map stages use the shared tile variant: same gold edge
                # reflection, hover lift and press feedback as GOLD MOVING.
                stage_button_class = button_class(BUTTON_TILE)
                tile_selection_class = (
                    BUTTON_TILE_ACTIVE_CLASS
                    if stage_key == default_intro_stage
                    else BUTTON_TILE_INACTIVE_CLASS
                )
                tile_items.append(
                    f"""
                    <button type="button"
                        class="concept-process-card {stage_status}{selected_class} {stage_button_class} {tile_selection_class}"
                        data-step="{stage_key}"
                        data-status="{stage_status}"
                        data-selected="{'true' if stage_key == default_intro_stage else 'false'}"
                        aria-label="Open {stage_label.title()} information"
                        aria-pressed="{'true' if stage_key == default_intro_stage else 'false'}">
                        <span class="concept-process-icon">{stage_icon}</span>
                        <span class="concept-process-title">{stage_label}</span>
                        <span class="concept-process-status">
                            <span class="concept-process-status-icon" aria-hidden="true">{status_icon}</span>
                            <span class="concept-process-status-label">{status_label}</span>
                        </span>
                    </button>
                    """
                )
                if index < len(stage_tiles) - 1:
                    tile_items.append(
                        '<span class="concept-process-arrow" aria-hidden="true"><span class="concept-process-arrow-glyph">➜</span></span>'
                    )

            cards_html = (
                '<div class="concept-process-area">'
                '<div class="concept-process-steps" aria-label="Story stages">'
                + "".join(tile_items)
                + "</div></div>"
            )

            stage_information = (
                (
                    "get-started",
                    "Get Started",
                    "Begin your creative journey. Create a story project and start shaping your world.",
                ),
                (
                    "concept",
                    "Concept",
                    "Develop your story idea and discover its world through conversation.",
                ),
                (
                    "blueprint",
                    "Blueprint",
                    "Shape your ideas into a structured story plan, refine the details and approve the direction.",
                ),
                (
                    "studio",
                    "Studio",
                    "Bring the story to life with chapters, scenes, illustrations and creative editing tools.",
                ),
                (
                    "final-story",
                    "Final Story",
                    "Your finished story will be collected here, ready to revisit and share.",
                ),
            )

            status_labels = {
                "completed": "COMPLETED · YOU CAN RETURN TO THIS STAGE",
                "available": "AVAILABLE",
                "locked": "LOCKED · COMPLETE PREVIOUS STAGES FIRST",
            }

            intro_stage_info = {}
            for stage_key, stage_title, stage_description in stage_information:
                stage_status = intro_stage_states.get(stage_key, "locked")
                intro_stage_info[stage_key] = {
                    "title": stage_title,
                    "description": stage_description,
                    "statusClass": stage_status,
                    "status": status_labels[stage_status],
                }
            intro_stage_info_json = json.dumps(
                intro_stage_info,
                ensure_ascii=False,
            ).replace("</", "<\\/")
            default_intro_stage_json = json.dumps(default_intro_stage)

            # The map and its stage navigation must share one iframe lifecycle.
            # This prevents Streamlit from dropping the external st.html tile row
            # when returning from the Concept workspace to the intro map.
            map_css += r"""
                .concept-process-area {
                    position: fixed !important;
                    left: 50% !important;
                    bottom: calc(clamp(48px, 8vh, 88px) - 12px) !important;
                    transform: translateX(-50%) !important;
                    width: min(1160px, calc(100vw - 64px)) !important;
                    margin: 0 !important;
                    padding: 0 !important;
                    z-index: 20 !important;
                    pointer-events: none !important;
                }
                .concept-process-steps {
                    display: flex !important;
                    align-items: stretch !important;
                    gap: clamp(6px, .8vw, 12px) !important;
                    width: 100% !important;
                    pointer-events: auto !important;
                }
                .concept-process-arrow {
                    display: flex !important;
                    flex: 0 0 clamp(24px, 2.1vw, 30px) !important;
                    align-self: center !important;
                    height: clamp(24px, 2.1vw, 30px) !important;
                    align-items: center !important;
                    justify-content: center !important;
                    box-sizing: border-box !important;
                    border: 1px solid rgba(214,183,126,.68) !important;
                    border-radius: 50% !important;
                    background: rgba(8,11,17,.88) !important;
                    color: #D6B77E !important;
                    font: 700 clamp(16px, 1.45vw, 20px)/1 Arial, sans-serif !important;
                    opacity: 1 !important;
                    text-shadow: 0 0 7px rgba(229,201,143,.42) !important;
                    box-shadow: 0 2px 9px rgba(0,0,0,.42),
                                0 0 9px rgba(214,183,126,.16) !important;
                    pointer-events: none !important;
                    user-select: none !important;
                }
                /* A quiet travelling highlight guides the eye toward the next
                   available stage without competing with the selected tile. */
                @keyframes introArrowFlow {
                    0%, 2%, 13%, 100% {
                        color: #D6B77E;
                        border-color: rgba(214,183,126,.68);
                        background: rgba(8,11,17,.88);
                        text-shadow: 0 0 7px rgba(229,201,143,.42);
                        box-shadow: 0 2px 9px rgba(0,0,0,.42),
                                    0 0 9px rgba(214,183,126,.16);
                        filter: drop-shadow(0 0 0 rgba(255,214,130,0));
                        transform: scale(1);
                    }
                    5%, 9% {
                        color: #FFF4DC;
                        border-color: rgba(255,232,184,.94);
                        background: rgba(132,94,39,.91);
                        text-shadow: 0 0 4px rgba(255,248,225,.88),
                                     0 0 10px rgba(255,218,139,.82),
                                     0 0 18px rgba(255,181,63,.68);
                        box-shadow: 0 2px 10px rgba(0,0,0,.48),
                                    0 0 11px rgba(255,232,177,.78),
                                    0 0 23px rgba(255,185,65,.68),
                                    0 0 32px rgba(255,164,45,.34),
                                    inset 0 0 8px rgba(255,246,218,.34);
                        filter: drop-shadow(0 0 5px rgba(255,224,153,.78));
                        transform: scale(1.08);
                    }
                }
                .concept-process-arrow-glyph {
                    display: inline-block;
                    line-height: 1;
                    color: inherit;
                    text-shadow: inherit;
                    transform: scale(1);
                }
                @keyframes introArrowGlyphGlow {
                    0%, 2%, 13%, 100% {
                        color: #D6B77E;
                        text-shadow: 0 0 3px rgba(229,201,143,.55);
                        filter: brightness(1);
                        transform: scale(1);
                    }
                    5%, 9% {
                        color: #FFF4DC;
                        text-shadow: 0 0 2px rgba(255,250,235,.9),
                                     0 0 6px rgba(255,241,201,.88),
                                     0 0 11px rgba(255,218,139,.78),
                                     0 0 17px rgba(255,177,54,.68);
                        filter: brightness(1.35) drop-shadow(0 0 3px rgba(255,236,190,.82));
                        transform: scale(1.13);
                    }
                }
                .concept-process-arrow.is-flowing {
                    animation: introArrowFlow 5.6s linear infinite !important;
                    animation-delay: var(--arrow-flow-delay, 0s) !important;
                    will-change: color, background, border-color, box-shadow, filter, transform;
                }
                .concept-process-arrow.is-flowing .concept-process-arrow-glyph {
                    animation: introArrowGlyphGlow 5.6s linear infinite !important;
                    animation-delay: var(--arrow-flow-delay, 0s) !important;
                    will-change: color, text-shadow, filter, transform;
                }
                @media (prefers-reduced-motion: reduce) {
                    .concept-process-arrow.is-flowing {
                        animation: none !important;
                    }
                }
                /* Tile surface and active/inactive interaction states are
                   supplied by BUTTON_TILE in buttons.py. */
            """

            map_button_targets = [
                {
                    "selector": ".concept-process-card",
                    "variant": BUTTON_TILE,
                    "moving_light": True,
                },
            ]
            map_button_targets_json = escape(
                json.dumps(map_button_targets, ensure_ascii=True),
                quote=True,
            )

            # Scope the shared runtime to this iframe. Its stylesheet and
            # controls remain the same; only its document/window target changes.
            map_button_runtime = BUTTON_RUNTIME_JS.replace(
                "const parentWindow = window.parent;",
                "const parentWindow = window;",
                1,
            ).replace(
                "const parentDocument = parentWindow.document;",
                "const parentDocument = document;",
                1,
            )
            if map_button_runtime == BUTTON_RUNTIME_JS:
                raise RuntimeError("Could not scope the global button runtime to the map iframe.")

            map_button_css = r"""
/* Map-specific geometry only. The reusable card surface and interaction
   states come from BUTTON_TILE in buttons.py. */
button.concept-process-card.fable-button--tile {
    display: flex !important;
    flex: 1 1 0 !important;
    width: auto !important;
    min-width: 0 !important;
    height: 76px !important;
    min-height: 76px !important;
    max-height: 76px !important;
    padding: 8px 7px 7px !important;
    flex-direction: column !important;
    align-items: center !important;
    justify-content: center !important;
    gap: 4px !important;
    overflow: hidden !important;
    font-family: Georgia, serif !important;
    text-align: center !important;
    white-space: normal !important;
}

button.concept-process-card.fable-button--tile > span {
    position: relative !important;
    z-index: 2 !important;
    -webkit-text-fill-color: currentColor !important;
}

button.concept-process-card.fable-button--tile .concept-process-icon {
    color: #D6B77E;
    font-size: 20px;
    line-height: 1;
    text-shadow: 0 0 10px rgba(214,183,126,.18);
}

button.concept-process-card.fable-button--tile .concept-process-title {
    color: #F1E6D2;
    font-family: Georgia, serif !important;
    font-size: clamp(10px, .95vw, 13px) !important;
    font-weight: 500 !important;
    line-height: 1.15 !important;
    letter-spacing: .4px !important;
    text-align: center;
    white-space: nowrap;
}

button.concept-process-card.fable-button--tile .concept-process-status {
    display: flex !important;
    align-items: center !important;
    justify-content: center !important;
    align-self: stretch !important;
    width: 100% !important;
    min-width: 0 !important;
    gap: 5px !important;
    margin-inline: auto !important;
    color: #D6B77E;
    font: 700 7px/1 Arial, sans-serif;
    letter-spacing: 1px;
    text-align: center !important;
    text-transform: uppercase;
    white-space: nowrap;
}

button.concept-process-card.fable-button--tile .concept-process-status-icon {
    display: inline-flex !important;
    position: relative !important;
    align-items: center !important;
    justify-content: center !important;
    flex: 0 0 9px !important;
    width: 9px !important;
    height: 9px !important;
    margin: 0 !important;
    line-height: 0 !important;
}

/* Use the same Arial checkmark glyph as Blueprint's ACCEPTED status. */
button.concept-process-card.fable-button--tile .concept-process-status-check {
    display: inline-flex !important;
    align-items: center !important;
    justify-content: center !important;
    flex: 0 0 9px !important;
    width: 9px !important;
    height: 9px !important;
    margin: 0 !important;
    color: #59B96D !important;
    font: 700 10px/1 Arial, sans-serif !important;
    line-height: 1 !important;
    text-shadow: none !important;
}

/* The map's route SVG is viewport-fixed globally. Explicitly reset that
   positioning for these inline status symbols so they sit beside the label. */
button.concept-process-card.fable-button--tile .concept-process-status-icon svg {
    display: block !important;
    position: static !important;
    inset: auto !important;
    top: auto !important;
    right: auto !important;
    bottom: auto !important;
    left: auto !important;
    flex: 0 0 9px !important;
    width: 9px !important;
    height: 9px !important;
    overflow: visible !important;
    fill: none !important;
    stroke: currentColor !important;
    stroke-width: 1.45 !important;
    stroke-linecap: round !important;
    stroke-linejoin: round !important;
    pointer-events: none !important;
}

/* Status labels stay neutral; only their accompanying icons carry state color. */
button.concept-process-card.fable-button--tile.completed .concept-process-status,
button.concept-process-card.fable-button--tile.available .concept-process-status {
    color: #D6B77E !important;
    text-shadow: 0 0 7px rgba(229,201,143,.16) !important;
}

button.concept-process-card.fable-button--tile.completed .concept-process-status-icon {
    color: #59B96D !important;
    text-shadow: none !important;
}

button.concept-process-card.fable-button--tile.available .concept-process-status-icon {
    color: #D6B77E !important;
    text-shadow: none !important;
}

button.concept-process-card.fable-button--tile.locked .concept-process-status {
    color: #9B958B !important;
    text-shadow: none !important;
}

button.concept-process-card.fable-button--tile.locked .concept-process-status-icon {
    color: #9B958B !important;
    text-shadow: none !important;
}

button.concept-process-card.fable-button--tile.locked .concept-process-icon,
button.concept-process-card.fable-button--tile.locked .concept-process-title {
    color: #9B958B !important;
    -webkit-text-fill-color: #9B958B !important;
    text-shadow: none !important;
}

@media (max-width: 800px) {
    button.concept-process-card.fable-button--tile {
        flex: 1 0 78px !important;
        height: 66px !important;
        min-height: 66px !important;
        max-height: 66px !important;
        padding: 5px 3px !important;
    }

    button.concept-process-card.fable-button--tile .concept-process-icon {
        font-size: 17px !important;
    }

    button.concept-process-card.fable-button--tile .concept-process-title {
        font-size: 9px !important;
        white-space: normal !important;
    }

    button.concept-process-card.fable-button--tile .concept-process-status {
        font-size: 6px !important;
        letter-spacing: .5px !important;
    }
}

/* Persistent Blueprint-style selection. This is driven by data-selected,
   not :hover or :focus, so the stronger frame remains after the pointer leaves. */
button.concept-process-card.fable-button--tile[data-selected="true"] {
    border: 1.5px solid #D6B77E !important;
    border-color: #D6B77E !important;
    box-shadow:
        inset 2px 0 #D6B77E,
        0 0 0 1px rgba(214,183,126,.20),
        0 0 12px rgba(214,183,126,.09) !important;
}

button.concept-process-card.fable-button--tile[data-selected="true"]:hover:not(:disabled) {
    border: 1.5px solid var(--fable-button-gold-border-hover) !important;
    box-shadow:
        inset 2px 0 #D6B77E,
        var(--fable-button-gold-hover-outer-glow) !important;
}

button.concept-process-card.fable-button--tile[data-selected="true"]:active:not(:disabled) {
    border: 1.5px solid #D6B77E !important;
    box-shadow: inset 2px 0 #D6B77E !important;
}

/* A selected tile often keeps keyboard/mouse focus after it is clicked.
   BUTTON_TILE has a generic focus rule that intentionally removes the
   hover/focus glow; that rule must not hide the persistent Blueprint-style
   selected frame or its left accent. Keep selection visible until another
   tile becomes selected, regardless of whether this tile still has focus. */
button.concept-process-card.fable-button--tile[data-selected="true"]:focus:not(:active):not(:hover),
button.concept-process-card.fable-button--tile[data-selected="true"]:focus-visible:not(:active):not(:hover) {
    outline: none !important;
    border: 1.5px solid #D6B77E !important;
    border-color: #D6B77E !important;
    box-shadow:
        inset 2px 0 #D6B77E,
        0 0 0 1px rgba(214,183,126,.20),
        0 0 12px rgba(214,183,126,.09) !important;
}
"""

            # Give every fresh return to the intro map a distinct iframe document.
            # Streamlit can otherwise reuse the previous iframe and retain its old
            # JavaScript selection (for example GET STARTED) and open panel state.
            intro_map_render_token = uuid4().hex
            map_document = (
                "<!DOCTYPE html><html><head><meta charset='utf-8'><style>"
                "html,body{width:100%;height:100%;margin:0;overflow:hidden;background:transparent;}"
                "svg{position:fixed;inset:0;display:block;width:100vw;height:100vh;overflow:visible;pointer-events:none;}"
                + map_css
                + BUTTON_STYLES
                + map_button_css
                + "</style></head><body class='intro-initial' data-intro-map-render='"
                + intro_map_render_token
                + "' data-button-targets='"
                + map_button_targets_json
                + "'>"
                + map_svg
                + cards_html
                + "<script>" + map_button_runtime + "</script>"
                + """
                    <script>
                    (() => {
                        const appWindow = window.parent;
                        const appDocument = appWindow.document;

                        const validStages = ["get-started", "concept", "blueprint", "studio", "final-story"];
                        const introStageInformation = __INTRO_STAGE_INFO_JSON__;

                        // Keep one opaque transition layer across every Streamlit
                        // rerun between OPEN CONCEPT and the finished workspace.
                        const conceptTransitionOverlayId = "fable-concept-intro-transition-overlay";
                        const conceptTransitionStyleId = "fable-concept-intro-transition-style";
                        const conceptTransitionClass = "fable-concept-intro-transition";

                        const ensureConceptTransitionStyle = () => {
                            let style = appDocument.getElementById(conceptTransitionStyleId);
                            if (!style) {
                                style = appDocument.createElement("style");
                                style.id = conceptTransitionStyleId;
                                appDocument.head.appendChild(style);
                            }

                            style.textContent = `
                                #${conceptTransitionOverlayId} {
                                    position:fixed !important;
                                    inset:0 !important;
                                    z-index:2147483647 !important;
                                    display:flex !important;
                                    align-items:center !important;
                                    justify-content:center !important;
                                    width:100vw !important;
                                    height:100vh !important;
                                    height:100dvh !important;
                                    box-sizing:border-box !important;
                                    background:#080b11 !important;
                                    opacity:1 !important;
                                    visibility:visible !important;
                                    pointer-events:all !important;
                                    isolation:isolate !important;
                                }
                                #${conceptTransitionOverlayId} .concept-transition-pill {
                                    display:flex;
                                    align-items:center;
                                    justify-content:center;
                                    gap:9px;
                                    box-sizing:border-box;
                                    width:max-content;
                                    max-width:calc(100vw - 32px);
                                    padding:8px 14px;
                                    border:1px solid rgba(214,183,126,.4);
                                    border-radius:999px;
                                    background:rgba(12,16,23,.96);
                                    box-shadow:0 4px 15px rgba(0,0,0,.2);
                                    color:#E0D6C4;
                                }
                                #${conceptTransitionOverlayId} .concept-transition-ring {
                                    box-sizing:content-box;
                                    flex:0 0 14px;
                                    width:14px;
                                    height:14px;
                                    border:2px solid rgba(214,183,126,.25);
                                    border-top-color:#D6B77E;
                                    border-right-color:#D6B77E;
                                    border-radius:50%;
                                    animation:fable-concept-transition-spin .8s linear infinite;
                                }
                                #${conceptTransitionOverlayId} .concept-transition-label {
                                    color:#F1E6D2;
                                    font:12px/18px Georgia,serif;
                                    white-space:nowrap;
                                }
                                @keyframes fable-concept-transition-spin {
                                    to { transform:rotate(360deg); }
                                }
                                body.${conceptTransitionClass} {
                                    overflow:hidden !important;
                                }
                                body.${conceptTransitionClass} .st-key-app_navigation,
                                body.${conceptTransitionClass} .st-key-app_fullscreen_control,
                                body.${conceptTransitionClass} .st-key-app_refresh_button,
                                body.${conceptTransitionClass} [data-testid="stSpinner"] {
                                    display:none !important;
                                }
                            `;
                        };

                        const beginConceptTransition = () => {
                            if (appDocument.getElementById(conceptTransitionOverlayId)) return;

                            ensureConceptTransitionStyle();
                            const overlay = appDocument.createElement("div");
                            overlay.id = conceptTransitionOverlayId;
                            overlay.setAttribute("role", "status");
                            overlay.setAttribute("aria-live", "polite");
                            overlay.innerHTML = `
                                <div class="concept-transition-pill">
                                    <span class="concept-transition-ring" aria-hidden="true"></span>
                                    <span class="concept-transition-label">Preparing your creative space..</span>
                                </div>
                            `;

                            appDocument.body.classList.add(conceptTransitionClass);
                            appDocument.body.appendChild(overlay);
                        };

                        const previousConceptTransitionHandler =
                            appDocument.__fableConceptIntroTransitionClickHandler;
                        if (previousConceptTransitionHandler) {
                            appDocument.removeEventListener(
                                "click",
                                previousConceptTransitionHandler,
                                true
                            );
                        }

                        const conceptTransitionClickHandler = (event) => {
                            const clicked = event.target?.closest?.(
                                '.st-key-concept_intro_action_concept [data-testid="stButton"] button'
                            );
                            if (!clicked || clicked.disabled) return;
                            beginConceptTransition();
                        };

                        appDocument.__fableConceptIntroTransitionClickHandler =
                            conceptTransitionClickHandler;
                        appDocument.addEventListener(
                            "click",
                            conceptTransitionClickHandler,
                            true
                        );

                        let attachedCardArea = null;
                        let openInfoStage = null;
                        let selectedIntroStage = __INTRO_DEFAULT_STAGE__;
                        // Remember an explicit close so DOM mutations (for example,
                        // mounting the active action button's animated border) do not
                        // automatically reopen the same stage panel.
                        let dismissedInfoStage = null;
                        let observedInfoPanel = null;
                        let infoPanelActionObserver = null;
                        let infoPanelCloseHandler = null;

                        const markerIds = {
                            "get-started": ["marker-get-started-halo", "marker-get-started-core", "marker-get-started-label"],
                            concept: ["marker-concept-halo", "marker-concept-core", "marker-concept-label"],
                            blueprint: ["marker-blueprint-halo", "marker-blueprint-core", "marker-blueprint-label"],
                            studio: ["marker-studio-halo", "marker-studio-core", "marker-studio-label"],
                            "final-story": ["marker-final-story-halo", "marker-final-story-core", "marker-final-story-label"]
                        };

                        // The route reveal and the continuous dash movement are
                        // sequenced through the browser's animation-finished promise.
                        // This starts the second phase on the first frame after the
                        // reveal ends, without a separate CSS delay or timer.
                        const routeDurations = {
                            concept: 1400,
                            blueprint: 2800,
                            studio: 3500,
                            "final-story": 4700
                        };
                        // Keep Blueprint's timing curve unchanged: it already feels right.
                        // Concept and Studio receive a firmer final approach so their
                        // last part does not appear to slow down before the destination.
                        const routeEasings = {
                            concept: "cubic-bezier(0.4, 0.14, 0.68, 0.58)",
                            blueprint: "cubic-bezier(0.4, 0.14, 0.68, 0.64)",
                            studio: "cubic-bezier(0.4, 0.14, 0.68, 0.54)",
                            "final-story": "cubic-bezier(0.4, 0.14, 0.68, 0.58)"
                        };
                        let routeRevealAnimation = null;
                        let routeTravelAnimation = null;
                        let routeSelectionToken = 0;

                        const positionInfoPanel = (stage, panel) => {
                            // Attach one of the panel's upper corners directly to
                            // the selected map marker. The panel then expands away
                            // from that point, rather than touching it with a side wall.
                            const markerId = markerIds[stage]?.[1] || markerIds[stage]?.[0];
                            const marker = markerId ? document.getElementById(markerId) : null;
                            if (!marker || !panel) return;

                            // Each new request supersedes pending animation frames
                            // from an earlier stage selection or DOM update.
                            const positionRequest = Number(panel.dataset.positionRequest || 0) + 1;
                            panel.dataset.positionRequest = String(positionRequest);

                            const frame = window.frameElement;
                            const frameRect = frame
                                ? frame.getBoundingClientRect()
                                : { left: 0, top: 0, width: appWindow.innerWidth, height: appWindow.innerHeight };
                            const markerRect = marker.getBoundingClientRect();
                            const childWidth = window.innerWidth || frameRect.width || 1;
                            const childHeight = window.innerHeight || frameRect.height || 1;
                            const scaleX = frameRect.width / childWidth;
                            const scaleY = frameRect.height / childHeight;

                            const anchorX = frameRect.left + (markerRect.left + markerRect.width / 2) * scaleX;
                            const anchorY = frameRect.top + (markerRect.top + markerRect.height / 2) * scaleY;

                            // The panel is display:block but temporarily invisible while
                            // measuring. It never flashes at the default top-left position.
                            appWindow.requestAnimationFrame(() => {
                                appWindow.requestAnimationFrame(() => {
                                    if (
                                        !panel.isConnected ||
                                        Number(panel.dataset.positionRequest) !== positionRequest
                                    ) {
                                        return;
                                    }

                                    const initialRect = panel.getBoundingClientRect();
                                    const viewportWidth = appWindow.innerWidth;
                                    const viewportHeight = appWindow.innerHeight;
                                    const isMobile = viewportWidth <= 800;
                                    const edge = isMobile ? 10 : 16;
                                    const preferredWidth = initialRect.width || Math.min(340, viewportWidth - edge * 2);

                                    const roomLeft = Math.max(0, anchorX - edge);
                                    const roomRight = Math.max(0, viewportWidth - edge - anchorX);
                                    const canOpenLeft = roomLeft >= preferredWidth;
                                    const canOpenRight = roomRight >= preferredWidth;

                                    // GET STARTED retains its existing bottom-right
                                    // anchor when there is enough room to the left.
                                    const opensFromBottomRight =
                                        ["get-started", "concept"].includes(stage) &&
                                        roomLeft >= Math.min(280, preferredWidth) &&
                                        anchorY >= 180;

                                    // BLUEPRINT, STUDIO and FINAL STORY are anchored
                                    // by their bottom-left corners and unfold upward.
                                    const opensFromBottomLeft =
                                        ["blueprint", "studio", "final-story"].includes(stage);
                                    const opensFromTopLeft = false;
                                    const opensUpward =
                                        opensFromBottomRight || opensFromBottomLeft;

                                    // Keep each map label on the side opposite to the
                                    // panel's opening direction: below the marker when
                                    // the panel expands upward, and above it when the
                                    // panel expands downward.
                                    const markerLabel = document.getElementById(
                                        `marker-${stage}-label`
                                    );
                                    const markerY = Number(marker.getAttribute("cy"));
                                    if (markerLabel && Number.isFinite(markerY)) {
                                        markerLabel.setAttribute(
                                            "y",
                                            String(markerY + (opensUpward ? 36 : -28))
                                        );
                                    }

                                    // Bottom-left anchored stages grow to the right of
                                    // their marker so the requested corner stays attached.
                                    let opensRight;
                                    if (opensFromBottomLeft || opensFromTopLeft) {
                                        opensRight = true;
                                    } else if (opensFromBottomRight) {
                                        opensRight = false;
                                    } else if (canOpenRight && canOpenLeft) {
                                        opensRight = roomRight >= roomLeft;
                                    } else if (canOpenRight) {
                                        opensRight = true;
                                    } else if (canOpenLeft) {
                                        opensRight = false;
                                    } else {
                                        opensRight = roomRight >= roomLeft;
                                    }

                                    const availableWidth = opensRight ? roomRight : roomLeft;
                                    const panelWidth = Math.max(
                                        Math.min(220, viewportWidth - edge * 2),
                                        Math.min(preferredWidth, availableWidth)
                                    );
                                    panel.style.setProperty("width", `${panelWidth}px`, "important");
                                    panel.style.setProperty("max-width", `${panelWidth}px`, "important");

                                    // Downward-opening panels must stay clear of the
                                    // bottom navigation. Upward-opening panels reserve
                                    // the available space above their marker.
                                    const rowHeight = isMobile ? 66 : 76;
                                    const rowBottom = isMobile
                                        ? 29
                                        : Math.max(48, Math.min(88, viewportHeight * 0.08)) - 12;
                                    const bottomClearance = rowBottom + rowHeight + 18;
                                    const maxAvailableHeight = opensUpward
                                        ? Math.max(120, anchorY - edge)
                                        : Math.max(120, viewportHeight - bottomClearance - anchorY - edge);
                                    const maxPanelHeight = Math.min(
                                        440,
                                        viewportHeight * 0.58,
                                        maxAvailableHeight
                                    );
                                    panel.style.setProperty("max-height", `${maxPanelHeight}px`, "important");

                                    const measuredRect = panel.getBoundingClientRect();
                                    const panelHeight = measuredRect.height || Math.min(260, maxPanelHeight);
                                    const left = opensRight
                                        ? anchorX
                                        : anchorX - panelWidth;
                                    const top = opensUpward
                                        ? anchorY - panelHeight
                                        : Math.max(edge, Math.min(anchorY, viewportHeight - edge - panelHeight));

                                    panel.style.setProperty("left", `${left}px`, "important");
                                    panel.style.setProperty("top", `${top}px`, "important");
                                    panel.style.setProperty("right", "auto", "important");
                                    panel.style.setProperty("bottom", "auto", "important");
                                    panel.style.setProperty("transform", "none", "important");

                                    // The marker is the animation origin:
                                    // - Get Started / Concept: bottom-right
                                    // - Blueprint / Studio / Final Story: bottom-left
                                    // Other stages retain their existing upper-corner origin.
                                    const originX = opensRight ? 0 : panelWidth;
                                    const originY = opensUpward ? panelHeight : 0;
                                    panel.style.setProperty(
                                        "transform-origin",
                                        `${originX}px ${originY}px`,
                                        "important"
                                    );

                                    // Reveal the translucent panel diagonally from the
                                    // marker-connected upper corner.
                                    if (panel.dataset.lastAnimatedStage !== stage) {
                                        if (typeof panel.animate === "function") {
                                            const revealRadius = Math.ceil(Math.hypot(panelWidth, panelHeight));
                                            const origin = `${originX}px ${originY}px`;
                                            panel.animate(
                                                [
                                                    { opacity: 0, clipPath: `circle(0px at ${origin})` },
                                                    { opacity: 1, clipPath: `circle(${revealRadius}px at ${origin})` }
                                                ],
                                                {
                                                    duration: 340,
                                                    easing: "cubic-bezier(.2,.75,.25,1)",
                                                    fill: "both"
                                                }
                                            );
                                        }
                                        panel.dataset.lastAnimatedStage = stage;
                                    }

                                    panel.classList.remove("is-positioning");
                                });
                            });
                        };

                        const ensureStageInfoShell = (panel) => {
                            let shell = panel.querySelector(".concept-stage-info-runtime");
                            if (shell) {
                                return shell;
                            }

                            // Streamlit can retain the outer keyed panel while replacing
                            // its st.html child after returning from the Concept workspace.
                            // Create one stable description node directly in the panel DOM
                            // so the selected stage never depends on a stale HTML widget.
                            panel.querySelectorAll(".concept-stage-info-shell").forEach((node) => {
                                node.remove();
                            });

                            shell = appDocument.createElement("div");
                            shell.className = "concept-stage-info-shell concept-stage-info-runtime";

                            const closeButton = appDocument.createElement("button");
                            closeButton.type = "button";
                            closeButton.className = "concept-info-close";
                            closeButton.setAttribute("aria-label", "Close stage information");
                            closeButton.textContent = "×";

                            const content = appDocument.createElement("section");
                            content.className = "concept-stage-info-content is-active";

                            const eyebrow = appDocument.createElement("div");
                            eyebrow.className = "concept-info-eyebrow";
                            eyebrow.textContent = "FORGE A FABLE";

                            const title = appDocument.createElement("h3");
                            title.className = "concept-info-title";

                            const description = appDocument.createElement("p");
                            description.className = "concept-info-description";

                            const status = appDocument.createElement("div");
                            status.className = "concept-info-status";

                            content.append(eyebrow, title, description, status);
                            shell.append(closeButton, content);

                            const panelContent = panel.querySelector(
                                ':scope > [data-testid="stVerticalBlock"]'
                            ) || panel;
                            panelContent.insertBefore(shell, panelContent.firstChild);
                            return shell;
                        };

                        const syncStageInfoVisibility = (stage, panel) => {
                            if (!panel) return;
                            const stageInfo = introStageInformation[stage];
                            if (!stageInfo) return;

                            const shell = ensureStageInfoShell(panel);
                            const content = shell.querySelector(".concept-stage-info-content");
                            if (!content) return;

                            const writeText = (selector, value) => {
                                const node = content.querySelector(selector);
                                if (node && node.textContent !== value) {
                                    node.textContent = value;
                                }
                            };

                            writeText(".concept-info-eyebrow", "FORGE A FABLE");
                            writeText(".concept-info-title", stageInfo.title);
                            writeText(".concept-info-description", stageInfo.description);
                            writeText(".concept-info-status", stageInfo.status);

                            const status = content.querySelector(".concept-info-status");
                            if (status) {
                                const statusClass = "concept-info-status " + stageInfo.statusClass;
                                if (status.className !== statusClass) {
                                    status.className = statusClass;
                                }
                            }

                            content.classList.add("is-active");
                            shell.dataset.stage = stage;
                            panel.dataset.activeStage = stage;
                        };

                        const syncStageActionVisibility = (stage) => {
                            ["get-started", "concept", "blueprint", "studio", "final-story"].forEach((key) => {
                                const actionKey = key.replace(/-/g, "_");
                                const action = appWindow.document.querySelector(
                                    ".st-key-concept_intro_action_" + actionKey
                                );
                                if (!action) return;
                                // A navigation button exists only for a stage that
                                // is already available/completed. Locked stages keep
                                // their information panel, but have no action control.
                                const hasAvailableAction = Boolean(
                                    action.querySelector('[data-testid="stButton"] button')
                                );
                                const isVisible = key === stage && hasAvailableAction;
                                action.classList.toggle("is-visible", isVisible);

                                // Keep the visibility state on the actual Streamlit
                                // container as well as its class. This avoids the
                                // first-click race when Streamlit inserts a widget
                                // after the map panel has already been opened.
                                const displayValue = isVisible ? "block" : "none";
                                if (
                                    action.style.getPropertyValue("display") !== displayValue ||
                                    action.style.getPropertyPriority("display") !== "important"
                                ) {
                                    action.style.setProperty("display", displayValue, "important");
                                }
                            });
                        };

                        const scheduleStageActionSync = (stage, panel) => {
                            const apply = () => {
                                if (!panel?.isConnected || openInfoStage !== stage) return;
                                syncStageActionVisibility(stage);
                                positionInfoPanel(stage, panel);
                            };

                            // Apply immediately, then repeat after Streamlit has
                            // completed the current DOM/layout pass. The panel's
                            // observer below handles widgets inserted even later.
                            syncStageActionVisibility(stage);
                            appWindow.requestAnimationFrame(() => {
                                appWindow.requestAnimationFrame(apply);
                            });
                            appWindow.setTimeout(apply, 80);
                        };

                        const showStageInfo = (stage) => {
                            selectedIntroStage = stage;
                            dismissedInfoStage = null;
                            const panel = appWindow.document.querySelector(
                                ".st-key-concept_intro_info_panel"
                            );
                            if (!panel) return;

                            openInfoStage = stage;
                            if (!panel.classList.contains("is-open")) {
                                // Hide the panel until the marker-relative position
                                // has been calculated. Do not hide it again when the
                                // user switches stages while the panel is already open.
                                panel.classList.add("is-positioning");
                            }
                            panel.classList.add("is-open");
                            panel.setAttribute("aria-hidden", "false");

                            syncStageInfoVisibility(stage, panel);
                            scheduleStageActionSync(stage, panel);
                        };

                        const handleInfoPanelResize = () => {
                            if (!openInfoStage) return;
                            const panel = appWindow.document.querySelector(
                                ".st-key-concept_intro_info_panel"
                            );
                            if (panel?.classList.contains("is-open")) {
                                positionInfoPanel(openInfoStage, panel);
                            }
                        };

                        if (appWindow.__fableIntroInfoPanelResizeHandler) {
                            appWindow.removeEventListener(
                                "resize",
                                appWindow.__fableIntroInfoPanelResizeHandler
                            );
                        }
                        appWindow.__fableIntroInfoPanelResizeHandler = handleInfoPanelResize;
                        appWindow.addEventListener("resize", handleInfoPanelResize);

                        const updateSelection = (stage, cardArea) => {
                            if (!validStages.includes(stage) || !cardArea) {
                                return;
                            }

                            selectedIntroStage = stage;

                            const selectedCard = cardArea.querySelector(
                                '.concept-process-card[data-step="' + stage + '"]'
                            );
                            if (!selectedCard) return;

                            showStageInfo(stage);
                            cardArea.querySelectorAll(".concept-process-card").forEach((card) => {
                                const isSelected = card.dataset.step === stage;
                                card.classList.toggle("selected", isSelected);
                                card.classList.toggle("active", isSelected);
                                card.classList.toggle("fable-button--tile-active", isSelected);
                                card.classList.toggle("fable-button--tile-inactive", !isSelected);
                                card.setAttribute("data-selected", isSelected ? "true" : "false");
                                card.setAttribute("aria-pressed", isSelected ? "true" : "false");
                            });

                            // GET STARTED is the route origin. Every other stage,
                            // including locked stages, should still reveal and animate
                            // its route to the selected destination.
                            if (stage === "get-started") {
                                ++routeSelectionToken;
                                if (routeRevealAnimation) {
                                    routeRevealAnimation.cancel();
                                    routeRevealAnimation = null;
                                }
                                if (routeTravelAnimation) {
                                    routeTravelAnimation.cancel();
                                    routeTravelAnimation = null;
                                }
                                document.querySelectorAll(".route-reveal-mask").forEach((path) => {
                                    path.style.strokeDashoffset = "1000";
                                });
                                document.body.classList.remove(
                                    "intro-initial",
                                    "selected-concept",
                                    "selected-blueprint",
                                    "selected-studio",
                                    "selected-final-story",
                                    "route-flowing"
                                );
                                if (stage === "get-started") {
                                    document.body.classList.add("intro-initial");
                                } else {
                                    document.body.classList.add("selected-" + stage);
                                }
                                return;
                            }

                            // Stop the previous route sequence before starting another.
                            const selectionToken = ++routeSelectionToken;
                            if (routeRevealAnimation) {
                                routeRevealAnimation.cancel();
                                routeRevealAnimation = null;
                            }
                            if (routeTravelAnimation) {
                                routeTravelAnimation.cancel();
                                routeTravelAnimation = null;
                            }

                            // Reset every reveal mask so changing cards always starts from GET STARTED.
                            document.querySelectorAll(".route-reveal-mask").forEach((path) => {
                                path.style.strokeDashoffset = "1000";
                            });

                            document.body.classList.remove(
                                "intro-initial",
                                "selected-concept",
                                "selected-blueprint",
                                "selected-studio",
                                "selected-final-story",
                                "route-flowing"
                            );
                            void document.body.offsetWidth;
                            document.body.classList.add("selected-" + stage);

                            // Final Story uses the final route segment's SVG key,
                            // while its stage key remains "final-story" in the UI.
                            const routeKey = stage === "final-story" ? "final" : stage;
                            const revealPath = document.getElementById("route-reveal-" + routeKey);
                            const highlightPath = document.getElementById("route-highlight-" + routeKey);

                            if (revealPath && highlightPath) {
                                routeRevealAnimation = revealPath.animate(
                                    [
                                        { strokeDashoffset: "1000" },
                                        { strokeDashoffset: "0" }
                                    ],
                                    {
                                        duration: routeDurations[stage],
                                        easing: routeEasings[stage],
                                        fill: "forwards"
                                    }
                                );

                                routeRevealAnimation.onfinish = () => {
                                    if (selectionToken !== routeSelectionToken) return;
                                    routeTravelAnimation = highlightPath.animate(
                                        [
                                            { strokeDashoffset: "0" },
                                            { strokeDashoffset: "-78" }
                                        ],
                                        {
                                            duration: 1800,
                                            iterations: Infinity,
                                            easing: "linear"
                                        }
                                    );
                                };
                            }
                        };

                        // The stage cards live beside the map markers in this
                        // iframe, so their DOM and click handlers share one lifecycle.
                        // Rebind only when Streamlit recreates the map iframe.
                        const syncArrowFlow = (cardArea) => {
                            const cards = Array.from(
                                cardArea.querySelectorAll(".concept-process-card")
                            );
                            const arrows = Array.from(
                                cardArea.querySelectorAll(".concept-process-arrow")
                            );
                            const availableIndex = cards.findIndex(
                                (card) => card.dataset.status === "available"
                            );
                            const reducedMotion = appWindow.matchMedia(
                                "(prefers-reduced-motion: reduce)"
                            ).matches;

                            arrows.forEach((arrow, index) => {
                                const shouldFlow = !reducedMotion &&
                                    availableIndex > 0 && index < availableIndex;
                                arrow.classList.toggle("is-flowing", shouldFlow);
                                if (shouldFlow) {
                                    arrow.style.setProperty(
                                        "--arrow-flow-delay",
                                        `${index * 0.38}s`
                                    );
                                } else {
                                    arrow.style.removeProperty("--arrow-flow-delay");
                                }
                            });
                        };

                        const attachCardClickHandler = () => {
                            const cardArea = document.querySelector(
                                ".concept-process-area"
                            );

                            if (!cardArea) return false;
                            attachedCardArea = cardArea;
                            syncArrowFlow(cardArea);

                            const cards = cardArea.querySelectorAll(
                                ".concept-process-card"
                            );
                            if (!cards.length) return false;

                            cards.forEach((card) => {
                                if (
                                    card.__fableIntroCardClickHandler &&
                                    card.__fableIntroCardClickArea === cardArea
                                ) {
                                    return;
                                }

                                if (card.__fableIntroCardClickHandler) {
                                    card.removeEventListener(
                                        "click",
                                        card.__fableIntroCardClickHandler,
                                        true
                                    );
                                }

                                const cardClickHandler = (event) => {
                                    const clickedCard = event.currentTarget;
                                    if (!clickedCard || !cardArea.contains(clickedCard)) return;
                                    event.preventDefault();
                                    updateSelection(clickedCard.dataset.step, cardArea);
                                };

                                card.__fableIntroCardClickHandler = cardClickHandler;
                                card.__fableIntroCardClickArea = cardArea;
                                // Capture on the button itself so clicks on its
                                // nested icon/title/status are handled consistently.
                                card.addEventListener("click", cardClickHandler, true);
                            });

                            if (
                                cardArea.dataset.fableIntroDefaultSelection !== selectedIntroStage
                            ) {
                                cardArea.dataset.fableIntroDefaultSelection = selectedIntroStage;
                                updateSelection(selectedIntroStage, cardArea);
                            } else {
                                // The map iframe can attach before Streamlit has
                                // finished rendering the panel's action containers.
                                // Reapply the selected stage whenever those later
                                // DOM nodes arrive so the default Concept button is
                                // visible on the first opening, not only after a click.
                                const panel = appWindow.document.querySelector(
                                    ".st-key-concept_intro_info_panel"
                                );
                                if (panel) {
                                    if (openInfoStage !== selectedIntroStage) {
                                        if (dismissedInfoStage !== selectedIntroStage) {
                                            showStageInfo(selectedIntroStage);
                                        }
                                    } else {
                                        // The shell can survive while Streamlit
                                        // replaces its children. Restore both the
                                        // selected description and its action.
                                        syncStageInfoVisibility(selectedIntroStage, panel);
                                        syncStageActionVisibility(selectedIntroStage);
                                        if (panel.classList.contains("is-open")) {
                                            positionInfoPanel(selectedIntroStage, panel);
                                        }
                                    }
                                }
                            }

                            Object.entries(markerIds).forEach(([stage, ids]) => {
                                ids.forEach((id) => {
                                    const marker = document.getElementById(id);
                                    if (!marker || marker.dataset.fableIntroClickBound === "true") return;

                                    marker.dataset.fableIntroClickBound = "true";
                                    marker.style.pointerEvents = "all";
                                    marker.style.cursor = "pointer";
                                    marker.addEventListener("click", (event) => {
                                        event.stopPropagation();
                                        const targetCard = document.querySelector(
                                            '.concept-process-card[data-step="' + stage + '"]'
                                        );
                                        if (targetCard) targetCard.click();
                                    });
                                });
                            });

                            const panel = appWindow.document.querySelector(
                                ".st-key-concept_intro_info_panel"
                            );
                            if (panel) {
                                // The map iframe can be recreated when returning
                                // from the Concept workspace while Streamlit keeps
                                // the outer panel container alive. Dataset flags on
                                // that container would then incorrectly claim that
                                // observers from the previous iframe are still bound.
                                // Store the real observer/handler on the panel node,
                                // disconnect the previous iframe's instances, and
                                // bind fresh callbacks to the current map lifecycle.
                                if (panel !== observedInfoPanel) {
                                    if (infoPanelActionObserver) {
                                        infoPanelActionObserver.disconnect();
                                        infoPanelActionObserver = null;
                                    }
                                    if (observedInfoPanel && infoPanelCloseHandler) {
                                        observedInfoPanel.removeEventListener(
                                            "click",
                                            infoPanelCloseHandler
                                        );
                                    }

                                    const previousActionObserver =
                                        panel.__fableIntroActionVisibilityObserver;
                                    if (previousActionObserver &&
                                        typeof previousActionObserver.disconnect === "function") {
                                        previousActionObserver.disconnect();
                                    }

                                    const previousCloseHandler =
                                        panel.__fableIntroCloseHandler;
                                    if (previousCloseHandler) {
                                        panel.removeEventListener(
                                            "click",
                                            previousCloseHandler
                                        );
                                    }

                                    observedInfoPanel = panel;
                                    infoPanelActionObserver = new appWindow.MutationObserver(() => {
                                        if (!openInfoStage || !panel.isConnected) return;
                                        // Reapply the active description and action
                                        // whenever Streamlit replaces the panel's
                                        // inner HTML or mounts a button after it.
                                        syncStageInfoVisibility(openInfoStage, panel);
                                        syncStageActionVisibility(openInfoStage);
                                        if (panel.classList.contains("is-open")) {
                                            positionInfoPanel(openInfoStage, panel);
                                        }
                                    });
                                    panel.__fableIntroActionVisibilityObserver =
                                        infoPanelActionObserver;
                                    infoPanelActionObserver.observe(panel, {
                                        childList: true,
                                        subtree: true
                                    });

                                    infoPanelCloseHandler = (event) => {
                                        const closeButton = event.target?.closest?.(
                                            ".concept-info-close"
                                        );
                                        if (!closeButton || !panel.contains(closeButton)) return;
                                        panel.classList.remove("is-open", "is-positioning");
                                        panel.setAttribute("aria-hidden", "true");
                                        delete panel.dataset.lastAnimatedStage;
                                        dismissedInfoStage = openInfoStage || selectedIntroStage;
                                        openInfoStage = null;
                                    };
                                    panel.__fableIntroCloseHandler = infoPanelCloseHandler;
                                    panel.addEventListener("click", infoPanelCloseHandler);
                                }

                                if (openInfoStage) {
                                    syncStageInfoVisibility(openInfoStage, panel);
                                    syncStageActionVisibility(openInfoStage);
                                    if (panel.classList.contains("is-open")) {
                                        positionInfoPanel(openInfoStage, panel);
                                    }
                                }
                            }

                            return true;
                        };

                        // Only the current map iframe may observe the main app
                        // document. Disconnect the previous iframe's observer and
                        // retry timer before binding this map instance; otherwise a
                        // stale callback can keep applying the previous panel stage
                        // after the user returns from the Concept workspace.
                        if (appWindow.__fableIntroCardAreaObserver) {
                            appWindow.__fableIntroCardAreaObserver.disconnect();
                            appWindow.__fableIntroCardAreaObserver = null;
                        }
                        if (appWindow.__fableIntroCardAreaRetryInterval) {
                            appWindow.clearInterval(
                                appWindow.__fableIntroCardAreaRetryInterval
                            );
                            appWindow.__fableIntroCardAreaRetryInterval = null;
                        }

                        // The map iframe is rendered before the cards. Watch the
                        // main app document and attach as soon as the cards exist.
                        const observer = new appWindow.MutationObserver(() => {
                            attachCardClickHandler();
                        });
                        appWindow.__fableIntroCardAreaObserver = observer;
                        observer.observe(appWindow.document.documentElement, {
                            childList: true,
                            subtree: true
                        });

                        let attempts = 0;
                        const retry = appWindow.setInterval(() => {
                            attempts += 1;
                            if (attachCardClickHandler() || attempts >= 100) {
                                appWindow.clearInterval(retry);
                                if (appWindow.__fableIntroCardAreaRetryInterval === retry) {
                                    appWindow.__fableIntroCardAreaRetryInterval = null;
                                }
                            }
                        }, 50);
                        appWindow.__fableIntroCardAreaRetryInterval = retry;

                        attachCardClickHandler();
                    })();
                    </script>
                </body></html>
                """
            ).replace("__INTRO_STAGE_INFO_JSON__", intro_stage_info_json, 1)
            map_document = map_document.replace(
                "__INTRO_DEFAULT_STAGE__",
                default_intro_stage_json,
                1,
            )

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
                        concept_action_label = (
                            "BACK TO CONCEPT  →"
                            if project_id is not None
                            else "START WITH A CONCEPT  →"
                        )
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
                        blueprint_action_label = (
                            "BACK TO BLUEPRINT  →"
                            if blueprint_action_state == "completed"
                            else "CONTINUE TO BLUEPRINT  →"
                        )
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
                        studio_action_label = (
                            "BACK TO STUDIO  →"
                            if studio_action_state == "completed"
                            else "CONTINUE TO STUDIO  →"
                        )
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
                        final_story_action_label = (
                            "BACK TO FINAL STORY  →"
                            if final_story_action_state == "completed"
                            else "CONTINUE TO FINAL STORY  →"
                        )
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
            components.html(
                r"""
                <script>
                (() => {
                  const appDocument = (() => {
                    try { return window.parent.document; }
                    catch (error) { return document; }
                  })();
                  const appWindow = appDocument.defaultView || window;
                  const styleId = "fable-blueprint-transition-style";
                  const overlayId = "fable-blueprint-transition-overlay";
                  const buttonSelector = (
                    ".st-key-concept_intro_info_panel " +
                    ".st-key-concept_intro_action_blueprint.is-visible " +
                    "[data-testid=\"stButton\"] button"
                  );
                  const handlerKey = "__fableIntroBlueprintTransitionClickHandler";

                  let transitionStyle = appDocument.getElementById(styleId);
                  if (!transitionStyle) {
                    transitionStyle = appDocument.createElement("style");
                    transitionStyle.id = styleId;
                    appDocument.head.appendChild(transitionStyle);
                  }
                  transitionStyle.textContent = `
                    #${overlayId} {
                      position: fixed;
                      inset: 0;
                      z-index: 1000002;
                      display: flex;
                      align-items: center;
                      justify-content: center;
                      box-sizing: border-box;
                      background: #080b11;
                      pointer-events: auto;
                    }
                    #${overlayId} .blueprint-transition-pill {
                      display: flex;
                      align-items: center;
                      justify-content: center;
                      gap: 9px;
                      box-sizing: border-box;
                      width: max-content;
                      max-width: calc(100vw - 32px);
                      padding: 8px 14px;
                      border: 1px solid rgba(214,183,126,.4);
                      border-radius: 999px;
                      background: rgba(12,16,23,.96);
                      box-shadow: 0 4px 15px rgba(0,0,0,.2);
                      color: #E0D6C4;
                    }
                    #${overlayId} .blueprint-transition-ring {
                      box-sizing: content-box;
                      flex: 0 0 14px;
                      width: 14px;
                      height: 14px;
                      border: 2px solid rgba(214,183,126,.25);
                      border-top-color: #D6B77E;
                      border-right-color: #D6B77E;
                      border-radius: 50%;
                      animation: fable-blueprint-transition-spin .8s linear infinite;
                    }
                    #${overlayId} .blueprint-transition-label {
                      color: #F1E6D2;
                      font: 12px/18px Georgia, serif;
                      white-space: nowrap;
                    }
                    @keyframes fable-blueprint-transition-spin {
                      to { transform: rotate(360deg); }
                    }
                    body.fable-blueprint-transition .st-key-app_nav_home,
                    body.fable-blueprint-transition .st-key-app_nav_back {
                      display: none !important;
                    }
                    body.fable-blueprint-transition [data-testid=\"stSpinner\"] {
                      display: none !important;
                    }
                    body.fable-blueprint-transition .st-key-app_fullscreen_control,
                    body.fable-blueprint-transition .st-key-app_refresh_button {
                      position: fixed !important;
                      z-index: 1000003 !important;
                    }
                  `;

                  const previousHandler = appDocument[handlerKey];
                  if (previousHandler) {
                    appDocument.removeEventListener("click", previousHandler, true);
                  }

                  const transitionClickHandler = (event) => {
                    const clicked = event.target?.closest?.(buttonSelector);
                    if (!clicked || clicked.disabled) return;
                    if (appDocument.getElementById(overlayId)) return;

                    const overlay = appDocument.createElement("div");
                    overlay.id = overlayId;
                    overlay.setAttribute("role", "status");
                    overlay.setAttribute("aria-live", "polite");
                    overlay.innerHTML = `
                      <div class="blueprint-transition-pill">
                        <span class="blueprint-transition-ring" aria-hidden="true"></span>
                        <span class="blueprint-transition-label">Generating your Story Blueprint...</span>
                      </div>
                    `;
                    appDocument.body.classList.add("fable-blueprint-transition");
                    appDocument.body.appendChild(overlay);
                  };

                  appDocument[handlerKey] = transitionClickHandler;
                  appDocument.addEventListener("click", transitionClickHandler, true);
                })();
                </script>
                """,
                width=1,
                height=1,
                scrolling=False,
            )

        if start_error:
            _signal_concept_render_ready()
        return

    # ========================================================
    # LOAD CONCEPT
    # ========================================================

    concept, messages = services["concept_service"].get_concept(
        project_id=project_id,
        user_id=user_id,
    )

    if concept is None:
        st.error("Concept could not be found.")
        _signal_concept_render_ready()
        return

    # ========================================================
    # AUTOMATICALLY START CONVERSATION
    # ========================================================

    if not messages:

        try:

            with fullscreen_loading_screen("Preparing your creative space.."):
                services["concept_service"].start_conversation(
                    project_id=project_id,
                    model=DEFAULT_MODEL,
                    user_id=user_id,
                )
            st.session_state["concept_coauthor_animate_latest"] = True
            st.session_state["concept_coauthor_startup_intro_pending"] = True

            st.rerun()

        except Exception as error:
            st.error(f"Could not start the conversation: {error}")
            _signal_concept_render_ready()
            return

    # ========================================================
    # BUILD TIMELINE DATA
    # ========================================================

    completed_sections = 0
    timeline_items = []

    for index, (section_name, label) in enumerate(
        CONCEPT_SECTIONS.items(),
        start=1,
    ):

        section = getattr(concept, section_name)

        if section.accepted:
            status_class = "accepted"
            status_label = "CONFIRMED"
            status_icon = "✓"
            progress_width = 100
            completed_sections += 1

        elif section.value:
            status_class = "review"
            status_label = "AWAITING CONFIRMATION"
            status_icon = "↻"
            progress_width = 50

        else:
            status_class = "empty"
            status_label = "NOT STARTED"
            status_icon = "＋"
            progress_width = 0

        timeline_items.append(
            f"""
            <div class="concept-section-row {status_class}">
                <span class="concept-section-number">{index:02d}</span>
                <span class="concept-section-name">{escape(label)}</span>
                <span class="concept-section-state">
                    <span class="concept-section-icon">{status_icon}</span>
                    {status_label}
                </span>
            </div>
            """
        )

    # The global workflow bar advances only when the user accepts a Concept
    # section. An AI-generated proposal waiting for confirmation does not count.

    # ========================================================
    # CUSTOM STYLING
    # ========================================================

    st.html("""
    <style>
    [data-testid="stAppViewContainer"] {
        background: #080b11;
    }

    [data-testid="stMainBlockContainer"],
    .block-container {
        max-width: none !important;
        width: 100% !important;
        padding: 0 !important;
        margin: 0 !important;
        overflow: hidden !important;
    }

    .st-key-concept_workspace {
        position: fixed !important;
        inset: 0 !important;
        width: 100vw !important;
        height: 100vh !important;
        max-height: 100vh !important;
        box-sizing: border-box !important;
        padding: 28px clamp(24px, 3vw, 48px) var(--fable-workspace-bottom-gap, 22px) !important;
        overflow: hidden !important;
        background: #080b11;
    }

        z-index: 1;
    }

    .st-key-concept_workspace > [data-testid="stVerticalBlock"] {
        display: flex !important;
        flex-direction: column !important;
        height: 100% !important;
        min-height: 0 !important;
        gap: 0 !important;
        overflow: hidden !important;
    }

    .st-key-concept_workspace_top {
        position: relative !important;
        z-index: 2;
        /* Reserve the progress footer and one shared gap before the panels. */
        flex: 0 0 calc(178px + var(--fable-workflow-content-gap, 16px)) !important;
        height: calc(178px + var(--fable-workflow-content-gap, 16px)) !important;
        max-height: calc(178px + var(--fable-workflow-content-gap, 16px)) !important;
        min-height: 0 !important;
        padding: 0 0 14px !important;
        box-sizing: border-box !important;
        background: #080b11;
        overflow: visible !important;
    }

    .st-key-concept_workspace_top > [data-testid="stVerticalBlock"] {
        gap: 0 !important;
        overflow: visible !important;
    }

    .st-key-concept_workspace_top [data-testid="stElementContainer"] {
        overflow: visible !important;
    }

    .st-key-concept_workspace_top .app-navigation-spacer {
        height: 40px !important;
    }

    .st-key-concept_workspace [data-testid="stHorizontalBlock"]:has(.st-key-concept_sidebar) {
        flex: 0 0 calc(100vh - 244px - var(--fable-workflow-content-gap, 16px)) !important;
        height: calc(100vh - 244px - var(--fable-workflow-content-gap, 16px)) !important;
        min-height: 0 !important;
        align-items: stretch !important;
        gap: 16px !important;
    }

    .st-key-concept_workspace [data-testid="stHorizontalBlock"]:has(.st-key-concept_sidebar) > [data-testid="column"] {
        min-height: 0 !important;
        height: 100% !important;
        display: flex !important;
        flex-direction: column !important;
        align-items: stretch !important;
    }

    .st-key-concept_sidebar,
    .st-key-concept_conversation {
        position: relative !important;
        flex: 0 0 calc(100vh - 244px - var(--fable-workflow-content-gap, 16px)) !important;
        height: calc(100vh - 244px - var(--fable-workflow-content-gap, 16px)) !important;
        min-height: 0 !important;
        box-sizing: border-box !important;
        border: 1px solid rgba(184,154,98,.28);
        border-radius: 13px;
        background: #0c1118;
        overflow: hidden !important;
    }

    .st-key-concept_sidebar::before,
    .st-key-concept_conversation::before {
        content: "";
        position: absolute;
        top: 0;
        left: 0;
        width: 12px;
        height: 12px;
        box-sizing: border-box;
        border-top: 2px solid rgba(214,183,126,.76);
        border-left: 2px solid rgba(214,183,126,.76);
        border-radius: 12px 0 0 0;
        pointer-events: none;
        z-index: 2;
    }

    .st-key-concept_sidebar::after,
    .st-key-concept_conversation::after {
        content: "";
        position: absolute;
        top: 0;
        right: 0;
        left: 0;
        height: 2px;
        background: linear-gradient(90deg,rgba(214,183,126,.76) 0%,rgba(214,183,126,.72) 24%,rgba(214,183,126,.5) 52%,rgba(214,183,126,.28) 78%,rgba(214,183,126,.1) 94%,transparent 100%);
        pointer-events: none;
        z-index: 2;
    }

    .st-key-concept_sidebar {
        position: relative !important;
        padding: 22px !important;
    }

    .st-key-concept_sidebar [data-testid="stElementContainer"]:has(.concept-sidebar-content) {
        display: flex !important;
        flex: 1 1 auto !important;
        min-height: 0 !important;
    }

    .st-key-concept_sidebar [data-testid="stHtml"] {
        width: 100% !important;
        height: 100% !important;
        min-height: 0 !important;
    }

    .concept-sidebar-content {
        display: flex;
        flex-direction: column;
        width: 100%;
        height: 100%;
        min-height: 0;
        padding-bottom: 27px;
        box-sizing: border-box;
    }

    .st-key-concept_sidebar > [data-testid="stVerticalBlock"],
    .st-key-concept_conversation > [data-testid="stVerticalBlock"] {
        display: flex !important;
        flex-direction: column !important;
        height: 100% !important;
        min-height: 0 !important;
        gap: 0 !important;
    }

    .concept-sidebar-heading,
    .concept-conversation-heading {
        position: relative;
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 12px;
        min-height: 130px;
        box-sizing: border-box;
        overflow: hidden;
        padding-bottom: 0;
        border-bottom: 0;
        background: none;
        box-shadow: none;
    }

    .concept-sidebar-heading::before,
    .concept-sidebar-heading::after,
    .concept-conversation-heading::before,
    .concept-conversation-heading::after {
        content: none;
    }

    .concept-sidebar-heading {
        display: grid;
        grid-template-columns: minmax(0, 1fr) max-content;
        grid-template-rows: max-content max-content;
        grid-template-areas: "eyebrow ." "title count";
        align-items: baseline;
        align-content: start;
        column-gap: 12px;
        row-gap: 0;
        margin: -22px -22px 12px;
        padding: 18px 22px;
        border-radius: 11px 11px 0 0;
        min-height: 58px;
    }

    .concept-sidebar-heading > div:first-child {
        display: contents;
    }

    .concept-sidebar-heading .concept-eyebrow {
        grid-area: eyebrow;
        transform: translateY(10px);
    }

    .concept-conversation-heading > div {
        width: 100%;
        text-align: left;
    }

    .concept-conversation-heading {
        align-items: flex-start;
        flex: 0 0 80px !important;
        min-height: 80px !important;
        margin: -22px -22px 4px;
        padding: 18px 22px;
        border-radius: 11px 11px 0 0;
    }

    .concept-eyebrow {
        color: #D6B77E;
        font: 700 9px Arial, sans-serif;
        letter-spacing: 1.5px;
        text-transform: uppercase;
    }

    .concept-sidebar-title,
    .concept-conversation-title {
        margin-top: 7px;
        color: #F1E6D2;
        font-family: Georgia, serif;
        font-size: 24px;
        font-weight: 500;
    }

    .concept-sidebar-title {
        grid-area: title;
        min-width: 0;
        margin-top: 0;
        font-size: 28px;
        transform: translateY(10px);
    }

    .concept-sidebar-count {
        grid-area: count;
        display: flex;
        align-items: center;
        align-self: center;
        justify-self: end;
        justify-content: flex-end;
        flex: 0 0 auto;
        gap: 7px;
        color: #D6B77E;
        font-family: Georgia, serif;
        font-size: 28px;
        line-height: 1;
        text-align: right;
        white-space: nowrap;
        /* Center the total over the ✓ CONFIRMED status group in each tile. */
        translate: -17px 0;
        transform: translateY(10px);
    }

    .concept-sidebar-count-label {
        display: inline;
        margin-top: 0;
        color: #D6B77E;
        font: 700 9px Arial, sans-serif;
        letter-spacing: 1.5px;
    }

    .concept-sidebar-progress {
        display: none;
        height: 3px;
        margin: 16px 0;
        border-radius: 3px;
        background: rgba(255,255,255,.09);
        overflow: hidden;
    }

    .concept-sidebar-progress-fill {
        width: var(--progress, 0%);
        height: 100%;
        background: linear-gradient(90deg, #A7834A, #D6B77E);
    }

    .concept-section-list {
        display: flex;
        flex-direction: column;
        flex: 1 1 auto;
        gap: 10px;
        min-height: 0;
    }

    .concept-section-row {
        flex: 1 1 0%;
        display: grid;
        grid-template-columns: 30px minmax(0, 1fr) auto;
        align-items: center;
        gap: 9px;
        min-height: 48px;
        padding: 6px 9px;
        border: 0;
        border-radius: 9px;
        background: #151B25;
    }

    .concept-section-number {
        color: #817C73;
        font-family: Georgia, serif;
        font-size: 12px;
        letter-spacing: .6px;
    }

    .concept-section-name {
        min-width: 0;
        color: #DAD2C4;
        font-family: Georgia, serif;
        font-size: 13px;
        font-weight: 600;
    }

    .concept-section-state {
        display: flex;
        align-items: center;
        gap: 5px;
        color: #8E8A83;
        font-size: 8px;
        font-weight: 700;
        letter-spacing: .7px;
        white-space: nowrap;
    }

    .concept-section-icon {
        color: #827C71;
        display: inline-flex;
        width: 10px;
        justify-content: center;
        font-family: Arial, sans-serif;
        font-size: 10px;
        font-weight: 700;
        line-height: 1;
    }

    .concept-section-row.accepted .concept-section-number,
    .concept-section-row.accepted .concept-section-name,
    .concept-section-row.accepted .concept-section-state {
        color: #D6B77E;
    }

    .concept-section-row.accepted .concept-section-icon {
        color: #59B96D;
    }

    .concept-section-row.review .concept-section-state {
        color: #D6B77E;
    }

    .concept-section-row.review .concept-section-icon {
        color: #E1BD79;
    }

    .concept-section-row.empty .concept-section-icon {
        color: #E47777;
    }

    .st-key-concept_blueprint_action {
        position: absolute !important;
        left: 18px !important;
        right: 18px !important;
        bottom: 42px !important;
        width: auto !important;
        margin: 0 !important;
        padding: 0 !important;
    }

    /* The active Concept transition button receives its visual design from
       buttons.py. This container owns position only; shared CSS owns fill,
       border, typography, hover, press and the animated gold reflection. */
    /* The inactive action uses BUTTON_INACTIVE from buttons.py.
       This wrapper only preserves the full-width placement in the sidebar. */
    .st-key-concept_blueprint_action .fable-button--inactive {
        width: 100% !important;
    }

    /* The tiny border helper is fixed and does not participate in the columns. */
    .st-key-concept_button_border_helper {
        position: fixed !important;
        top: 0 !important;
        left: 0 !important;
        width: 1px !important;
        height: 1px !important;
        min-width: 1px !important;
        min-height: 1px !important;
        max-width: 1px !important;
        max-height: 1px !important;
        margin: 0 !important;
        padding: 0 !important;
        overflow: hidden !important;
        opacity: 0 !important;
        pointer-events: none !important;
        z-index: -1 !important;
    }

    .st-key-concept_button_border_helper iframe {
        display: block !important;
        width: 1px !important;
        height: 1px !important;
        border: 0 !important;
    }

    .st-key-concept_conversation {
        display: flex !important;
        flex-direction: column !important;
        padding: 22px !important;
        border: 1px solid rgba(184,154,98,.28) !important;
        border-radius: 13px !important;
        background: #252630 !important;
        isolation: isolate !important;
    }

    /* Keep the complete Concept-style frame on the card, above its contents. */
    .st-key-concept_conversation::before {
        top: 0 !important;
        right: 0 !important;
        bottom: 0 !important;
        left: 0 !important;
        width: auto !important;
        height: auto !important;
        border: 0 !important;
        /* Match the inner radius after the card's 1px border. */
        border-radius: 12px !important;
        background:
            linear-gradient(180deg,transparent 0,transparent 18px,rgba(214,183,126,.88) 18px,rgba(214,183,126,.72) 24%,rgba(214,183,126,.5) 52%,rgba(214,183,126,.28) 78%,rgba(214,183,126,.1) 94%,transparent 100%) left top / 2px 100% no-repeat;
        pointer-events: none !important;
        z-index: 1 !important;
    }

    .st-key-concept_conversation::after {
        top: 0 !important;
        right: 0 !important;
        bottom: 0 !important;
        left: 0 !important;
        height: auto !important;
        border-radius: 12px !important;
        background: linear-gradient(90deg,transparent 0,transparent 18px,rgba(214,183,126,.76) 18px,rgba(214,183,126,.72) 24%,rgba(214,183,126,.5) 52%,rgba(214,183,126,.28) 78%,rgba(214,183,126,.1) 94%,transparent 100%) left top / 100% 2px no-repeat !important;
        pointer-events: none !important;
        z-index: 1 !important;
    }

    .concept-conversation-heading {
        flex: 0 0 62px !important;
        height: 62px !important;
        min-height: 62px !important;
    }

    .concept-conversation-title {
        font-size: 24px;
    }

    .concept-conversation-hint {
        color: #938D82;
        font-family: Georgia, serif;
        font-size: 12px;
        margin-top: 6px;
    }

    @media (min-width: 981px) {
        .concept-sidebar-count {
            position: static;
            top: auto;
            right: auto;
            transform: none;
        }

        .st-key-concept_blueprint_action {
            bottom: 22px !important;
        }

        [data-testid="stChatInput"] {
            margin-bottom: 21px !important;
        }

        /*
         * The BorderWrapper is the real scroll viewport.
         * Let it take all free vertical space between the heading and input.
         * This replaces the old fixed 251px height and negative offsets.
         */
        .st-key-concept_conversation > [data-testid="stVerticalBlockBorderWrapper"]:has(.st-key-concept_chat_history) {
            position: relative !important;
            flex: 0 0 84px !important;
            width: 100% !important;
            height: 84px !important;
            min-height: 84px !important;
            max-height: 84px !important;
            margin: 0 0 8px 0 !important;
            transform: none !important;
            box-sizing: border-box !important;
            overflow-x: hidden !important;
            overflow-y: auto !important;
        }

        /* The keyed block contains the messages; it is not another viewport. */
        .st-key-concept_chat_history {
            display: flex !important;
            flex: 0 0 auto !important;
            width: 100% !important;
            height: auto !important;
            min-height: 0 !important;
            max-height: none !important;
            box-sizing: border-box !important;

            overflow: visible !important;

            padding: 8px 5px !important;
            border-radius: 8px !important;
            background: transparent !important;

            position: static !important;
            transform: none !important;
            margin: 0 !important;
        }

        .st-key-concept_chat_history > [data-testid="stVerticalBlock"] {
            min-height: 0 !important;
            gap: 18px !important;
            background: transparent !important;
        }

        /* Keep the heading and composer fixed; only the history grows. */
        .st-key-concept_conversation > [data-testid="stElementContainer"]:has(.concept-conversation-heading) {
            flex: 0 0 auto !important;
        }

        .st-key-concept_conversation > [data-testid="stVerticalBlock"] > *:has([class*="st-key-fable-coauthor-workspace-"]) {
            display: flex !important;
            flex: 1 1 0% !important;
            flex-direction: column !important;
            width: 100% !important;
            height: 0 !important;
            min-width: 0 !important;
            min-height: 0 !important;
            max-height: 100% !important;
            overflow: hidden !important;
        }

        .st-key-concept_conversation > [data-testid="stVerticalBlock"] > [data-testid="stElementContainer"]:has([class*="fable-coauthor-workspace-"]) {
            flex: 1 1 0 !important;
            width: 100% !important;
            height: 100% !important;
            min-height: 0 !important;
            max-height: 100% !important;
            overflow: hidden !important;
        }

        .st-key-concept_conversation > [data-testid="stElementContainer"]:has([data-testid="stChatInput"]) {
            flex: 0 0 auto !important;
            margin-top: 7px !important;
            transform: translateY(7px) !important;
        }

    .st-key-concept_chat_history > [data-testid="stVerticalBlock"] {
        min-height: 0 !important;
        gap: 18px !important;
        background: transparent !important;
    }

    [data-testid="stChatMessage"] {
        display: flex !important;
        flex: 0 0 auto !important;
        width: 100% !important;
        height: auto !important;
        min-height: fit-content !important;
        box-sizing: border-box !important;

        background: #252630 !important;
        border: 0 !important;
        border-radius: 8px !important;
        overflow: visible !important;

        padding: 13px 16px !important;
        margin-bottom: 0 !important;
    }

    [data-testid="stChatMessage"] p {
        color: #E0D6C4;
        font-family: Georgia, serif;
        font-size: 14px;
        line-height: 1.65;
    }

    [data-testid="stChatMessage"] [data-testid="stChatMessageAvatarAssistant"],
    [data-testid="stChatMessage"] [data-testid="chatAvatarIcon-assistant"] {
        background-color: rgba(74,157,255,.18) !important;
        color: #66B2FF !important;
    }

    [data-testid="stChatMessage"] [data-testid="stChatMessageAvatarUser"],
    [data-testid="stChatMessage"] [data-testid="chatAvatarIcon-user"] {
        background-color: rgba(242,201,76,.18) !important;
        color: #F2C94C !important;
    }

    .concept-thinking-status {
        display: flex;
        justify-content: center;
        align-items: center;
        min-height: 38px;
        padding: 3px 0 7px;
    }

    .concept-thinking-pill {
        display: inline-flex;
        align-items: center;
        gap: 9px;
        padding: 8px 14px;
        border: 1px solid rgba(214,183,126,.4);
        border-radius: 999px;
        background: rgba(12,16,23,.96);
        box-shadow: 0 4px 15px rgba(0,0,0,.2);
        color: #E0D6C4;
        font-family: Georgia, serif;
        font-size: 12px;
        line-height: 1.2;
    }

    .concept-thinking-ring {
        width: 14px;
        height: 14px;
        border: 2px solid rgba(214,183,126,.25);
        border-top-color: #D6B77E;
        border-right-color: #D6B77E;
        border-radius: 50%;
        animation: concept-thinking-spin .8s linear infinite;
    }

    @keyframes concept-thinking-spin {
        to { transform: rotate(360deg); }
    }

    @media (prefers-reduced-motion: reduce) {
        .concept-thinking-ring { animation-duration: 2.4s; }
    }

    [data-testid="stChatInput"] {
        flex: 0 0 auto;
        border: 1px solid rgba(184,154,98,.38);
        border-radius: 8px;
        background: #252630;
        box-shadow: none;
        margin-top: 7px;
        margin-bottom: -8px;
        overflow: hidden;
    }

    /* Keep the gold frame on Streamlit's outer chat-input wrapper only. */
    [data-testid="stChatInput"]:focus-within {
        border-color: rgba(184,154,98,.62) !important;
        outline: 0 !important;
        box-shadow: none !important;
    }

    /* BaseWeb adds its own red focus ring to an inner wrapper. Remove every
       descendant ring/border while preserving the outer gold frame above. */
    [data-testid="stChatInput"] *,
    [data-testid="stChatInput"] *::before,
    [data-testid="stChatInput"] *::after,
    [data-testid="stChatInput"] *:focus,
    [data-testid="stChatInput"] *:focus-visible,
    [data-testid="stChatInput"] *:focus-within,
    [data-testid="stChatInput"] *:focus::before,
    [data-testid="stChatInput"] *:focus::after,
    [data-testid="stChatInput"] *:focus-visible::before,
    [data-testid="stChatInput"] *:focus-visible::after,
    [data-testid="stChatInput"] *:focus-within::before,
    [data-testid="stChatInput"] *:focus-within::after {
        outline: 0 !important;
        box-shadow: none !important;
        border-color: transparent !important;
        -webkit-tap-highlight-color: transparent;
    }

    [data-testid="stChatInput"] [data-baseweb="textarea"],
    [data-testid="stChatInput"] [data-baseweb="base-input"],
    [data-testid="stChatInput"] textarea {
        border: 0 !important;
        border-radius: inherit !important;
        outline: 0 !important;
        box-shadow: none !important;
        background: transparent !important;
    }

    [data-testid="stChatInput"] [data-baseweb="textarea"] {
        display: flex !important;
        align-items: center !important;
    }

    [data-testid="stChatInput"] button {
        transition: transform .22s ease, color .2s ease, background .2s ease !important;
    }

    [data-testid="stChatInput"] button:active:not(:disabled) {
        transform: translateY(0) scale(.98) !important;
    }

    [data-testid="stChatInput"] button:focus,
    [data-testid="stChatInput"] button:focus-visible {
        outline: none !important;
        box-shadow: none !important;
        color: #D6B77E !important;
        background: transparent !important;
    }

    [data-testid="stChatInput"] textarea {
        transform: translateY(1px);
        text-indent: 8px !important;
        color: #E0D6C4 !important;
        caret-color: #F1E6D2 !important;
        -webkit-text-fill-color: #E0D6C4 !important;
        opacity: 1 !important;
        font: 14px Georgia, serif !important;
    }

    [data-testid="stChatInput"] textarea:focus,
    [data-testid="stChatInput"] textarea:focus-visible {
        caret-color: #F1E6D2 !important;
        -webkit-text-fill-color: #E0D6C4 !important;
        opacity: 1 !important;
    }

    [data-testid="stChatInput"] textarea::placeholder {
        color: rgba(224,214,196,.68) !important;
        -webkit-text-fill-color: rgba(224,214,196,.68) !important;
        opacity: 1 !important;
    }

    @media (max-width: 980px) {
        .concept-sidebar-heading,
        .concept-conversation-heading {
            min-height: 0;
        }

        .st-key-concept_workspace {
            position: relative !important;
            width: 100% !important;
            height: auto !important;
            max-height: none !important;
            min-height: 100vh !important;
            padding: 104px 22px var(--fable-workspace-bottom-gap, 22px) !important;
            overflow: visible !important;
        }

        .st-key-concept_workspace > [data-testid="stVerticalBlock"] {
            height: auto !important;
            overflow: visible !important;
        }

        .st-key-concept_workspace_top {
            flex: 0 0 auto !important;
            height: auto !important;
            max-height: none !important;
            padding-bottom: var(--fable-workflow-content-gap, 16px) !important;
        }

        @media (max-width: 600px) {
            .st-key-concept_workspace_top {
                padding-bottom: 0 !important;
            }
        }

        .st-key-concept_workspace > [data-testid="stVerticalBlock"] > [data-testid="stHorizontalBlock"] {
            flex-direction: column !important;
            flex: 0 0 auto !important;
            height: auto !important;
            min-height: 0 !important;
        }

        .st-key-concept_workspace > [data-testid="stVerticalBlock"] > [data-testid="stHorizontalBlock"] > [data-testid="column"] {
            width: 100% !important;
            flex: 1 1 auto !important;
            height: auto !important;
        }

        .st-key-concept_sidebar {
            flex: none !important;
            height: auto !important;
            min-height: 0 !important;
        }

        .st-key-concept_sidebar,
        .st-key-concept_conversation {
            flex: none !important;
            height: auto !important;
            min-height: 0 !important;
        }

        .st-key-concept_sidebar [data-testid="stElementContainer"]:has(.concept-sidebar-content),
        .st-key-concept_sidebar [data-testid="stHtml"] {
            height: auto !important;
            flex: none !important;
        }

        .concept-sidebar-content {
            height: auto !important;
            padding-bottom: 0 !important;
        }

        .st-key-concept_sidebar {
            padding-bottom: 12px !important;
        }

        .concept-sidebar-heading {
            min-height: 0 !important;
            margin-bottom: 12px !important;
            padding-bottom: 0 !important;
        }

        .st-key-concept_blueprint_action {
            position: static !important;
            left: auto !important;
            right: auto !important;
            bottom: auto !important;
            width: 100% !important;
            margin-top: 12px !important;
        }

        .concept-section-list {
            flex: none !important;
            gap: 12px !important;
        }

        .concept-section-row {
            flex: 0 0 48px !important;
            height: 48px !important;
        }

        .st-key-concept_conversation {
            height: 68vh !important;
            min-height: 480px !important;
        }

    }

    @media (max-width: 560px) {
        .st-key-concept_workspace {
            padding: 96px 14px 18px !important;
        }

        .st-key-concept_sidebar {
            padding: 16px 12px 12px !important;
        }

        .concept-sidebar-heading {
            margin: -16px -12px 12px !important;
            padding-right: 12px;
            padding-left: 12px;
            min-height: 0;
            padding-bottom: 0;
        }

        .concept-sidebar-heading,
        .concept-conversation-heading {
            min-height: 0;
        }

        .st-key-concept_blueprint_action {
            margin-top: 12px !important;
        }

        .concept-section-row {
            flex: 0 0 48px;
            height: 48px;
            grid-template-columns: 25px minmax(0, 1fr) auto;
            gap: 6px;
            padding: 6px;
        }

        .concept-section-list {
            gap: 12px;
        }

        .concept-section-state {
            font-size: 7px;
        }

        .concept-sidebar-count {
            translate: -14px 0;
        }

        .st-key-concept_conversation {
            padding: 14px 12px 10px !important;
        }

        .concept-conversation-heading {
            margin: -14px -12px 13px;
            padding-right: 12px;
            padding-left: 12px;
        }

        .concept-conversation-hint {
            display: none;
        }
    }

    /* Keep the header content inside the panel frame. */
    .concept-sidebar-heading {
        margin: 0 -22px !important;
        padding: 15px 22px 0 !important;
    }

    @media (max-width: 980px) {
        .concept-sidebar-heading {
            margin: 0 -12px !important;
            padding: 15px 12px 0 !important;
        }
    }    </style>
    """)

    concept_layout_styles = """
        <style>
        .st-key-concept_sidebar {
            position: relative !important;
            display: flex !important;
            flex-direction: column !important;
            justify-content: flex-start !important;
            gap: 0 !important;
            height: calc(100vh - 244px - var(--fable-workflow-content-gap, 16px)) !important;
            min-height: 0 !important;
            box-sizing: border-box !important;
            padding: 0 22px !important;
            overflow: hidden !important;
        }

        /* HEADER */
        .st-key-concept_sidebar > [data-testid="stElementContainer"]:nth-child(1) {
            flex: 0 0 auto !important;
            width: 100% !important;
            height: auto !important;
            margin: 0 !important;
        }

        /* SECTION LIST CONTAINER */
            .st-key-concept_sidebar > [data-testid="stElementContainer"]:nth-child(2) {
                display: flex !important;
                flex: 1 1 auto !important;
                width: 100% !important;
                height: auto !important;
                min-height: 0 !important;
                margin: 0 !important;
            }

            /* SECTION LIST */
            .concept-section-list {
                display: flex !important;
                flex-direction: column !important;
                flex: 1 1 auto !important;
                justify-content: center !important;
                gap: 12px !important;
                width: 100% !important;
                height: 100% !important;
                min-height: 0 !important;
                transform: translateY(-2px) !important;
            }

        /* FIXED SIZE OF ALL SEVEN ROWS */
        .concept-section-row {
            flex: 0 0 48px !important;
            height: 48px !important;
            min-height: 48px !important;
            box-sizing: border-box !important;
        }

        /* BLUEPRINT BUTTON - KEEP AT THE BOTTOM */
        .st-key-concept_sidebar > [data-testid="stVerticalBlockBorderWrapper"]:has(.st-key-concept_blueprint_action) {
            flex: 0 0 auto !important;
            width: 100% !important;
            height: auto !important;
            min-height: 0 !important;
            margin-top: auto !important;
            margin-bottom: 38px !important;
        }

        .st-key-concept_sidebar .st-key-concept_blueprint_action {
            position: static !important;
            left: auto !important;
            right: auto !important;
            bottom: auto !important;
            width: 100% !important;
            margin: 0 !important;
            padding: 0 !important;
            transform: translateY(6px) !important;
        }

        /*
         * In windowed desktop mode the seven fixed-height rows need more
         * vertical space than the sidebar can always provide. Constrain the
         * list wrapper to the available space and scroll that wrapper instead
         * of shrinking or clipping the rows. The heading and Blueprint action
         * remain outside the scroll area.
         */
        @media screen and (min-width: 981px) {
            html:not(.fable-app-fullscreen) .st-key-concept_sidebar > [data-testid="stElementContainer"]:nth-child(2) {
                display: block !important;
                flex: 1 1 0% !important;
                width: 100% !important;
                height: 0 !important;
                min-height: 0 !important;
                margin: 0 !important;
                overflow-x: hidden !important;
                overflow-y: auto !important;
                scrollbar-width: thin;
                scrollbar-color: rgba(214,183,126,.42) transparent;
            }

            html:not(.fable-app-fullscreen) .st-key-concept_sidebar > [data-testid="stElementContainer"]:nth-child(2) [data-testid="stHtml"] {
                display: block !important;
                width: 100% !important;
                height: auto !important;
                min-height: 0 !important;
                overflow: visible !important;
            }

            html:not(.fable-app-fullscreen) .concept-section-list {
                display: flex !important;
                flex-direction: column !important;
                flex: 0 0 auto !important;
                justify-content: flex-start !important;
                gap: 12px !important;
                width: 100% !important;
                height: auto !important;
                min-height: 0 !important;
                padding: 2px 6px 10px 0 !important;
                box-sizing: border-box !important;
                transform: translateY(10px) !important;
                overflow: visible !important;
            }

            html:not(.fable-app-fullscreen) .concept-section-row {
                flex: 0 0 48px !important;
                height: 48px !important;
                min-height: 48px !important;
            }
        }

        @media (max-width: 980px) {
            .st-key-concept_sidebar {
                height: calc(100vh - 80px) !important;
                min-height: calc(100vh - 80px) !important;
                padding: 0 12px !important;
            }
        }

        @media screen and (max-width: 980px) {
            html:not(.fable-app-fullscreen) .concept-section-list {
                transform: translateY(10px) !important;
            }
        }

        /* The Concept composer may grow with multiline input, but only within
           a defined range. Longer drafts scroll inside the textarea, keeping
           the Send control visible and the conversation panel stable. */
        .st-key-concept_conversation > [data-testid="stElementContainer"]:has([data-testid="stChatInput"]) {
            flex: 0 0 auto !important;
            height: auto !important;
            min-height: 48px !important;
            max-height: 128px !important;
        }

        .st-key-concept_conversation [data-testid="stChatInput"] {
            display: flex !important;
            align-items: center !important;
            flex: 0 0 auto !important;
            width: 100% !important;
            height: auto !important;
            min-height: 48px !important;
            max-height: 128px !important;
            box-sizing: border-box !important;
            overflow: hidden !important;
        }

        .st-key-concept_conversation [data-testid="stChatInput"] [data-baseweb="textarea"] {
            display: flex !important;
            align-items: center !important;
            flex: 1 1 auto !important;
            height: auto !important;
            min-height: 40px !important;
            max-height: 116px !important;
            overflow: hidden !important;
        }

        .st-key-concept_conversation [data-testid="stChatInput"] textarea {
            height: auto !important;
            min-height: 38px !important;
            max-height: 108px !important;
            field-sizing: content !important;
            overflow-x: hidden !important;
            overflow-y: auto !important;
            resize: none !important;
            line-height: 1.35 !important;
            white-space: pre-wrap !important;
        }

        /* Keep the established BIOS layout; draw the outer frame independently. */
        @media (min-width: 981px) {
            .st-key-concept_conversation {
                position: relative !important;
                padding: 0 !important;
            }

            .st-key-concept_conversation > [data-testid="stVerticalBlock"] {
                position: static !important;
                display: flex !important;
                flex-direction: column !important;
                width: 100% !important;
                height: 100% !important;
                min-height: 0 !important;
                overflow: visible !important;
            }

            /* Reserve the BIOS header's exact title + tabs height in normal flow. */
            .st-key-concept_conversation > [data-testid="stVerticalBlock"] > [data-testid="stElementContainer"]:first-child {
                flex: 0 0 62px !important;
                box-sizing: border-box !important;
                margin: 0 !important;
                padding: 0 !important;
                width: 100% !important;
                height: 62px !important;
                min-height: 62px !important;
                max-height: 62px !important;
                overflow: visible !important;
            }

            .st-key-concept_conversation > [data-testid="stVerticalBlock"] > [data-testid="stElementContainer"]:first-child [data-testid="stMarkdownContainer"] {
                display: block !important;
                width: 100% !important;
                height: 62px !important;
                min-height: 62px !important;
                max-height: 62px !important;
                margin: 0 !important;
                padding: 0 !important;
                overflow: visible !important;
            }

            .st-key-concept_conversation > [data-testid="stVerticalBlock"] > [data-testid="stElementContainer"]:first-child .concept-conversation-heading {
                width: 100% !important;
                height: 62px !important;
                min-height: 62px !important;
                max-height: 62px !important;
                margin: 0 !important;
                padding: 0 !important;
                border-radius: 0 !important;
            }

            .st-key-concept_conversation [data-testid="stElementContainer"]:has([class*="st-key-fable-coauthor-workspace-"]) {
                position: static !important;
                display: block !important;
                flex: 0 0 0px !important;
                width: 100% !important;
                height: 0 !important;
                min-height: 0 !important;
                max-height: 0 !important;
                margin: 0 !important;
                padding: 0 !important;
                overflow: visible !important;
            }

            .st-key-concept_conversation [class*="st-key-fable-coauthor-workspace-"] {
                position: absolute !important;
                top: 62px !important;
                right: 1px !important;
                bottom: 1px !important;
                left: 1px !important;
                box-sizing: border-box !important;
                padding: 0 !important;
                width: auto !important;
                height: auto !important;
                min-width: 0 !important;
                min-height: 0 !important;
                max-width: none !important;
                max-height: none !important;
                margin: 0 !important;
            }
        }
        </style>
        """
    concept_layout_styles = concept_layout_styles.replace(
        "</style>",
        gold_frame_corner_css((".st-key-concept_sidebar",), inner_radius=12)
        + """
        /* Match the Blueprint editor's header inset and keep a fixed rhythm. */
        .st-key-concept_sidebar .concept-sidebar-heading {
            display: grid !important;
            grid-template-columns: minmax(0, 1fr) max-content !important;
            grid-template-rows: max-content max-content !important;
            grid-template-areas: "eyebrow ." "title count" !important;
            align-items: baseline !important;
            align-content: start !important;
            row-gap: 6px !important;
            min-height: 0 !important;
            height: auto !important;
            margin: 0 -22px !important;
            padding: 18px 22px 0 !important;
            box-sizing: border-box !important;
        }

        .st-key-concept_sidebar .concept-sidebar-heading .concept-eyebrow,
        .st-key-concept_sidebar .concept-sidebar-heading .concept-sidebar-title,
        .st-key-concept_sidebar .concept-sidebar-heading .concept-sidebar-count {
            transform: none !important;
        }

        .st-key-concept_sidebar .concept-sidebar-title {
            margin: 0 !important;
        }

        .st-key-concept_sidebar .concept-sidebar-count {
            position: static !important;
            margin: 0 !important;
            align-self: center !important;
            justify-self: end !important;
            line-height: 1 !important;
        }

        .st-key-concept_sidebar .concept-section-list {
            justify-content: flex-start !important;
            gap: 12px !important;
            padding: 18px 0 10px !important;
            transform: none !important;
            box-sizing: border-box !important;
        }

        .st-key-concept_sidebar .concept-section-row {
            width: 100% !important;
            box-sizing: border-box !important;
        }

        html:not(.fable-app-fullscreen) .st-key-concept_sidebar .concept-section-list {
            padding-top: 18px !important;
            padding-right: 0 !important;
            transform: none !important;
        }

        .st-key-concept_sidebar [data-testid="stElementContainer"]:has(.concept-spacing-end) {
            display: none !important;
        }

        /* Distribute only the three outer gaps around the complete tile block.
           The tile-to-tile rhythm stays at 12px and the header stays put. */
        @media screen and (min-width: 981px) and (min-height: 780px) {
            .st-key-concept_sidebar,
            .st-key-concept_sidebar > [data-testid="stVerticalBlock"] {
                justify-content: space-between !important;
            }

            :is(.st-key-concept_sidebar, .st-key-concept_sidebar > [data-testid="stVerticalBlock"]) > [data-testid="stElementContainer"],
            :is(.st-key-concept_sidebar, .st-key-concept_sidebar > [data-testid="stVerticalBlock"]) > [data-testid="stVerticalBlockBorderWrapper"] {
                margin-top: 0 !important;
                margin-bottom: 0 !important;
            }

            :is(.st-key-concept_sidebar, .st-key-concept_sidebar > [data-testid="stVerticalBlock"]) > [data-testid="stElementContainer"]:has(.concept-section-list),
            html:not(.fable-app-fullscreen) :is(.st-key-concept_sidebar, .st-key-concept_sidebar > [data-testid="stVerticalBlock"]) > [data-testid="stElementContainer"]:has(.concept-section-list) {
                display: block !important;
                flex: 0 0 auto !important;
                width: 100% !important;
                height: auto !important;
                min-height: 0 !important;
                overflow: visible !important;
            }

            :is(.st-key-concept_sidebar, .st-key-concept_sidebar > [data-testid="stVerticalBlock"]) > [data-testid="stElementContainer"]:has(.concept-section-list) [data-testid="stHtml"],
            html:not(.fable-app-fullscreen) :is(.st-key-concept_sidebar, .st-key-concept_sidebar > [data-testid="stVerticalBlock"]) > [data-testid="stElementContainer"]:has(.concept-section-list) [data-testid="stHtml"] {
                display: block !important;
                width: 100% !important;
                height: auto !important;
                min-height: 0 !important;
                margin: 0 !important;
                padding: 0 !important;
                overflow: visible !important;
            }

            :is(.st-key-concept_sidebar, .st-key-concept_sidebar > [data-testid="stVerticalBlock"]) .concept-section-list,
            html:not(.fable-app-fullscreen) :is(.st-key-concept_sidebar, .st-key-concept_sidebar > [data-testid="stVerticalBlock"]) .concept-section-list {
                flex: 0 0 auto !important;
                justify-content: flex-start !important;
                gap: 12px !important;
                width: 100% !important;
                height: auto !important;
                min-height: 0 !important;
                margin: 0 !important;
                padding: 0 !important;
                transform: none !important;
                overflow: visible !important;
            }

            :is(.st-key-concept_sidebar, .st-key-concept_sidebar > [data-testid="stVerticalBlock"]) .concept-section-row {
                flex: 0 0 48px !important;
                height: 48px !important;
                min-height: 48px !important;
            }

            :is(.st-key-concept_sidebar, .st-key-concept_sidebar > [data-testid="stVerticalBlock"]) > [data-testid="stVerticalBlockBorderWrapper"]:has(.st-key-concept_blueprint_action),
            html:not(.fable-app-fullscreen) :is(.st-key-concept_sidebar, .st-key-concept_sidebar > [data-testid="stVerticalBlock"]) > [data-testid="stVerticalBlockBorderWrapper"]:has(.st-key-concept_blueprint_action) {
                flex: 0 0 auto !important;
                height: auto !important;
                min-height: 0 !important;
                margin-top: 0 !important;
                margin-bottom: 0 !important;
            }

            :is(.st-key-concept_sidebar, .st-key-concept_sidebar > [data-testid="stVerticalBlock"]) .st-key-concept_blueprint_action {
                position: static !important;
                left: auto !important;
                right: auto !important;
                bottom: auto !important;
                width: 100% !important;
                margin: 0 !important;
                padding: 0 !important;
                transform: none !important;
            }

            :is(.st-key-concept_sidebar, .st-key-concept_sidebar > [data-testid="stVerticalBlock"]) [data-testid="stElementContainer"]:has(.concept-spacing-end),
            html:not(.fable-app-fullscreen) :is(.st-key-concept_sidebar, .st-key-concept_sidebar > [data-testid="stVerticalBlock"]) [data-testid="stElementContainer"]:has(.concept-spacing-end) {
                display: block !important;
                flex: 0 0 0px !important;
                width: 100% !important;
                height: 0 !important;
                min-height: 0 !important;
                padding: 0 !important;
                overflow: hidden !important;
            }

            :is(.st-key-concept_sidebar, .st-key-concept_sidebar > [data-testid="stVerticalBlock"]) .concept-spacing-end {
                display: block !important;
                width: 100% !important;
                height: 0 !important;
                margin: 0 !important;
                padding: 0 !important;
            }
        }

        /* In a browser window, keep the Concept header fixed like Blueprint
           and let the content below it be the page's scrollable area. */
        @media screen and (min-width: 981px) {
            /* Shared fixed header containing the global navigation spacer
               and workflow progress, matching Blueprint's top rail. */
            html:not(.fable-app-fullscreen) .st-key-concept_workspace_top {
                position: fixed !important;
                z-index: 1000000 !important;
                top: 0 !important;
                left: 0 !important;
                right: 0 !important;
                width: 100vw !important;
                flex: 0 0 190px !important;
                height: 190px !important;
                min-height: 190px !important;
                max-height: 190px !important;
                padding: 28px clamp(24px, 3vw, 48px) 14px !important;
                box-sizing: border-box !important;
                background: #080b11 !important;
                overflow: visible !important;
            }

            html:not(.fable-app-fullscreen) [data-testid="stMain"] {
                height: auto !important;
                min-height: 100vh !important;
                max-height: none !important;
                overflow-x: hidden !important;
                overflow-y: auto !important;
                overscroll-behavior-y: auto !important;
            }

            html:not(.fable-app-fullscreen) [data-testid="stAppViewContainer"],
            html:not(.fable-app-fullscreen) [data-testid="stMainBlockContainer"],
            html:not(.fable-app-fullscreen) .block-container {
                height: auto !important;
                min-height: 100vh !important;
                max-height: none !important;
                overflow: visible !important;
            }

            html:not(.fable-app-fullscreen) .st-key-concept_workspace {
                position: relative !important;
                inset: auto !important;
                width: 100% !important;
                height: auto !important;
                min-height: 100vh !important;
                max-height: none !important;
                margin: 0 !important;
                overflow: visible !important;
            }

            html:not(.fable-app-fullscreen) .st-key-concept_workspace > [data-testid="stVerticalBlock"] {
                height: auto !important;
                min-height: 100vh !important;
                overflow: visible !important;
            }

            html:not(.fable-app-fullscreen) .st-key-concept_workspace [data-testid="stHorizontalBlock"]:has(.st-key-concept_sidebar) {
                flex: 0 0 auto !important;
                height: auto !important;
                margin-top: calc(78px + var(--fable-workflow-content-gap, 16px)) !important;
                min-height: max(565px, calc(100vh - 228px - var(--fable-workflow-content-gap, 16px))) !important;
                overflow: visible !important;
            }

            html:not(.fable-app-fullscreen) .st-key-concept_workspace [data-testid="stHorizontalBlock"]:has(.st-key-concept_sidebar) > [data-testid="column"] {
                flex: 1 1 auto !important;
                height: auto !important;
                min-height: 0 !important;
                overflow: visible !important;
            }

            html:not(.fable-app-fullscreen) .st-key-concept_sidebar,
            html:not(.fable-app-fullscreen) .st-key-concept_conversation {
                flex: 1 0 auto !important;
                height: auto !important;
                min-height: max(565px, calc(100vh - 228px - var(--fable-workflow-content-gap, 16px))) !important;
                max-height: none !important;
            }

            html:not(.fable-app-fullscreen) .st-key-concept_sidebar {
                justify-content: space-between !important;
                overflow: hidden !important;
            }

            html:not(.fable-app-fullscreen) .st-key-concept_sidebar > [data-testid="stVerticalBlock"] {
                display: flex !important;
                flex-direction: column !important;
                height: auto !important;
                min-height: inherit !important;
                justify-content: space-between !important;
                overflow: visible !important;
            }

            html:not(.fable-app-fullscreen) .st-key-concept_sidebar > [data-testid="stElementContainer"]:has(.concept-section-list),
            html:not(.fable-app-fullscreen) .st-key-concept_sidebar > [data-testid="stVerticalBlock"] > [data-testid="stElementContainer"]:has(.concept-section-list) {
                display: block !important;
                flex: 0 0 auto !important;
                width: 100% !important;
                height: auto !important;
                min-height: 0 !important;
                margin: 0 !important;
                overflow: visible !important;
            }

            html:not(.fable-app-fullscreen) .st-key-concept_sidebar [data-testid="stElementContainer"]:has(.concept-section-list) [data-testid="stHtml"] {
                display: block !important;
                width: 100% !important;
                height: auto !important;
                min-height: 0 !important;
                margin: 0 !important;
                padding: 0 !important;
                overflow: visible !important;
            }

            html:not(.fable-app-fullscreen) .st-key-concept_sidebar .concept-section-list {
                flex: 0 0 auto !important;
                justify-content: flex-start !important;
                gap: 12px !important;
                width: 100% !important;
                height: auto !important;
                min-height: 0 !important;
                margin: 0 !important;
                padding: 0 !important;
                transform: none !important;
                overflow: visible !important;
            }

            html:not(.fable-app-fullscreen) .st-key-concept_sidebar .concept-section-row {
                flex: 0 0 48px !important;
                height: 48px !important;
                min-height: 48px !important;
            }

            html:not(.fable-app-fullscreen) .st-key-concept_sidebar > [data-testid="stVerticalBlockBorderWrapper"]:has(.st-key-concept_blueprint_action),
            html:not(.fable-app-fullscreen) .st-key-concept_sidebar > [data-testid="stVerticalBlock"] > [data-testid="stVerticalBlockBorderWrapper"]:has(.st-key-concept_blueprint_action) {
                flex: 0 0 auto !important;
                height: auto !important;
                min-height: 0 !important;
                margin: 0 !important;
            }

            html:not(.fable-app-fullscreen) .st-key-concept_sidebar .st-key-concept_blueprint_action {
                position: static !important;
                inset: auto !important;
                width: 100% !important;
                margin: 0 !important;
                padding: 0 !important;
                transform: none !important;
            }

            html:not(.fable-app-fullscreen) .st-key-concept_sidebar [data-testid="stElementContainer"]:has(.concept-spacing-end) {
                display: block !important;
                flex: 0 0 0px !important;
                width: 100% !important;
                height: 0 !important;
                min-height: 0 !important;
                margin: 0 !important;
                padding: 0 !important;
                overflow: hidden !important;
            }

            html:not(.fable-app-fullscreen) .st-key-concept_sidebar .concept-spacing-end {
                display: block !important;
                width: 100% !important;
                height: 0 !important;
                margin: 0 !important;
                padding: 0 !important;
            }
        }

        @media (max-width: 980px) {
            .st-key-concept_sidebar .concept-sidebar-heading {
                margin: 0 -12px !important;
                padding: 18px 12px 0 !important;
            }
        }
        """
        + "\n</style>",
        1,
    )
    st.markdown(
        concept_layout_styles,
        unsafe_allow_html=True,
    )
    # ========================================================
    # WORKSPACE
    # ========================================================

    with st.container(key="concept_workspace"):

        # TOP SECTION: THREE-STAGE JOURNEY

        with st.container(key="concept_workspace_top"):

            render_navigation("concept", back_page="intro")

            # Global progress advances only after the user accepts a Concept section.
            render_workflow_progress(
                active_step=1,
                completed_items=completed_sections,
                total_items=len(CONCEPT_SECTIONS),
            )
            render_workflow_progress_palette()

        sidebar_column, conversation_column = st.columns(
            [0.28, 0.72],
            gap="small",
        )

        with sidebar_column:

            with st.container(key="concept_sidebar"):

                st.html(
                    f"""
                    <div class="concept-sidebar-heading">
                        <div>
                            <div class="concept-eyebrow">STORY DEVELOPMENT · STEP ONE</div>
                            <div class="concept-sidebar-title">The Concept Outline</div>
                        </div>
                        <div class="concept-sidebar-count">
                            <span class="concept-sidebar-count-value">{completed_sections}/{len(CONCEPT_SECTIONS)}</span>
                        </div>
                    </div>
                    """
                )

                st.html(
                    f"""
                    <div class="concept-section-list">
                        {''.join(timeline_items)}
                    </div>
                    """
                )
                with st.container(key="concept_blueprint_action"):

                    blueprint_locked = concept.status != "Ready"

                    if blueprint_locked:
                        st.html(
                            f"""
                            <div class="fable-button {button_class(BUTTON_INACTIVE)}"
                                 aria-disabled="true">
                                <span class="fable-button__label">CONTINUE TO BLUEPRINT</span>
                                <span class="fable-button__lock" aria-label="Locked"></span>
                            </div>
                            """
                        )
                    else:
                        st.button(
                            "CONTINUE TO BLUEPRINT  →",
                            type="secondary",
                            use_container_width=True,
                            on_click=_continue_to_blueprint,
                        )

                st.html('<div class="concept-spacing-end" aria-hidden="true"></div>')

        with conversation_column:

            with st.container(key="concept_conversation"):

                render_coauthor_header(
                    wrapper_class="concept-conversation-heading",
                    show_description=False,
                    show_bios_tabs=True,
                )

                animate_latest_coauthor = st.session_state.pop(
                    "concept_coauthor_animate_latest", False
                )

                # The service keeps the full conversation context. The interface
                # renders its latest assistant reply, but section-update/tool
                # turns can contain an empty assistant message. Never pass an
                # empty string into the hidden typewriter surface.
                latest_assistant = next(
                    (item for item in reversed(messages) if item.role == "assistant"),
                    None,
                )
                if latest_assistant is None:
                    latest_assistant_message = (
                        "FABLE REALM SYSTEM READY. Enter your instruction to begin."
                    )
                else:
                    latest_assistant_message = str(
                        latest_assistant.content or ""
                    ).strip()
                    if not latest_assistant_message:
                        latest_assistant_message = (
                            "CONCEPT UPDATE SAVED.\n\n"
                            "Your latest detail is now part of the story. "
                            "What would you like to develop next?"
                        )

                startup_intro = (
                    COAUTHOR_STARTUP_MESSAGE
                    if st.session_state.pop(
                        "concept_coauthor_startup_intro_pending", False
                    )
                    else None
                )

                latest_assistant_hash = hashlib.sha1(
                    f"{len(messages)}:{latest_assistant_message}".encode("utf-8")
                ).hexdigest()[:12]

                user_message = render_coauthor_workspace(
                    message=latest_assistant_message,
                    message_id=f"concept-current-{latest_assistant_hash}",
                    intro_message=startup_intro,
                    command_key="concept",
                    command_placeholder="Write your message...",
                    command_label="USER INPUT TERMINAL · REV 1.0",
                    submit_label="SEND  ↵",
                    animate=animate_latest_coauthor,
                    min_height=0,
                    workspace_height=None,
                    command_height=86,
                )

        # Apply the global button standard to the Concept transition action.
        # Its wrapper above continues to control placement; buttons.py owns all
        # visual styling and interaction states.
        render_button_system(
            [
                {
                    "selector": (
                        ".st-key-concept_workspace "
                        ".st-key-concept_blueprint_action "
                        "[data-testid=stButton] button"
                    ),
                    "variant": BUTTON_GOLD_MOVING,
                }
            ],
            helper_key="concept_workspace_button_system",
        )

        # Keep the transition preloader in its existing hidden helper frame.
        with st.container(key="concept_button_border_helper"):
            # Co-Author input is rendered inside the BIOS panel; no separate chat input alignment is needed.

            # Install a delegated click listener in the hidden helper frame.
            # It paints the transition overlay before Streamlit starts rerunning.
            if concept.status == "Ready":
                components.html(
                    r"""
                    <script>
                    (() => {
                      const appDocument = (() => {
                        try { return window.parent.document; }
                        catch (error) { return document; }
                      })();
                      const appWindow = appDocument.defaultView || window;
                      const styleId = "fable-blueprint-transition-style";
                      const overlayId = "fable-blueprint-transition-overlay";
                      const buttonSelector =
                        ".st-key-concept_workspace .st-key-concept_blueprint_action button";

                      let transitionStyle = appDocument.getElementById(styleId);
                      if (!transitionStyle) {
                        transitionStyle = appDocument.createElement("style");
                        transitionStyle.id = styleId;
                        appDocument.head.appendChild(transitionStyle);
                      }
                      transitionStyle.textContent = `
                          #${overlayId} {
                            position: fixed;
                            inset: 0;
                            z-index: 1000002;
                            display: flex;
                            align-items: center;
                            justify-content: center;
                            box-sizing: border-box;
                            background: #080b11;
                            pointer-events: auto;
                          }
                          #${overlayId} .blueprint-transition-pill {
                            display: flex;
                            align-items: center;
                            justify-content: center;
                            gap: 9px;
                            box-sizing: border-box;
                            width: max-content;
                            max-width: calc(100vw - 32px);
                            padding: 8px 14px;
                            border: 1px solid rgba(214,183,126,.4);
                            border-radius: 999px;
                            background: rgba(12,16,23,.96);
                            box-shadow: 0 4px 15px rgba(0,0,0,.2);
                            color: #E0D6C4;
                          }
                          #${overlayId} .blueprint-transition-ring {
                            box-sizing: content-box;
                            flex: 0 0 14px;
                            width: 14px;
                            height: 14px;
                            border: 2px solid rgba(214,183,126,.25);
                            border-top-color: #D6B77E;
                            border-right-color: #D6B77E;
                            border-radius: 50%;
                            animation: fable-blueprint-transition-spin .8s linear infinite;
                          }
                          #${overlayId} .blueprint-transition-label {
                            color: #F1E6D2;
                            font: 12px/18px Georgia, serif;
                            white-space: nowrap;
                          }
                          @keyframes fable-blueprint-transition-spin {
                            to { transform: rotate(360deg); }
                          }
                          body.fable-blueprint-transition .st-key-app_nav_home,
                          body.fable-blueprint-transition .st-key-app_nav_back {
                            display: none !important;
                          }
                          body.fable-blueprint-transition [data-testid="stSpinner"] {
                            display: none !important;
                          }
                          body.fable-blueprint-transition .st-key-app_fullscreen_control,
                          body.fable-blueprint-transition .st-key-app_refresh_button {
                            position: fixed !important;
                            z-index: 1000003 !important;
                          }
                        `;

                      const previousClickHandler =
                        appDocument.__fableBlueprintTransitionClickHandler;
                      if (previousClickHandler) {
                        appDocument.removeEventListener("click", previousClickHandler, true);
                      }

                      const transitionClickHandler = (event) => {
                        const clicked = event.target?.closest?.(buttonSelector);
                        if (!clicked || clicked.disabled) return;
                        if (appDocument.getElementById(overlayId)) return;

                        const overlay = appDocument.createElement("div");
                        overlay.id = overlayId;
                        overlay.setAttribute("role", "status");
                        overlay.setAttribute("aria-live", "polite");
                        overlay.innerHTML = `
                          <div class="blueprint-transition-pill">
                            <span class="blueprint-transition-ring" aria-hidden="true"></span>
                            <span class="blueprint-transition-label">Generating your Story Blueprint...</span>
                          </div>
                        `;
                        appDocument.body.classList.add("fable-blueprint-transition");
                        appDocument.body.appendChild(overlay);

                      };

                      appDocument.__fableBlueprintTransitionClickHandler = transitionClickHandler;
                      appDocument.addEventListener("click", transitionClickHandler, true);
                    })();
                    </script>
                    """,
                    width=1,
                    height=1,
                    scrolling=False,
                )

        if user_message:

            try:
                services["concept_service"].process_message(
                    project_id=project_id,
                    user_message=user_message,
                    model=DEFAULT_MODEL,
                    user_id=user_id,
                )
                st.session_state["concept_coauthor_animate_latest"] = True

                st.rerun()

            except Exception as error:
                st.error(f"Could not process your message: {error}")


    _signal_concept_render_ready()
