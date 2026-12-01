from uuid import uuid4
from html import escape
from pathlib import Path
import base64

import streamlit as st
import streamlit.components.v1 as components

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


# ============================================================
# LOCAL GOLD BORDER REFLECTION FOR TRANSITION BUTTONS
# ============================================================

GOLD_BUTTON_BORDER_RUNTIME_JS = r"""
(() => {
    try {
        const parentWindow = window.parent;
        const parentDocument = parentWindow.document;
        const selector = document.body?.dataset?.buttonSelector;
        if (!selector) return;

        // Remove the obsolete document-wide SVG overlay used by an earlier
        // implementation. The current effect lives inside each real button.
        const legacyControllerKey = "__fableGoldButtonBorderController";
        const legacyController = parentWindow[legacyControllerKey];
        if (legacyController && typeof legacyController.destroy === "function") {
            legacyController.destroy();
        }
        try {
            delete parentWindow[legacyControllerKey];
        } catch (error) {
            parentWindow[legacyControllerKey] = null;
        }
        parentDocument.getElementById("fable-realm-gold-button-border-overlay")?.remove();
        parentDocument.querySelectorAll("[id^='fable-gold-border-']").forEach((node) => {
            node.remove();
        });

        const svgNamespace = "http://www.w3.org/2000/svg";
        const reducedMotion = parentWindow.matchMedia(
            "(prefers-reduced-motion: reduce)"
        ).matches;

        let currentButton = null;
        let borderSvg = null;
        let borderPath = null;
        let borderAnimation = null;
        let resizeObserver = null;
        let lastWidth = 0;
        let lastHeight = 0;

        const removeCurrentBorder = () => {
            if (borderAnimation) {
                borderAnimation.cancel();
                borderAnimation = null;
            }
            if (resizeObserver) {
                resizeObserver.disconnect();
                resizeObserver = null;
            }
            if (borderSvg) {
                borderSvg.remove();
                borderSvg = null;
            }
            borderPath = null;
            currentButton = null;
            lastWidth = 0;
            lastHeight = 0;
        };

        const startBorderAnimation = () => {
            if (!borderPath || !currentButton || currentButton.disabled || reducedMotion || borderAnimation) {
                return;
            }
            borderAnimation = borderPath.animate(
                [
                    { strokeDashoffset: "0" },
                    { strokeDashoffset: "-1000" }
                ],
                {
                    duration: 5200,
                    iterations: Infinity,
                    easing: "linear"
                }
            );
        };

        const updateBorderGeometry = () => {
            if (!currentButton || !currentButton.isConnected || !borderSvg) return;

            const width = Math.round(currentButton.clientWidth);
            const height = Math.round(currentButton.clientHeight);
            if (width < 4 || height < 4 || (width === lastWidth && height === lastHeight)) {
                return;
            }
            lastWidth = width;
            lastHeight = height;

            if (borderAnimation) {
                borderAnimation.cancel();
                borderAnimation = null;
            }
            borderSvg.replaceChildren();

            const computedStyle = parentWindow.getComputedStyle(currentButton);
            const borderRadius = Number.parseFloat(computedStyle.borderTopLeftRadius) || 7;
            const inset = 0.8;
            const left = inset;
            const top = inset;
            const right = width - inset;
            const bottom = height - inset;
            const radius = Math.max(2, Math.min(borderRadius - inset, height / 2 - inset));

            // A true rounded-rectangle path: the highlight follows all four
            // edges and corners instead of orbiting around its own tiny box.
            const pathData = [
                `M ${left + radius} ${top}`,
                `H ${right - radius}`,
                `Q ${right} ${top} ${right} ${top + radius}`,
                `V ${bottom - radius}`,
                `Q ${right} ${bottom} ${right - radius} ${bottom}`,
                `H ${left + radius}`,
                `Q ${left} ${bottom} ${left} ${bottom - radius}`,
                `V ${top + radius}`,
                `Q ${left} ${top} ${left + radius} ${top}`,
                "Z"
            ].join(" ");

            const path = parentDocument.createElementNS(svgNamespace, "path");
            path.setAttribute("d", pathData);
            path.setAttribute("fill", "none");
            path.setAttribute("stroke", "#FFF2D2");
            path.setAttribute("stroke-width", "1.45");
            path.setAttribute("stroke-opacity", "0.94");
            path.setAttribute("stroke-linecap", "round");
            path.setAttribute("stroke-linejoin", "round");
            path.setAttribute("pathLength", "1000");
            path.setAttribute("stroke-dasharray", "82 918");
            path.style.filter = "drop-shadow(0 0 2.4px rgba(255, 229, 174, 0.78))";
            borderSvg.appendChild(path);
            borderPath = path;
            startBorderAnimation();
        };

        const attachBorder = () => {
            const button = parentDocument.querySelector(selector);
            if (!button) {
                if (currentButton && !currentButton.isConnected) {
                    removeCurrentBorder();
                }
                return false;
            }

            if (button === currentButton && borderSvg?.isConnected) {
                if (button.disabled) {
                    borderSvg.style.opacity = "0.28";
                    if (borderAnimation) {
                        borderAnimation.cancel();
                        borderAnimation = null;
                    }
                } else {
                    borderSvg.style.opacity = "1";
                    startBorderAnimation();
                }
                return true;
            }

            removeCurrentBorder();
            currentButton = button;

            // Clear any SVG from a previous hot-reload on this exact button.
            button.querySelectorAll(":scope > svg.fable-button-border-reflection").forEach((node) => {
                node.remove();
            });

            button.style.position = "relative";
            button.style.isolation = "isolate";

            borderSvg = parentDocument.createElementNS(svgNamespace, "svg");
            borderSvg.setAttribute("class", "fable-button-border-reflection");
            borderSvg.setAttribute("aria-hidden", "true");
            borderSvg.setAttribute("focusable", "false");
            borderSvg.setAttribute("preserveAspectRatio", "none");
            borderSvg.style.cssText = [
                "position:absolute",
                "inset:0",
                "display:block",
                "width:100%",
                "height:100%",
                "overflow:hidden",
                "pointer-events:none",
                "z-index:2"
            ].join(";");
            button.appendChild(borderSvg);

            resizeObserver = new parentWindow.ResizeObserver(updateBorderGeometry);
            resizeObserver.observe(button);
            updateBorderGeometry();
            borderSvg.style.opacity = button.disabled ? "0.28" : "1";
            return true;
        };

        const observer = new parentWindow.MutationObserver(() => {
            parentWindow.requestAnimationFrame(attachBorder);
        });
        observer.observe(parentDocument.documentElement, {
            childList: true,
            subtree: true,
            attributes: true,
            attributeFilter: ["class", "style", "disabled"]
        });

        attachBorder();
        parentWindow.addEventListener("beforeunload", () => {
            observer.disconnect();
            removeCurrentBorder();
        }, { once: true });
    } catch (error) {
        console.warn("Local gold button reflection could not be attached:", error);
    }
})();
"""


def build_gold_button_border_helper_html(selector: str) -> str:
    """Build a hidden same-origin helper for one explicitly scoped button."""
    safe_selector = escape(selector, quote=True)
    return (
        "<!doctype html><html><head><meta charset='utf-8'></head>"
        "<body data-button-selector='" + safe_selector + "' style='margin:0;overflow:hidden;'>"
        "<script>" + GOLD_BUTTON_BORDER_RUNTIME_JS + "</script>"
        "</body></html>"
    )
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
                pointer-events: none !important;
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

            /* MOVE CARDS BELOW THE MAP ROUTE */

            .concept-process-area {{
                position: relative !important;
                z-index: 3 !important;
                transform: translateY(280px);
            }}

            .st-key-concept_start_button {{
                position: relative !important;
                z-index: 3 !important;
                transform: translateY(280px);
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

            /* Suppress obsolete pseudo-element glints from earlier versions.
               The current reflection is an SVG child inside the target button. */
            .st-key-concept_start_screen .st-key-concept_start_button button::before,
            .st-key-concept_start_screen .st-key-concept_start_button button::after {{
                content: none !important;
                animation: none !important;
                offset-path: none !important;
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
                            stroke: #D8C6A3;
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
                            fill: rgba(255, 190, 76, 0.16);
                            stroke: rgba(255, 218, 155, 0.58);
                            stroke-width: 2;
                            transition:
                                fill 0.25s ease,
                                stroke 0.25s ease,
                                stroke-width 0.25s ease,
                                filter 0.25s ease;
                        }

                        /* Match the restrained warm-gold center of GET STARTED. */
                        .marker {
                            fill: #24180f;
                            stroke: rgba(255, 218, 155, 0.72);
                            stroke-width: 4;
                            transition: fill 0.25s ease, filter 0.25s ease;
                        }

                        .marker.completed {
                            fill: #24180f;
                            stroke: #FFE0A0;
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

                        /* The final leg is revealed when BEGIN YOUR STORY is clicked. */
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
                        body.selected-studio #pulse-studio-3 {
                            animation: selectedMarkerPulse 3.2s ease-out infinite;
                        }

#pulse-concept-2, #pulse-blueprint-2, #pulse-studio-2 {
                            animation-delay: 0.8s !important;
                        }

                        #pulse-concept-3, #pulse-blueprint-3, #pulse-studio-3 {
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
                                    d="M 330 374 C 354 374 370 374 390 370 S 427 402 450 414 S 511 328 526 302" />
                            </mask>
                            <mask id="route-mask-blueprint" maskUnits="userSpaceOnUse" x="0" y="0" width="1675" height="939">
                                <path id="route-reveal-blueprint" class="route-reveal-mask" pathLength="1000"
                                    d="M 330 374 C 354 374 370 374 390 370 S 427 402 450 414 S 511 328 526 302 S 586 373 625 376 S 659 344 684 333 S 719 388 751 401 S 805 383 830 370 S 861 296 890 295" />
                            </mask>
                            <mask id="route-mask-studio" maskUnits="userSpaceOnUse" x="0" y="0" width="1675" height="939">
                                <path id="route-reveal-studio" class="route-reveal-mask" pathLength="1000"
                                    d="M 330 374 C 354 374 370 374 390 370 S 427 402 450 414 S 511 328 526 302 S 586 373 625 376 S 659 344 684 333 S 719 388 751 401 S 805 383 830 370 S 861 296 890 295 S 914 330 935 344 S 973 357 994 337 S 1024 299 1047 315 S 1078 374 1102 380 S 1142 362 1166 370 S 1202 423 1224 431 S 1245 423 1260 420" />
                            </mask>
                            <mask id="route-mask-final" maskUnits="userSpaceOnUse" x="0" y="0" width="1675" height="939">
                                <path id="route-reveal-final" class="route-reveal-mask" pathLength="1000"
                                    d="M 1260 420 S 1267 408 1287 390 S 1314 374 1330 398 S 1342 444 1360 434 S 1353 381 1367 363 S 1401 333 1418 346 S 1445 350 1438 328 S 1424 306 1420 316" />
                            </mask>
                        </defs>

                        <path id="route-highlight-concept" class="route-highlight" mask="url(#route-mask-concept)"
                            d="M 330 374 C 354 374 370 374 390 370 S 427 402 450 414 S 511 328 526 302" />
                        <path id="route-highlight-blueprint" class="route-highlight" mask="url(#route-mask-blueprint)"
                            d="M 330 374 C 354 374 370 374 390 370 S 427 402 450 414 S 511 328 526 302 S 586 373 625 376 S 659 344 684 333 S 719 388 751 401 S 805 383 830 370 S 861 296 890 295" />
                        <path id="route-highlight-studio" class="route-highlight" mask="url(#route-mask-studio)"
                            d="M 330 374 C 354 374 370 374 390 370 S 427 402 450 414 S 511 328 526 302 S 586 373 625 376 S 659 344 684 333 S 719 388 751 401 S 805 383 830 370 S 861 296 890 295 S 914 330 935 344 S 973 357 994 337 S 1024 299 1047 315 S 1078 374 1102 380 S 1142 362 1166 370 S 1202 423 1224 431 S 1245 423 1260 420" />


                        <path id="route-highlight-final" class="route-highlight" mask="url(#route-mask-final)"
                            d="M 1260 420 S 1267 408 1287 390 S 1314 374 1330 398 S 1342 444 1360 434 S 1353 381 1367 363 S 1401 333 1418 346 S 1445 350 1438 328 S 1424 306 1420 316" />

                        <circle id="pulse-get-started-1" class="marker-pulse-interactive" cx="330" cy="374" r="9" />
                        <circle id="pulse-get-started-2" class="marker-pulse-interactive" cx="330" cy="374" r="9" />
                        <circle id="pulse-get-started-3" class="marker-pulse-interactive" cx="330" cy="374" r="9" />
                        <circle id="marker-get-started-halo" class="marker-halo" cx="330" cy="374" r="13" />
                        <circle id="marker-get-started-core" class="marker completed" cx="330" cy="374" r="7" />
                        <text id="marker-get-started-label" class="map-label" x="330" y="412">GET STARTED</text>

                        <circle id="pulse-concept-1" class="marker-pulse-interactive" cx="526" cy="302" r="9" />
                        <circle id="pulse-concept-2" class="marker-pulse-interactive" cx="526" cy="302" r="9" />
                        <circle id="pulse-concept-3" class="marker-pulse-interactive" cx="526" cy="302" r="9" />
                        <circle id="marker-concept-halo" class="marker-halo" cx="526" cy="302" r="15" />
                        <circle id="marker-concept-core" class="marker" cx="526" cy="302" r="7" />
                        <text id="marker-concept-label" class="map-label" x="526" y="274">CONCEPT</text>

                        <circle id="pulse-blueprint-1" class="marker-pulse-interactive" cx="890" cy="295" r="9" />
                        <circle id="pulse-blueprint-2" class="marker-pulse-interactive" cx="890" cy="295" r="9" />
                        <circle id="pulse-blueprint-3" class="marker-pulse-interactive" cx="890" cy="295" r="9" />
                        <circle id="marker-blueprint-halo" class="marker-halo" cx="890" cy="295" r="13" />
                        <circle id="marker-blueprint-core" class="marker" cx="890" cy="295" r="7" />
                        <text id="marker-blueprint-label" class="map-label" x="890" y="337">BLUEPRINT</text>

                        <circle id="pulse-studio-1" class="marker-pulse-interactive" cx="1260" cy="420" r="9" />
                        <circle id="pulse-studio-2" class="marker-pulse-interactive" cx="1260" cy="420" r="9" />
                        <circle id="pulse-studio-3" class="marker-pulse-interactive" cx="1260" cy="420" r="9" />
                        <circle id="marker-studio-halo" class="marker-halo" cx="1260" cy="420" r="13" />
                        <circle id="marker-studio-core" class="marker" cx="1260" cy="420" r="7" />
                        <text id="marker-studio-label" class="map-label" x="1260" y="390">STUDIO</text>

                        <circle id="pulse-final-story-1" class="marker-pulse-interactive" cx="1420" cy="316" r="9" />
                        <circle id="pulse-final-story-2" class="marker-pulse-interactive" cx="1420" cy="316" r="9" />
                        <circle id="pulse-final-story-3" class="marker-pulse-interactive" cx="1420" cy="316" r="9" />
                        <circle id="marker-final-story-halo" class="marker-halo" cx="1420" cy="316" r="13" />
                        <circle id="marker-final-story-core" class="marker" cx="1420" cy="316" r="7" />
                        <text id="marker-final-story-label" class="map-label" x="1420" y="282">FINAL STORY</text>
                    </svg>
            """
            map_document = (
                "<!DOCTYPE html><html><head><meta charset='utf-8'><style>"
                "html,body{width:100%;height:100%;margin:0;overflow:hidden;background:transparent;}"
                "svg{position:fixed;inset:0;display:block;width:100vw;height:100vh;overflow:visible;pointer-events:none;}"
                + map_css
                + "</style></head><body class='intro-initial' data-button-selector='.st-key-concept_start_screen .st-key-concept_start_button button'>"
                + map_svg
                + "<script>" + GOLD_BUTTON_BORDER_RUNTIME_JS + "</script>"
                + """
                    <script>
                    (() => {
                        const appWindow = window.parent;
                        const validStages = ["concept", "blueprint", "studio"];
                        let attachedCardArea = null;
                        let selectedStage = "get-started";
                        let finalJourneyStarted = false;
                        let routeFinalRevealAnimation = null;
                        let routeFinalTravelAnimation = null;

                        // Each path starts exactly at the user's last selected point.
                        // With no card selected, the journey starts at GET STARTED.
                        const routeTailPaths = {
                            "get-started": "M 330 374 C 354 374 370 374 390 370 S 427 402 450 414 S 511 328 526 302 S 586 373 625 376 S 659 344 684 333 S 719 388 751 401 S 805 383 830 370 S 861 296 890 295 S 914 330 935 344 S 973 357 994 337 S 1024 299 1047 315 S 1078 374 1102 380 S 1142 362 1166 370 S 1202 423 1224 431 S 1245 423 1260 420 S 1267 408 1287 390 S 1314 374 1330 398 S 1342 444 1360 434 S 1353 381 1367 363 S 1401 333 1418 346 S 1445 350 1438 328 S 1424 306 1420 316",
                            concept: "M 526 302 S 586 373 625 376 S 659 344 684 333 S 719 388 751 401 S 805 383 830 370 S 861 296 890 295 S 914 330 935 344 S 973 357 994 337 S 1024 299 1047 315 S 1078 374 1102 380 S 1142 362 1166 370 S 1202 423 1224 431 S 1245 423 1260 420 S 1267 408 1287 390 S 1314 374 1330 398 S 1342 444 1360 434 S 1353 381 1367 363 S 1401 333 1418 346 S 1445 350 1438 328 S 1424 306 1420 316",
                            blueprint: "M 890 295 S 914 330 935 344 S 973 357 994 337 S 1024 299 1047 315 S 1078 374 1102 380 S 1142 362 1166 370 S 1202 423 1224 431 S 1245 423 1260 420 S 1267 408 1287 390 S 1314 374 1330 398 S 1342 444 1360 434 S 1353 381 1367 363 S 1401 333 1418 346 S 1445 350 1438 328 S 1424 306 1420 316",
                            studio: "M 1260 420 S 1267 408 1287 390 S 1314 374 1330 398 S 1342 444 1360 434 S 1353 381 1367 363 S 1401 333 1418 346 S 1445 350 1438 328 S 1424 306 1420 316"
                        };

                        // The route reveal and the continuous dash movement are
                        // sequenced through the browser's animation-finished promise.
                        // This starts the second phase on the first frame after the
                        // reveal ends, without a separate CSS delay or timer.
                        const routeDurations = {
                            concept: 2000,
                            blueprint: 4000,
                            studio: 6000
                        };
                        // Keep Blueprint's timing curve unchanged: it already feels right.
                        // Concept and Studio receive a firmer final approach so their
                        // last part does not appear to slow down before the destination.
                        const routeEasings = {
                            concept: "cubic-bezier(0.4, 0.14, 0.68, 0.58)",
                            blueprint: "cubic-bezier(0.4, 0.14, 0.68, 0.64)",
                            studio: "cubic-bezier(0.4, 0.14, 0.68, 0.54)"
                        };
                        let routeRevealAnimation = null;
                        let routeTravelAnimation = null;
                        let routeSelectionToken = 0;

                        const updateSelection = (stage, cardArea) => {
                            if (!validStages.includes(stage) || finalJourneyStarted) {
                                return;
                            }
                            selectedStage = stage;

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

                            // Reset every reveal mask so changing cards always starts
                            // from GET STARTED, including when the same card is clicked.
                            document.querySelectorAll(".route-reveal-mask").forEach((path) => {
                                path.style.strokeDashoffset = "1000";
                            });

                            document.body.classList.remove(
                                "intro-initial",
                                "selected-concept",
                                "selected-blueprint",
                                "selected-studio",
                                "route-flowing"
                            );
                            void document.body.offsetWidth;
                            document.body.classList.add("selected-" + stage);

                            const revealPath = document.getElementById("route-reveal-" + stage);
                            const highlightPath = document.getElementById("route-highlight-" + stage);

                            if (revealPath && highlightPath) {
                                // Phase 1: reveal the route with the established easing.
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

                                // Start dash movement directly on the reveal animation's
                                // finish event. This avoids an additional promise/microtask
                                // hand-off between the two visual phases.
                                routeRevealAnimation.onfinish = () => {
                                    if (selectionToken !== routeSelectionToken) {
                                        return;
                                    }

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

                            // Keep the selected card border in sync with the map.
                            cardArea.querySelectorAll(".concept-process-card").forEach((card) => {
                                const isSelected = card.dataset.step === stage;
                                card.classList.toggle("selected", isSelected);
                                card.classList.toggle("active", isSelected);
                                card.setAttribute("aria-pressed", isSelected ? "true" : "false");
                                if (isSelected) {
                                    card.focus({ preventScroll: true });
                                }
                            });
                        };

                        const startDashTravel = (path) => {
                            if (!path) {
                                return null;
                            }
                            return path.animate(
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

                        const startFinalJourney = () => {
                            if (finalJourneyStarted) {
                                return;
                            }
                            finalJourneyStarted = true;
                            ++routeSelectionToken;

                            // If the user presses BEGIN while the selected route is
                            // still being drawn, complete that prefix immediately so
                            // the new segment starts from a connected road.
                            if (routeRevealAnimation) {
                                routeRevealAnimation.cancel();
                                routeRevealAnimation = null;
                            }
                            if (selectedStage !== "get-started") {
                                const prefixReveal = document.getElementById(
                                    "route-reveal-" + selectedStage
                                );
                                const prefixHighlight = document.getElementById(
                                    "route-highlight-" + selectedStage
                                );
                                if (prefixReveal) {
                                    prefixReveal.style.strokeDashoffset = "0";
                                }
                                if (!routeTravelAnimation && prefixHighlight) {
                                    routeTravelAnimation = startDashTravel(prefixHighlight);
                                }
                            }

                            const finalPath = document.getElementById("route-highlight-final");
                            const finalReveal = document.getElementById("route-reveal-final");
                            const pathData = routeTailPaths[selectedStage] || routeTailPaths["get-started"];
                            if (!finalPath || !finalReveal || !pathData) {
                                return;
                            }

                            finalPath.setAttribute("d", pathData);
                            finalReveal.setAttribute("d", pathData);
                            finalReveal.style.strokeDashoffset = "1000";
                            finalPath.style.strokeDashoffset = "0";
                            document.body.classList.add("finishing-story");
                            void finalPath.getBoundingClientRect();

                            // Scale the final leg to its actual length: the departure
                            // from Concept takes longer than the short Studio-to-Final leg.
                            const finalLegLength = finalPath.getTotalLength();
                            const finalLegDuration = Math.max(
                                850,
                                Math.min(2400, 550 + finalLegLength * 1.05)
                            );

                            routeFinalRevealAnimation = finalReveal.animate(
                                [
                                    { strokeDashoffset: "1000" },
                                    { strokeDashoffset: "0" }
                                ],
                                {
                                    duration: finalLegDuration,
                                    easing: "cubic-bezier(0.35, 0.12, 0.65, 0.88)",
                                    fill: "forwards"
                                }
                            );
                            routeFinalRevealAnimation.onfinish = () => {
                                routeFinalTravelAnimation = startDashTravel(finalPath);
                                document.body.classList.add("final-story-reached");
                            };
                        };

                        // Listen in the capture phase so the map starts moving as
                        // soon as the real Streamlit button is clicked, before its
                        // rerun begins. The button's normal Streamlit action is not
                        // intercepted or delayed.
                        appWindow.document.addEventListener("click", (event) => {
                            const target = event.target instanceof appWindow.Element
                                ? event.target
                                : event.target?.parentElement;
                            if (target?.closest(".st-key-concept_start_button button")) {
                                startFinalJourney();
                            }
                        }, true);

                        const attachCardClickHandler = () => {
                            const cardArea = appWindow.document.querySelector(
                                ".concept-process-area"
                            );

                            if (!cardArea || cardArea === attachedCardArea) {
                                return Boolean(cardArea);
                            }

                            attachedCardArea = cardArea;
                            cardArea.addEventListener("click", (event) => {
                                const card = event.target.closest(".concept-process-card");
                                if (!card || !cardArea.contains(card)) {
                                    return;
                                }

                                updateSelection(card.dataset.step, cardArea);
                            });

                            // No card is selected initially. The route appears only after a click.
                            return true;
                        };

                        // The map iframe is rendered before the cards. Watch the
                        // main app document and attach as soon as the cards exist.
                        const observer = new appWindow.MutationObserver(() => {
                            attachCardClickHandler();
                        });
                        observer.observe(appWindow.document.documentElement, {
                            childList: true,
                            subtree: true
                        });

                        let attempts = 0;
                        const retry = window.setInterval(() => {
                            attempts += 1;
                            if (attachCardClickHandler() || attempts >= 100) {
                                window.clearInterval(retry);
                            }
                        }, 50);

                        attachCardClickHandler();
                    })();
                    </script>
                </body></html>
                """
            )

            with st.container(key="concept_map_overlay"):
                components.html(
                    map_document,
                    height=1080,
                    scrolling=False,
                )

            render_navigation("concept", back_page="journey")

            # PROCESS CARDS

            cards_html = """
            <div class="concept-process-area">

                <div class="concept-process-steps">

                    <button type="button" class="concept-process-card" data-step="concept" aria-label="Select Concept step" aria-pressed="false">
                        <div class="concept-process-number">STEP 1</div>
                        <div class="concept-process-title">CONCEPT</div>
                        <div class="concept-process-rule"></div>
                        <div class="concept-process-description">
                            Develop your story idea and discover its world,
                            characters and central conflict through conversation.
                        </div>
                    </button>

                    <button type="button" class="concept-process-card" data-step="blueprint" aria-label="Select Blueprint step">
                        <div class="concept-process-number">STEP 2</div>
                        <div class="concept-process-title">BLUEPRINT</div>
                        <div class="concept-process-rule"></div>
                        <div class="concept-process-description">
                            Shape your ideas into a structured story plan,
                            refine the details and approve the direction.
                        </div>
                    </button>

                    <button type="button" class="concept-process-card" data-step="studio" aria-label="Select Studio step">
                        <div class="concept-process-number">STEP 3</div>
                        <div class="concept-process-title">STUDIO</div>
                        <div class="concept-process-rule"></div>
                        <div class="concept-process-description">
                            Bring the story to life with chapters, scenes,
                            illustrations and creative editing tools.
                        </div>
                    </button>

                </div>

            </div>
            """
            # Keep card markup in the main Streamlit document; the helper below
            # only adds the click listener and never renders or replaces the cards.
            st.html(cards_html)

            # BEGIN YOUR STORY - SAME COLUMN LAYOUT AS HOME

            left, center, right = st.columns([1, 1.9, 1])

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

    st.html("""
    <style>
    [data-testid="stSpinner"] {
        position: fixed !important;
        left: 50vw !important;
        right: auto !important;
        top: 44vh !important;
        bottom: auto !important;
        z-index: 10000 !important;
        display: flex !important;
        align-items: center !important;
        gap: 10px !important;
        width: max-content !important;
        max-width: calc(100vw - 32px) !important;
        padding: 12px 18px !important;
        transform: translate(-50%, -50%) !important;
        border: 1px solid rgba(214,183,126,.48) !important;
        border-radius: 999px !important;
        background: rgba(12,16,23,.96) !important;
        box-shadow: 0 8px 28px rgba(0,0,0,.34), 0 0 22px rgba(214,183,126,.09) !important;
        color: #E0D6C4 !important;
    }

    [data-testid="stSpinner"] p {
        margin: 0 !important;
        color: #E0D6C4 !important;
        font-family: Georgia, serif !important;
        font-size: 13px !important;
    }

    [data-testid="stSpinner"] svg,
    [data-testid="stSpinner"] svg circle {
        color: #D6B77E !important;
        stroke: #D6B77E !important;
    }

    </style>
    """)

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

    progress_percent = completed_sections / len(CONCEPT_SECTIONS) * 100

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
        padding: 28px clamp(24px, 4vw, 64px) 34px !important;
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
        overflow: hidden !important;
    }

    .st-key-concept_workspace_top {
        position: relative !important;
        z-index: 2;
        flex: 0 0 190px !important;
        height: 190px !important;
        max-height: 190px !important;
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

    .concept-stage-flow {
        position: relative;
        width: 100%;
        margin: 12px 0 0;
        padding: 0 10px;
        box-sizing: border-box;
    }

    .concept-stage-direction {
        position: relative;
        height: 10px;
        margin: 0 16.5% 4px;
    }

    .concept-stage-direction-line {
        position: absolute;
        top: 5px;
        left: 0;
        right: 0;
        height: 1px;
        background: linear-gradient(90deg, rgba(214,183,126,.5), rgba(214,183,126,.18));
    }

    .concept-stage-direction-line::after {
        content: "";
        position: absolute;
        top: -4px;
        right: 0;
        width: 8px;
        height: 8px;
        border-top: 1px solid rgba(214,183,126,.45);
        border-right: 1px solid rgba(214,183,126,.45);
        transform: rotate(45deg);
    }

    .concept-stage-list {
        display: grid;
        grid-template-columns: repeat(3, minmax(0, 1fr));
        gap: 14px;
        width: 100%;
    }

    .concept-stage {
        min-width: 0;
        display: flex;
        justify-content: center;
        text-align: center;
        padding: 7px 10px 8px;
        border-bottom: 1px solid rgba(255,255,255,.1);
        color: rgba(224,214,196,.38);
        transition: color .2s ease, border-color .2s ease, background .2s ease;
    }

    .concept-stage.active {
        color: #F1E6D2;
        border-bottom-color: rgba(214,183,126,.7);
        background: linear-gradient(180deg, rgba(214,183,126,.07), transparent);
    }

    .concept-stage-heading {
        display: flex;
        align-items: baseline;
        justify-content: center;
        gap: 7px;
        line-height: 1;
    }

    .concept-stage-number {
        margin: 0;
        font-family: Arial, sans-serif;
        font-size: 10px;
        font-weight: 700;
        letter-spacing: 1px;
        line-height: 1.1;
        color: #D6B77E;
        white-space: nowrap;
    }

    .concept-stage-name {
        font-family: Georgia, serif;
        font-size: 15px;
        font-weight: 600;
        letter-spacing: 1px;
        line-height: 1.1;
        white-space: nowrap;
    }

    .concept-stage-state {
        display: block;
        margin-top: 4px;
        color: rgba(214,183,126,.76);
        font-size: 8px;
        font-weight: 700;
        letter-spacing: 1.4px;
    }

    .concept-stage:not(.active) .concept-stage-state {
        color: rgba(224,214,196,.27);
    }

    .st-key-concept_workspace > [data-testid="stVerticalBlock"] > [data-testid="stHorizontalBlock"] {
        flex: 0 0 calc(100vh - 268px) !important;
        height: calc(100vh - 268px) !important;
        min-height: 0 !important;
        align-items: stretch !important;
        gap: 20px !important;
    }

    .st-key-concept_workspace > [data-testid="stVerticalBlock"] > [data-testid="stHorizontalBlock"] > [data-testid="column"] {
        min-height: 0 !important;
        height: 100% !important;
        display: flex !important;
        flex-direction: column !important;
        align-items: stretch !important;
    }

    .st-key-concept_sidebar,
    .st-key-concept_conversation {
        position: relative !important;
        flex: 0 0 calc(100vh - 268px) !important;
        height: calc(100vh - 268px) !important;
        min-height: 0 !important;
        box-sizing: border-box !important;
        border: 1px solid rgba(184,154,98,.28);
        border-radius: 13px;
        background: linear-gradient(180deg,rgba(214,183,126,.9) 0%,rgba(214,183,126,.72) 24%,rgba(214,183,126,.5) 52%,rgba(214,183,126,.28) 78%,rgba(214,183,126,.1) 94%,transparent 100%) left top / 2px 100% no-repeat,#0c1118;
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
        align-items: flex-start;
        margin: -22px -22px 12px;
        padding: 18px 22px;
        border-radius: 11px 11px 0 0;
        min-height: 112px;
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
        color: #B89A62;
        font-size: 9px;
        font-weight: 700;
        letter-spacing: 1.8px;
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

    .concept-sidebar-count {
        color: #D6B77E;
        font-family: Georgia, serif;
        font-size: 22px;
        text-align: right;
        white-space: nowrap;
    }

    .concept-sidebar-count span {
        display: block;
        margin-top: 2px;
        color: #8E8A83;
        font-family: Arial, sans-serif;
        font-size: 8px;
        font-weight: 700;
        letter-spacing: 1px;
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
        min-height: 32px;
        padding: 6px 9px;
        border: 1px solid transparent;
        border-radius: 7px;
        background: linear-gradient(145deg,rgba(24,29,38,.96),rgba(15,20,28,.98));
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

    .concept-section-row.accepted {
        border-color: rgba(214,183,126,.12);
        background: linear-gradient(145deg,rgba(24,29,38,.96),rgba(15,20,28,.98));
    }

    .concept-section-row.accepted .concept-section-number,
    .concept-section-row.accepted .concept-section-name,
    .concept-section-row.accepted .concept-section-state {
        color: #D6B77E;
    }

    .concept-section-row.accepted .concept-section-icon {
        color: #78C99A;
    }

    .concept-section-row.review {
        border-color: rgba(214,183,126,.26);
        background: linear-gradient(145deg,rgba(24,29,38,.96),rgba(15,20,28,.98));
    }

    .concept-section-row.review .concept-section-state {
        color: #E1BD79;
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

    .st-key-concept_blueprint_action button {
        width: 100% !important;
        min-height: 44px !important;
        padding: 9px 12px !important;
        background: linear-gradient(135deg, #D6B77E, #A7834A) !important;
        color: #17130D !important;
        border: 1px solid #D6B77E !important;
        border-radius: 7px !important;
        font-size: 11px !important;
        font-weight: 700 !important;
        letter-spacing: .4px !important;
        white-space: nowrap !important;
    }

    .st-key-concept_blueprint_action button:hover {
        background: #E3C995 !important;
        border-color: #E3C995 !important;
    }

    /* Remove obsolete pseudo-element glints. The current effect is an SVG
       positioned inside this one transition button and leaves layout untouched. */
    .st-key-concept_workspace .st-key-concept_blueprint_action button::before,
    .st-key-concept_workspace .st-key-concept_blueprint_action button::after {
        content: none !important;
        animation: none !important;
        offset-path: none !important;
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
    }

    .concept-conversation-heading {
        flex: 0 0 80px !important;
        min-height: 80px !important;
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
        .concept-sidebar-heading {
            justify-content: flex-start;
        }

        .concept-sidebar-heading > div:first-child {
            width: calc(100% - 76px);
            text-align: left;
        }

        .concept-sidebar-count {
            position: absolute;
            top: 50%;
            right: 22px;
            transform: translateY(-50%);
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
            transform: translateY(-26px) !important;
            flex: 1 1 0% !important;
            width: 100% !important;
            height: 0 !important;
            min-height: 0 !important;
            max-height: none !important;
            /* Keep the established viewport size and spacing unchanged. */
            margin: 0 0 -28px !important;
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

        .st-key-concept_conversation > [data-testid="stElementContainer"]:has([data-testid="stChatInput"]) {
            flex: 0 0 auto !important;
            margin-top: 7px !important;
            transform: translateY(7px) !important;
        }

    .st-key-concept_chat_history > [data-testid="stVerticalBlock"] {
        min-height: 100% !important;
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
        color: #888890;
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
            padding: 104px 22px 24px !important;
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
            padding-bottom: 18px !important;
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
            flex: 0 0 56px !important;
            height: 56px !important;
        }

        .st-key-concept_conversation {
            height: 68vh !important;
            min-height: 480px !important;
        }

        .st-key-concept_chat_history {
            height: 0 !important;
            min-height: 300px !important;
            overflow-y: auto !important;
        }
    }

    @media (max-width: 560px) {
        .st-key-concept_workspace {
            padding: 96px 14px 18px !important;
        }

        .concept-stage-list {
            gap: 4px;
        }

        .concept-stage {
            padding: 7px 3px;
        }

        .concept-stage-name {
            font-size: 10px;
            letter-spacing: .4px;
        }

        .concept-stage-state {
            font-size: 7px;
            letter-spacing: .4px;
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
            flex: 0 0 56px;
            height: 56px;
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
        padding: 18px 22px 0 !important;
    }

    @media (max-width: 980px) {
        .concept-sidebar-heading {
            margin: 0 -12px !important;
            padding: 18px 12px 0 !important;
        }
    }    </style>
    """)

    st.markdown(
        """
        <style>
        .st-key-concept_sidebar {
            position: relative !important;
            display: flex !important;
            flex-direction: column !important;
            justify-content: flex-start !important;
            gap: 0 !important;
            height: calc(100vh - 268px) !important;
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
                transform: translateY(-12px) !important;
            }

        /* FIXED SIZE OF ALL SEVEN ROWS */
        .concept-section-row {
            flex: 0 0 42px !important;
            height: 42px !important;
            min-height: 42px !important;
            box-sizing: border-box !important;
        }

        /* BLUEPRINT BUTTON - KEEP AT THE BOTTOM */
        .st-key-concept_sidebar > [data-testid="stVerticalBlockBorderWrapper"]:has(.st-key-concept_blueprint_action) {
            flex: 0 0 auto !important;
            width: 100% !important;
            height: auto !important;
            min-height: 0 !important;
            margin-top: auto !important;
            margin-bottom: 40px !important;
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

        @media (max-width: 980px) {
            .st-key-concept_sidebar {
                height: calc(100vh - 80px) !important;
                min-height: calc(100vh - 80px) !important;
                padding: 0 12px !important;
            }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )
    # ========================================================
    # WORKSPACE
    # ========================================================

    with st.container(key="concept_workspace"):

        # TOP SECTION: THREE-STAGE JOURNEY

        with st.container(key="concept_workspace_top"):

            render_navigation("concept", back_page="intro")

            # THREE MAIN STAGES WITH DIRECTION ARROW

            st.html("""
            <div class="concept-stage-flow">

                <div class="concept-stage-direction">
                    <div class="concept-stage-direction-line"></div>
                </div>

                <div class="concept-stage-list">

                    <div class="concept-stage active">
                        <div>
                            <div class="concept-stage-heading"><span class="concept-stage-number">STEP 1</span><span class="concept-stage-name">CONCEPT</span></div>
                            <span class="concept-stage-state">YOU ARE HERE</span>
                        </div>
                    </div>

                    <div class="concept-stage">
                        <div>
                            <div class="concept-stage-heading"><span class="concept-stage-number">STEP 2</span><span class="concept-stage-name">BLUEPRINT</span></div>
                            <span class="concept-stage-state">UPCOMING</span>
                        </div>
                    </div>

                    <div class="concept-stage">
                        <div>
                            <div class="concept-stage-heading"><span class="concept-stage-number">STEP 3</span><span class="concept-stage-name">STUDIO</span></div>
                            <span class="concept-stage-state">UPCOMING</span>
                        </div>
                    </div>

                </div>

            </div>
            """)

        sidebar_column, conversation_column = st.columns(
            [0.28, 0.72],
            gap="medium",
        )

        with sidebar_column:

            with st.container(key="concept_sidebar"):

                st.html(
                    f"""
                    <div class="concept-sidebar-heading">
                        <div>
                            <div class="concept-eyebrow">STORY DEVELOPMENT · STEP ONE</div>
                            <div class="concept-sidebar-title">Concept outline</div>
                        </div>
                        <div class="concept-sidebar-count">
                            {completed_sections}/{len(CONCEPT_SECTIONS)}
                            <span>CONFIRMED</span>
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

                    if st.button(
                        "CONTINUE TO BLUEPRINT  →",
                        use_container_width=True,
                        disabled=concept.status != "Ready",
                    ):

                        st.session_state["blueprint_scroll_reset_token"] = (
                            st.session_state.get(
                                "blueprint_scroll_reset_token",
                                0,
                            ) + 1
                        )
                        st.session_state["current_page"] = "blueprint"
                        st.rerun()

        with conversation_column:

            with st.container(key="concept_conversation"):

                st.html(
                    """
                    <div class="concept-conversation-heading">
                        <div>
                            <div class="concept-eyebrow">YOUR CREATIVE SPACE</div>
                            <div class="concept-conversation-title">Shape the story together</div>
                            <div class="concept-conversation-hint">Your ideas can change at any time</div>
                        </div>
                    </div>
                    """
                )

                with st.container(
                    height=510,
                    border=False,
                    key="concept_chat_history",
                ):

                    for message in messages:

                        with st.chat_message(message.role):
                            st.markdown(message.content)

                thinking_placeholder = st.empty()
                user_message = st.chat_input(
                    "Share your thoughts about the story..."
                )

        # A 1x1 fixed helper attaches the reflection only to CONTINUE TO BLUEPRINT.
        # It is outside the column flow and disappears with the Concept workspace.
        with st.container(key="concept_button_border_helper"):
            components.html(
                build_gold_button_border_helper_html(
                    ".st-key-concept_workspace .st-key-concept_blueprint_action button"
                ),
                height=1,
                scrolling=False,
            )

        if user_message:

            try:

                with thinking_placeholder.container():
                    st.html("""
                    <div class="concept-thinking-status">
                        <div class="concept-thinking-pill">
                            <span class="concept-thinking-ring"></span>
                            <span>Thinking...</span>
                        </div>
                    </div>
                    """)

                services["concept_service"].process_message(
                    project_id=project_id,
                    user_message=user_message,
                    model=DEFAULT_MODEL,
                    user_id=user_id,
                )

                st.rerun()

            except Exception as error:
                thinking_placeholder.empty()
                st.error(f"Could not process your message: {error}")