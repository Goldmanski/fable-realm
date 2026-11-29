from uuid import uuid4
from html import escape
from pathlib import Path
import base64

import streamlit as st

from src.fable_realm.ui.navigation import render_navigation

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
        color: #D5B77F;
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

    project_id = st.session_state.get("concept_project_id")

    workspace_active = st.session_state.get(
        "concept_workspace_active",
        False,
    )

    # ========================================================
    # CONCEPT INTRODUCTION
    # ========================================================

    if not workspace_active:

        background_image = load_concept_background()

        if background_image:

            background = (
                "linear-gradient("
                "rgba(8, 10, 15, 0.35), "
                "rgba(8, 10, 15, 0.45)"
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

            .concept-fullscreen-route {{
                position: fixed;
                inset: 0;
                z-index: 0;
                width: 100vw;
                height: 100vh;
                pointer-events: none;
                overflow: hidden;
            }}

            .concept-fullscreen-route svg {{
                display: block;
                width: 100%;
                height: 100%;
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
                    background 0.2s ease !important;
            }}

            .st-key-concept_intro_back_button button:hover {{
                color: #E3C995 !important;
                border-color: #D6B77E !important;
                background: rgba(184, 154, 98, 0.12) !important;

                transform: none !important;
                filter: none !important;
                box-shadow: none !important;
            }}

            /* ============================================================
               ANIMATED ROUTE ON THE FULLSCREEN TREASURE MAP
               ============================================================ */

                .concept-map-route-base {{
                fill: none;
                stroke: rgba(20, 17, 12, 0.82);
                stroke-width: 7;
                stroke-dasharray: 4 12;
                stroke-linecap: round;
                stroke-linejoin: round;
            }}

            .concept-map-route-future-glow,
            .concept-map-route-future {{
                fill: none;
                stroke-linecap: round;
                stroke-linejoin: round;
                stroke-dasharray: 1000;
                stroke-dashoffset: 1000;
                animation: conceptMapFutureLoop 7s ease-in-out infinite;
            }}

            .concept-map-route-future-glow {{
                stroke: rgba(255, 174, 55, 0.85);
                stroke-width: 18;
                opacity: 0.7;
                filter: blur(7px);
            }}

            .concept-map-route-future {{
                stroke: #FFE0A0;
                stroke-width: 4;
                filter: drop-shadow(0 0 7px rgba(255, 174, 55, 1));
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

            @keyframes conceptMapFutureLoop {{
                0%, 8% {{
                    stroke-dashoffset: 1000;
                    opacity: 0.2;
                }}

                72%, 88% {{
                    stroke-dashoffset: 0;
                    opacity: 1;
                }}

                100% {{
                    stroke-dashoffset: 1000;
                    opacity: 0.2;
                }}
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

            /* MOVE CARDS BELOW THE MAP ROUTE */

            .concept-process-area {{
                transform: translateY(112px);
            }}

            .st-key-concept_start_button {{
                transform: translateY(112px);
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

            /* ACTIVE CARD - CONCEPT */

            .concept-process-card.active {{
                height: 285px;
                min-height: 285px;
                max-height: 285px;
                overflow: hidden;

                background: rgba(35, 31, 24, 0.48);
                border-color: rgba(214,183,126,0.78);
                box-shadow: 0 0 18px rgba(214,183,126,0.10);
            }}

            .concept-process-card.active:hover {{
                background: rgba(35, 31, 24, 0.60);
            }}

            /* INACTIVE CARDS */

            .concept-process-card:not(.active) {{
                background: rgba(8, 11, 17, 0.54);
                border-color: rgba(255,255,255,0.10);
                box-shadow: 0 8px 28px rgba(0,0,0,0.20);
            }}

            .concept-process-card:not(.active):hover {{
                background: rgba(15, 17, 22, 0.64);
            }}

            /* NUMBER */

            .concept-process-number {{
                color: #D6B77E;
                font-family: Georgia, serif;
                font-size: 54px;
                font-weight: 400;
                line-height: 1;
                margin-bottom: 22px;
                text-shadow: 0 2px 12px rgba(0,0,0,0.45);
                transition: transform 0.25s ease;
            }}

            .concept-process-card:not(.active) .concept-process-number {{
                color: rgba(224,214,196,0.38);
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
                color: rgba(241,230,210,0.48);
            }}

            .concept-process-card.active .concept-process-title {{
                margin-bottom: 8px;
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
                background: rgba(180,170,150,0.28);
            }}

            .concept-process-card:hover .concept-process-rule {{
                width: 76px;
            }}

            /* DESCRIPTION - INACTIVE CARDS */

            .concept-process-description {{
                max-width: 285px;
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

            .concept-process-card:not(.active) .concept-process-description {{
                color: rgba(208,203,194,0.62);
            }}

            .concept-process-card:not(.active):hover .concept-process-description {{
                opacity: 1;
                visibility: visible;
                max-height: 90px;
                margin-top: 2px;
                transform: translateY(0);
            }}

            /* ACTIVE CARD DESCRIPTION - DOES NOT CHANGE CARD HEIGHT */

            .concept-process-card.active .concept-process-description {{
                position: absolute;
                left: 50%;
                bottom: 24px;

                width: calc(100% - 56px);
                max-width: 285px;
                margin: 0;

                opacity: 0;
                visibility: hidden;
                max-height: 0;

                transform: translate(-50%, 7px);
            }}

            /* ACTIVE CARD HOVER - MOVE HEADING UP */

            .concept-process-card.active:hover .concept-process-number,
            .concept-process-card.active:hover .concept-process-title,
            .concept-process-card.active:hover .concept-process-current,
            .concept-process-card.active:hover .concept-process-rule {{
                transform: translateY(-38px);
            }}

            /* ACTIVE CARD HOVER - REVEAL DESCRIPTION */

            .concept-process-card.active:hover .concept-process-description {{
                opacity: 1;
                visibility: visible;
                max-height: 76px;
                margin: 0;
                transform: translate(-50%, 0);
            }}

            /* MOBILE */

            @media (max-width: 800px) {{

                .concept-process-area,
                .st-key-concept_start_button {{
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
                    font-size: 42px;
                    margin-bottom: 13px;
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

            /* BEGIN YOUR STORY BUTTON - MATCHES HOME */

            .st-key-concept_start_button button {{
                background: linear-gradient(135deg, #D6B77E, #A7834A) !important;
                color: #17130D !important;
                border: 1px solid #D6B77E !important;
                border-radius: 7px !important;
                min-height: 52px;
                font-size: 15px;
                font-weight: 700;
                letter-spacing: 1px;
            }}

            .st-key-concept_start_button button:hover {{
                background: #E3C995 !important;
                border-color: #E3C995 !important;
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

                .st-key-concept_start_button {{
                    width: 100%;
                }}

            }}

            </style>
            """
        )

        # INTRODUCTION SCREEN

        with st.container(key="concept_start_screen"):

            # FULLSCREEN ROUTE OVER THE BACKGROUND MAP

            st.html("""
            <div class="concept-fullscreen-route">
                <svg viewBox="0 0 1675 939" preserveAspectRatio="none" aria-hidden="true">
                    <path class="concept-map-route-base"
                        d="M 230 360 C 285 360 315 365 365 340 S 445 300 520 300 S 610 330 670 350 S 760 365 830 330 S 905 285 980 300 S 1080 330 1160 355 S 1240 375 1300 340 S 1370 285 1450 285" />

                    <path class="concept-map-route-future-glow" pathLength="1000"
                        d="M 520 300 S 610 330 670 350 S 760 365 830 330 S 905 285 980 300 S 1080 330 1160 355 S 1240 375 1300 340 S 1370 285 1450 285" />

                    <path class="concept-map-route-future" pathLength="1000"
                        d="M 520 300 S 610 330 670 350 S 760 365 830 330 S 905 285 980 300 S 1080 330 1160 355 S 1240 375 1300 340 S 1370 285 1450 285" />

                    <circle class="concept-map-marker-halo" cx="230" cy="360" r="13" />
                    <circle class="concept-map-marker completed" cx="230" cy="360" r="7" />
                    <text class="concept-map-label completed" x="230" y="407">GET STARTED</text>

                    <circle class="concept-map-marker-pulse" cx="520" cy="300" r="10" />
                    <circle class="concept-map-marker-halo" cx="520" cy="300" r="15" />
                    <circle class="concept-map-marker active" cx="520" cy="300" r="7" />
                    <text class="concept-map-label active" x="520" y="270">CONCEPT</text>

                    <circle class="concept-map-marker-halo" cx="880" cy="295" r="13" />
                    <circle class="concept-map-marker" cx="880" cy="295" r="7" />
                    <text class="concept-map-label" x="880" y="340">BLUEPRINT</text>

                    <circle class="concept-map-marker-halo" cx="1160" cy="355" r="13" />
                    <circle class="concept-map-marker" cx="1160" cy="355" r="7" />
                    <text class="concept-map-label" x="1160" y="402">STORYTELLING STUDIO</text>

                    <circle class="concept-map-marker-halo" cx="1450" cy="285" r="13" />
                    <circle class="concept-map-marker" cx="1450" cy="285" r="7" />
                    <text class="concept-map-label" x="1450" y="255">FINAL STORY</text>
                </svg>
            </div>
            """)

            render_navigation("journey")

            # PROCESS CARDS

            st.html("""
            <div class="concept-process-area">

                <div class="concept-process-steps">

                    <div class="concept-process-card active">
                        <div class="concept-process-number">01</div>
                        <div class="concept-process-title">CONCEPT</div>
                        <div class="concept-process-current">
                            <span class="concept-process-current-dot"></span>
                            YOU ARE HERE
                        </div>
                        <div class="concept-process-rule"></div>
                        <div class="concept-process-description">
                            Develop your story idea and discover its world,
                            characters and central conflict through conversation.
                        </div>
                    </div>

                    <div class="concept-process-card">
                        <div class="concept-process-number">02</div>
                        <div class="concept-process-title">BLUEPRINT</div>
                        <div class="concept-process-rule"></div>
                        <div class="concept-process-description">
                            Shape your ideas into a structured story plan,
                            refine the details and approve the direction.
                        </div>
                    </div>

                    <div class="concept-process-card">
                        <div class="concept-process-number">03</div>
                        <div class="concept-process-title">STUDIO</div>
                        <div class="concept-process-rule"></div>
                        <div class="concept-process-description">
                            Bring the story to life with chapters, scenes,
                            illustrations and creative editing tools.
                        </div>
                    </div>

                </div>

            </div>
            """)

            # BEGIN YOUR STORY - SAME COLUMN LAYOUT AS HOME

            left, center, right = st.columns([1, 1.3, 1])

            with center:

                if st.button(
                    "BEGIN YOUR STORY  →",
                    key="concept_start_button",
                    use_container_width=True,
                ):

                    try:

                        if st.session_state.get("concept_project_id") is None:

                            create_concept_project(
                                services=services,
                                user_id=user_id,
                            )

                        st.session_state["concept_workspace_active"] = True

                        st.rerun()

                    except Exception as error:
                        st.error(f"Could not create the project: {error}")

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
        return

    # ========================================================
    # AUTOMATICALLY START CONVERSATION
    # ========================================================

    if not messages:

        try:

            with st.spinner("Preparing your creative space..."):

                services["concept_service"].start_conversation(
                    project_id=project_id,
                    model=DEFAULT_MODEL,
                    user_id=user_id,
                )

            st.rerun()

        except Exception as error:
            st.error(f"Could not start the conversation: {error}")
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
            status_icon = "●"
            progress_width = 50

        else:
            status_class = "empty"
            status_label = "NOT STARTED"
            status_icon = "○"
            progress_width = 0

        overview_content = format_html_value(section.value)

        if not overview_content:
            overview_content = "Not collected yet."

        timeline_items.append(
            f"""
            <div class="concept-timeline-item {status_class}">

                <div class="concept-timeline-meta">
                    <span class="concept-timeline-number">{index:02d}</span>
                    <span class="concept-timeline-status-icon">{status_icon}</span>
                </div>

                <div class="concept-timeline-track">
                    <div
                        class="concept-timeline-fill"
                        style="width: {progress_width}%;"
                    ></div>
                </div>

                <div class="concept-timeline-label">
                    {escape(label)}
                </div>

                <div class="concept-timeline-overview">
                    <div class="concept-timeline-overview-header">
                        <div class="concept-timeline-overview-title">
                            {escape(label)}
                        </div>
                        <div class="concept-timeline-overview-status">
                            {status_label}
                        </div>
                    </div>

                    <div class="concept-timeline-overview-content">
                        {overview_content}
                    </div>
                </div>

            </div>
            """
        )

    progress_percent = completed_sections / len(CONCEPT_SECTIONS) * 100

    # ========================================================
    # CUSTOM STYLING
    # ========================================================

    st.html("""
    <style>

    /* APPLICATION BACKGROUND */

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

    /* FULLSCREEN WORKSPACE */

    .st-key-concept_workspace {
        position: fixed !important;
        top: 0 !important;
        left: 0 !important;
        width: 100vw !important;
        height: 100vh !important;
        max-height: 100vh !important;
        box-sizing: border-box !important;
        padding: 28px clamp(28px, 4vw, 68px) 18px !important;
        overflow: hidden !important;
        background: #080b11;
        z-index: 1;
    }

    .st-key-concept_workspace > [data-testid="stVerticalBlock"] {
        display: flex !important;
        flex-direction: column !important;
        height: 100% !important;
        min-height: 0 !important;
        gap: 0 !important;
        overflow: visible !important;
    }

    /* TOP SECTION */

    .st-key-concept_workspace_top {
        position: relative !important;
        z-index: 50;
        flex: 0 0 38vh !important;
        height: 38vh !important;
        max-height: 38vh !important;
        min-height: 0 !important;
        padding: 0 0 15px !important;
        box-sizing: border-box !important;
        background: #080b11;
        overflow: visible !important;
    }

    .st-key-concept_workspace_top > [data-testid="stVerticalBlock"],
    .st-key-concept_workspace_top [data-testid="stElementContainer"] {
        overflow: visible !important;
    }

    .st-key-concept_workspace_top > [data-testid="stVerticalBlock"] {
        gap: 0 !important;
    }

    /* TOP BAR */

    .concept-workspace-brand {
        color: #D6B77E;
        font-family: Georgia, serif;
        font-size: 17px;
        letter-spacing: 4px;
        margin-top: 5px;
    }

    .st-key-concept_workspace_back_button {
        display: flex !important;
        justify-content: flex-end !important;
    }

    .st-key-concept_workspace_back_button button {
        width: auto !important;
        min-height: 42px !important;
        padding: 10px 14px !important;
        background: rgba(8, 10, 15, 0.25) !important;
        color: #D6B77E !important;
        border: 1px solid rgba(184,154,98,0.35) !important;
        border-radius: 6px !important;
        font-size: 12px !important;
        font-weight: 600 !important;
        letter-spacing: 1px !important;
        white-space: nowrap !important;
        box-shadow: none !important;
        transition:
            color 0.2s ease,
            border-color 0.2s ease,
            background 0.2s ease !important;
    }

    .st-key-concept_workspace_back_button button:hover {
        color: #E3C995 !important;
        border-color: #D6B77E !important;
        background: rgba(184,154,98,0.12) !important;
        transform: none !important;
        filter: none !important;
        box-shadow: none !important;
    }

    /* THREE MAIN STORY STAGES */

    .concept-stage-flow {
        position: relative;
        width: 100%;
        margin: 25px 0 23px;
        padding: 0 12px;
        box-sizing: border-box;
    }

    .concept-stage-direction {
        position: relative;
        height: 15px;
        margin: 0 16.5% 8px;
    }

    .concept-stage-direction-line {
        position: absolute;
        top: 7px;
        left: 0;
        right: 0;
        height: 1px;
        background: linear-gradient(
            90deg,
            rgba(214,183,126,0.55),
            rgba(214,183,126,0.24) 55%,
            rgba(255,255,255,0.12)
        );
    }

    .concept-stage-direction-line::after {
        content: "";
        position: absolute;
        right: 0;
        top: -4px;
        width: 8px;
        height: 8px;
        border-top: 1px solid rgba(214,183,126,0.45);
        border-right: 1px solid rgba(214,183,126,0.45);
        transform: rotate(45deg);
    }

    .concept-stage-list {
        display: grid;
        grid-template-columns: repeat(3, minmax(0, 1fr));
        gap: 18px;
        width: 100%;
    }

    .concept-stage {
        min-width: 0;
        display: flex;
        align-items: baseline;
        justify-content: center;
        gap: 12px;
        text-align: center;
        padding: 8px 12px 10px;
        border-bottom: 1px solid rgba(255,255,255,0.10);
        color: rgba(224,214,196,0.38);
        transition:
            color 0.25s ease,
            border-color 0.25s ease,
            background 0.25s ease;
    }

    .concept-stage.active {
        color: #F1E6D2;
        border-bottom-color: rgba(214,183,126,0.75);
        background: linear-gradient(
            180deg,
            rgba(214,183,126,0.08),
            rgba(214,183,126,0.015)
        );
    }

    .concept-stage-number {
        font-family: Georgia, serif;
        font-size: 19px;
        font-weight: 400;
        letter-spacing: 0.5px;
        color: inherit;
        white-space: nowrap;
    }

    .concept-stage-name {
        font-family: Georgia, serif;
        font-size: 16px;
        font-weight: 600;
        letter-spacing: 1.5px;
        color: inherit;
        white-space: nowrap;
    }

    .concept-stage.active .concept-stage-number,
    .concept-stage.active .concept-stage-name {
        color: #D6B77E;
        text-shadow: 0 0 14px rgba(214,183,126,0.12);
    }

    .concept-stage-state {
        display: block;
        margin-top: 4px;
        color: rgba(214,183,126,0.82);
        font-size: 9px;
        font-weight: 700;
        letter-spacing: 1.6px;
        text-align: center;
    }

    .concept-stage:not(.active) .concept-stage-state {
        color: rgba(224,214,196,0.27);
    }

    /* SEVEN-SECTION TIMELINE */

    .concept-timeline-wrap {
        position: relative;
        z-index: 60;
        width: 100%;
        margin-top: 2px;
        padding: 0 0 13px;
        border-bottom: 1px solid rgba(214,183,126,0.16);
        overflow: visible !important;
    }

    .concept-timeline {
        display: grid;
        grid-template-columns: repeat(7, minmax(0, 1fr));
        gap: 16px;
        width: 100%;
        overflow: visible !important;
    }

    .concept-timeline-item {
        position: relative;
        min-width: 0;
        padding: 5px 6px 8px;
        border-radius: 5px;
        cursor: default;
        transition: background 0.2s ease;
    }

    .concept-timeline-item:hover {
        background: rgba(214,183,126,0.045);
        z-index: 150;
    }

    .concept-timeline-meta {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 6px;
        margin-bottom: 10px;
    }

    .concept-timeline-number {
        color: #88847D;
        font-family: Georgia, serif;
        font-size: 11px;
        letter-spacing: 1px;
    }

    .concept-timeline-status-icon {
        color: #777B82;
        font-size: 12px;
        line-height: 1;
    }

    .concept-timeline-item.accepted .concept-timeline-status-icon {
        color: #D6B77E;
    }

    .concept-timeline-item.review .concept-timeline-status-icon {
        color: #B89A62;
    }

    .concept-timeline-track {
        height: 4px;
        width: 100%;
        border-radius: 10px;
        overflow: hidden;
        background: rgba(255,255,255,0.11);
        margin-bottom: 11px;
    }

    .concept-timeline-fill {
        height: 100%;
        border-radius: 10px;
        background: linear-gradient(90deg, #A7834A, #D6B77E);
        transition: width 0.3s ease;
    }

    .concept-timeline-label {
        color: #AAA49A;
        font-family: Georgia, serif;
        font-size: 11px;
        font-weight: 600;
        line-height: 1.4;
        letter-spacing: 0.45px;
        text-transform: uppercase;
        overflow-wrap: anywhere;
        transition: color 0.2s ease;
    }

    .concept-timeline-item.accepted .concept-timeline-label,
    .concept-timeline-item.review .concept-timeline-label {
        color: #D6C6A8;
    }

    .concept-timeline-item:hover .concept-timeline-label {
        color: #E3C995;
    }

    /* TIMELINE SECTION OVERVIEW */

    .concept-timeline-overview {
        position: absolute;
        top: calc(100% + 7px);
        left: 50%;
        width: min(310px, 34vw);
        box-sizing: border-box;
        padding: 16px 17px;
        background: rgba(17,21,29,0.99);
        border: 1px solid rgba(214,183,126,0.48);
        border-radius: 8px;
        box-shadow: 0 12px 32px rgba(0,0,0,0.55);
        backdrop-filter: blur(8px);
        opacity: 0;
        visibility: hidden;
        pointer-events: none;
        max-height: 220px;
        overflow-y: auto;
        transform: translate(-50%, 7px);
        transition:
            opacity 0.2s ease,
            transform 0.2s ease,
            visibility 0.2s ease;
        z-index: 300;
    }

    .concept-timeline-item:hover .concept-timeline-overview {
        opacity: 1;
        visibility: visible;
        pointer-events: auto;
        transform: translate(-50%, 0);
    }

    .concept-timeline-item:first-child .concept-timeline-overview {
        left: 0;
        transform: translateY(7px);
    }

    .concept-timeline-item:first-child:hover .concept-timeline-overview {
        transform: translateY(0);
    }

    .concept-timeline-item:last-child .concept-timeline-overview {
        left: auto;
        right: 0;
        transform: translateY(7px);
    }

    .concept-timeline-item:last-child:hover .concept-timeline-overview {
        transform: translateY(0);
    }

    .concept-timeline-overview-header {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 12px;
        padding-bottom: 11px;
        margin-bottom: 11px;
        border-bottom: 1px solid rgba(214,183,126,0.18);
    }

    .concept-timeline-overview-title {
        color: #F1E6D2;
        font-family: Georgia, serif;
        font-size: 16px;
        font-weight: 600;
    }

    .concept-timeline-overview-status {
        color: #96918A;
        font-size: 9px;
        font-weight: 700;
        letter-spacing: 0.8px;
        white-space: nowrap;
    }

    .concept-timeline-item.accepted .concept-timeline-overview-status {
        color: #D6B77E;
    }

    .concept-timeline-item.review .concept-timeline-overview-status {
        color: #C5A66F;
    }

    .concept-timeline-overview-content {
        color: #C8C1B6;
        font-family: Georgia, serif;
        font-size: 13px;
        line-height: 1.75;
        overflow-wrap: anywhere;
    }

    .concept-timeline-progress-note {
        color: #96918A;
        font-family: Georgia, serif;
        font-size: 11px;
        letter-spacing: 0.5px;
        padding-top: 9px;
    }

    /* READY STATE */

    .concept-ready {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 20px;
        padding: 10px 14px;
        margin-top: 10px;
        background: rgba(184,154,98,0.08);
        border: 1px solid rgba(184,154,98,0.30);
        border-radius: 7px;
    }

    .concept-ready-title {
        color: #D7BD8D;
        font-family: Georgia, serif;
        font-weight: 600;
        font-size: 14px;
    }

    .concept-ready-description {
        color: #AAA49A;
        font-family: Georgia, serif;
        font-size: 11px;
        line-height: 1.5;
    }

    .st-key-concept_blueprint_action button {
        min-height: 42px !important;
        padding: 8px 15px !important;
        background: linear-gradient(135deg, #D6B77E, #A7834A) !important;
        color: #17130D !important;
        border: 1px solid #D6B77E !important;
        border-radius: 7px !important;
        font-family: Georgia, serif !important;
        font-size: 12px !important;
        font-weight: 700 !important;
        letter-spacing: 0.5px !important;
    }

    .st-key-concept_blueprint_action button:hover {
        background: #E3C995 !important;
        border-color: #E3C995 !important;
    }

    /* CHAT HISTORY */

    .st-key-concept_chat_history {
        height: calc(62vh - 115px) !important;
        min-height: 250px !important;
        max-height: 560px !important;
        overflow-y: auto !important;
        box-sizing: border-box;
        padding: 17px 19px !important;
        border: 1px solid rgba(214,183,126,0.14);
        border-radius: 9px;
        background: rgba(12,15,21,0.35);
        scrollbar-color: rgba(184,154,98,0.45) transparent;
        scrollbar-width: thin;
    }

    .st-key-concept_chat_history > [data-testid="stVerticalBlock"] {
        gap: 10px;
    }

    [data-testid="stChatMessage"] {
        background: #10141B;
        border: 1px solid rgba(214,183,126,0.16);
        border-radius: 10px;
        padding: 18px 21px;
        margin-bottom: 12px;
        transition:
            border-color 0.2s ease,
            background 0.2s ease;
    }

    [data-testid="stChatMessage"]:hover {
        border-color: rgba(214,183,126,0.30);
        background: #121720;
    }

    [data-testid="stChatMessage"] p {
        color: #E0D6C4;
        font-family: Georgia, serif;
        font-size: 15px;
        line-height: 1.75;
    }

    [data-testid="stChatMessage"] [data-testid="chatAvatarIcon-assistant"] {
        background: #D6B77E;
        color: #17130D;
        border-radius: 7px;
    }

    [data-testid="stChatMessage"] [data-testid="chatAvatarIcon-user"] {
        background: rgba(184,154,98,0.20);
        color: #D6B77E;
        border-radius: 7px;
    }

    /* CHAT INPUT */

    [data-testid="stChatInput"] {
        border: 1px solid rgba(184,154,98,0.38);
        border-radius: 9px;
        background: #10141B;
        box-shadow: none;
        margin-top: 10px;
    }

    [data-testid="stChatInput"]:focus-within {
        border-color: #B89A62;
        box-shadow: 0 0 0 1px rgba(184,154,98,0.15);
    }

    [data-testid="stChatInput"] textarea {
        color: #E0D6C4;
        font-family: Georgia, serif;
        font-size: 14px;
    }

    [data-testid="stChatInput"] textarea::placeholder {
        color: #888890;
    }

    /* RESPONSIVE */

    @media (max-width: 1100px) {

        .concept-stage-list {
            gap: 8px;
        }

        .concept-stage {
            gap: 8px;
            padding-left: 5px;
            padding-right: 5px;
        }

        .concept-stage-name {
            font-size: 14px;
        }

        .concept-timeline {
            gap: 8px;
        }

        .concept-timeline-label {
            font-size: 9px;
            letter-spacing: 0.2px;
        }

    }

    @media (max-width: 700px) {

        .st-key-concept_workspace {
            position: relative !important;
            width: 100% !important;
            height: auto !important;
            max-height: none !important;
            min-height: 100vh !important;
            padding: 22px 18px 24px !important;
            overflow: visible !important;
        }

        .st-key-concept_workspace > [data-testid="stVerticalBlock"] {
            height: auto !important;
            min-height: 0 !important;
            overflow: visible !important;
        }

        .st-key-concept_workspace_top {
            height: auto !important;
            max-height: none !important;
            min-height: 0 !important;
            flex: 0 0 auto !important;
            overflow: visible !important;
        }

        .concept-stage-flow {
            margin: 22px 0 18px;
            padding: 0;
        }

        .concept-stage-direction {
            margin-left: 16%;
            margin-right: 16%;
        }

        .concept-stage-list {
            gap: 4px;
        }

        .concept-stage {
            flex-direction: column;
            align-items: center;
            gap: 4px;
            padding: 6px 2px 8px;
        }

        .concept-stage-number {
            font-size: 15px;
        }

        .concept-stage-name {
            font-size: 10px;
            letter-spacing: 0.5px;
        }

        .concept-stage-state {
            font-size: 7px;
            letter-spacing: 0.5px;
        }

        .concept-timeline-scroll {
            overflow-x: auto;
            overflow-y: visible;
            padding-bottom: 8px;
        }

        .concept-timeline {
            min-width: 850px;
        }

        .concept-timeline-overview {
            width: 260px;
        }

        .st-key-concept_chat_history {
            height: 430px !important;
            min-height: 300px !important;
            max-height: none !important;
        }

    }

    </style>
    """)

    # ========================================================
    # WORKSPACE
    # ========================================================

    with st.container(key="concept_workspace"):

        # TOP SECTION: BRAND, THREE-STAGE JOURNEY AND TIMELINE

        with st.container(key="concept_workspace_top"):

            render_navigation("journey", context_action="introduction")

            # THREE MAIN STAGES WITH DIRECTION ARROW

            st.html("""
            <div class="concept-stage-flow">

                <div class="concept-stage-direction">
                    <div class="concept-stage-direction-line"></div>
                </div>

                <div class="concept-stage-list">

                    <div class="concept-stage active">
                        <div>
                            <span class="concept-stage-number">01</span>
                            <span class="concept-stage-name">CONCEPT</span>
                            <span class="concept-stage-state">YOU ARE HERE</span>
                        </div>
                    </div>

                    <div class="concept-stage">
                        <div>
                            <span class="concept-stage-number">02</span>
                            <span class="concept-stage-name">BLUEPRINT</span>
                            <span class="concept-stage-state">UPCOMING</span>
                        </div>
                    </div>

                    <div class="concept-stage">
                        <div>
                            <span class="concept-stage-number">03</span>
                            <span class="concept-stage-name">STUDIO</span>
                            <span class="concept-stage-state">UPCOMING</span>
                        </div>
                    </div>

                </div>

            </div>
            """)

            # SEVEN-SECTION TIMELINE

            st.html(
                f"""
                <div class="concept-timeline-wrap">
                    <div class="concept-timeline">
                        {''.join(timeline_items)}
                    </div>
                </div>
                """
            )

            # COMPACT PROGRESS INDICATOR

            st.html(
                f"""
                <div class="concept-timeline-progress-note">
                    {completed_sections} / {len(CONCEPT_SECTIONS)} SECTIONS CONFIRMED
                    &nbsp;·&nbsp; {progress_percent:.0f}% COMPLETE
                </div>
                """
            )

            # CONTINUE TO BLUEPRINT WHEN THE CONCEPT IS READY

            if concept.status == "Ready":

                with st.container(key="concept_blueprint_action"):

                    if st.button(
                        "CONTINUE TO STORY BLUEPRINT  →",
                        use_container_width=True,
                    ):

                        st.session_state["current_page"] = "blueprint"
                        st.rerun()

        # CHAT HISTORY - ONLY THIS AREA SCROLLS

        with st.container(
            height=450,
            border=False,
            key="concept_chat_history",
        ):

            for message in messages:

                with st.chat_message(message.role):
                    st.markdown(message.content)

        # CHAT INPUT

        user_message = st.chat_input(
            "Share your thoughts about the story..."
        )

        if user_message:

            try:

                with st.spinner("Thinking..."):

                    services["concept_service"].process_message(
                        project_id=project_id,
                        user_message=user_message,
                        model=DEFAULT_MODEL,
                        user_id=user_id,
                    )

                st.rerun()

            except Exception as error:
                st.error(f"Could not process your message: {error}")