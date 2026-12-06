from pathlib import Path
import base64
import mimetypes

import streamlit as st
import streamlit.components.v1 as components

from src.fable_realm.ui.navigation import navigate_to, render_navigation
from src.fable_realm.ui.gold_button_border import build_gold_button_border_helper_html


ASSETS_DIR = Path(__file__).parent / "assets"


def load_background(filename):
    image_path = ASSETS_DIR / filename

    if not image_path.exists():
        return None

    mime_type, _ = mimetypes.guess_type(image_path)

    if mime_type is None:
        mime_type = "image/png"

    image_data = base64.b64encode(
        image_path.read_bytes()
    ).decode("utf-8")

    return f"data:{mime_type};base64,{image_data}"


def render_journey():

    modes = [
        {
            "key": "forge",
            "title": "Forge a Fable",
            "description": (
                "Develop an original story through an AI-guided "
                "conversation, build its blueprint and bring "
                "your world to life."
            ),
            "image": "forge_a_fable.png",
            "fallback": (
                "radial-gradient(circle at 50% 25%, "
                "rgba(190,135,75,0.45), transparent 55%), "
                "linear-gradient(145deg, #40352C, #141820)"
            ),
            "available": True,
        },
        {
            "key": "dream",
            "title": "Recreate My Dream",
            "description": (
                "Explore your dream memories and transform "
                "fragments of imagination into a coherent story."
            ),
            "image": "recreate_my_dream.png",
            "fallback": (
                "radial-gradient(circle at 50% 25%, "
                "rgba(90,130,170,0.45), transparent 55%), "
                "linear-gradient(145deg, #182D40, #10131D)"
            ),
            "available": False,
        },
        {
            "key": "surprise",
            "title": "Surprise Me",
            "description": (
                "Let AI surprise you with an unexpected story, "
                "a new world or an entirely original adventure."
            ),
            "image": "surprise_me.png",
            "fallback": (
                "radial-gradient(circle at 50% 25%, "
                "rgba(150,95,155,0.45), transparent 55%), "
                "linear-gradient(145deg, #302238, #12131C)"
            ),
            "available": False,
        },
    ]

    # LOAD CARD IMAGES

    for mode in modes:

        image = load_background(mode["image"])

        if image:
            mode["background"] = (
                "linear-gradient("
                "to bottom, "
                "rgba(8,11,17,0.02) 45%, "
                "rgba(8,11,17,0.85) 100%"
                f"), url('{image}')"
            )
        else:
            mode["background"] = mode["fallback"]

    # PAGE STYLING

    st.html(
        """
        <style>

        /* PAGE */

        [data-testid="stMainBlockContainer"],
        .block-container {
            max-width: none !important;
            width: 100% !important;
            padding: clamp(12px, 1.1vw, 20px) clamp(24px, 5vw, 64px) 30px !important;
            margin: 0 !important;
        }

        [data-testid="stAppViewContainer"] {
            background: #080b11;
        }

        [data-testid="stElementContainer"]:has(.st-key-journey_button_border_helper) {
            position: fixed !important;
            top: 0 !important;
            left: 0 !important;
            width: 1px !important;
            height: 1px !important;
            min-width: 1px !important;
            min-height: 0 !important;
            max-width: 1px !important;
            max-height: 1px !important;
            margin: 0 !important;
            padding: 0 !important;
            overflow: hidden !important;
            opacity: 0 !important;
            pointer-events: none !important;
            z-index: -1 !important;
        }

        /* CENTER THE PAGE CONTENT WITHOUT MODIFYING CARD STYLING */

        .st-key-journey_content {
            width: 100% !important;
            max-width: 1500px !important;
            margin-left: auto !important;
            margin-right: auto !important;
        }

        .st-key-journey_content > [data-testid="stVerticalBlock"] {
            min-height: calc(100svh - 150px);
            display: flex;
            flex-direction: column;
            justify-content: center;
            gap: 0;
        }

        /* FULLSCREEN DESKTOP: KEEP THE PAGE STILL AND LIFT THE LAYOUT */

        @media (min-width: 901px) and (min-height: 850px) {

            [data-testid="stMain"] {
                overflow-y: hidden !important;
            }

            .st-key-journey_content {
                transform: translateY(-22px);
            }

            .st-key-journey_content > [data-testid="stVerticalBlock"] {
                min-height: calc(100svh - 150px);
            }
        }

        /* TOP BAR */

        .journey-brand {
            color: #D6B77E;
            font-family: Georgia, serif;
            font-size: 17px;
            letter-spacing: 4px;
            margin-top: 5px;
        }

        .st-key-journey_home_button {
            display: flex !important;
            justify-content: flex-end !important;
        }

        .st-key-journey_home_button button {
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
        }

        .st-key-journey_home_button button:hover {
            color: #E3C995 !important;
            border-color: #D6B77E !important;
            background: rgba(184, 154, 98, 0.12) !important;

            transform: none !important;
            filter: none !important;
            box-shadow: none !important;
        }

        /* PAGE HEADING */

        .journey-title {
            color: #F1E6D2;
            font-family: Georgia, serif;
            font-size: clamp(32px, 3.5vw, 46px);
            font-weight: 500;
            text-align: center;
            margin: 0;
        }

        .journey-subtitle {
            color: #AAA7A0;
            font-size: 13px;
            letter-spacing: 2px;
            text-align: center;
            margin-top: 12px;
            margin-bottom: 30px;
        }

        /* CARDS — ORIGINAL GITHUB STYLING */

        .st-key-journey_forge_card,
        .st-key-journey_dream_card,
        .st-key-journey_surprise_card {
            height: clamp(560px, calc(100vh - 245px), 720px);
            box-sizing: border-box;

            padding: 0 !important;

            background: #10141B;
            border: 1px solid rgba(255,255,255,0.15);
            border-radius: 10px;

            overflow: hidden;

            transition:
                transform 0.25s ease,
                border-color 0.25s ease,
                background 0.25s ease,
                box-shadow 0.25s ease;
        }

        .st-key-journey_forge_card {
            border-color: rgba(214,183,126,0.8);
            box-shadow: 0 0 16px rgba(214,183,126,0.12);
        }

        .st-key-journey_forge_card:hover,
        .st-key-journey_dream_card:hover,
        .st-key-journey_surprise_card:hover {
            transform: translateY(-5px);
            border-color: rgba(214,183,126,0.75);
            background: rgba(15, 17, 22, 0.88);

            box-shadow:
                0 12px 30px rgba(0,0,0,0.3),
                0 0 18px rgba(214,183,126,0.10);
        }

        .st-key-journey_forge_card [data-testid="stVerticalBlock"],
        .st-key-journey_dream_card [data-testid="stVerticalBlock"],
        .st-key-journey_surprise_card [data-testid="stVerticalBlock"] {
            height: 100%;
            min-height: 0;
            gap: 0;
            justify-content: space-between;
        }

        /* IMAGE AREA — ORIGINAL GITHUB STYLING */

        .journey-art {
            height: 100%;
            min-height: 250px;
            background-size: cover;
            background-position: center;
            background-repeat: no-repeat;

            display: flex;
            flex-direction: column;
            justify-content: flex-end;

            padding: 20px 22px;
            box-sizing: border-box;
        }

        /* CARD CONTENT — ORIGINAL GITHUB STYLING */

        .journey-card-copy {
            height: 170px;
            min-height: 170px;
            box-sizing: border-box;

            padding: 12px 23px;

            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;

            text-align: center;
            overflow: hidden;
        }

        .journey-card-heading {
            display: flex;
            flex-direction: column;
            align-items: center;
            text-align: center;
            flex-shrink: 0;
        }

        .journey-card-title {
            color: #F5EBDD;
            font-family: Georgia, serif;
            font-size: clamp(22px, 2vw, 30px);
            font-weight: 500;
            line-height: 1.2;
            margin-bottom: 15px;
            text-align: center;
        }

        /* DIVIDER */

        .journey-card-rule {
            width: 42px;
            height: 1px;
            background: rgba(214,183,126,0.65);
            margin-bottom: 17px;

            transition: width 0.25s ease;
        }

        .st-key-journey_forge_card:hover .journey-card-rule,
        .st-key-journey_dream_card:hover .journey-card-rule,
        .st-key-journey_surprise_card:hover .journey-card-rule {
            width: 76px;
        }

        /* DESCRIPTION */

        .journey-description {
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
        }

        .st-key-journey_forge_card:hover .journey-description,
        .st-key-journey_dream_card:hover .journey-description,
        .st-key-journey_surprise_card:hover .journey-description {
            opacity: 1;
            visibility: visible;
            max-height: 90px;
            margin-top: 2px;
            transform: translateY(0);
        }

        /* BUTTONS — same fill/glow/animation system as Blueprint actions. */

        .st-key-journey_forge_button button {
            width: calc(100% - 44px) !important;
            margin: 0 22px 22px !important;
            min-height: 48px !important;
            box-sizing: border-box !important;
            position: relative !important;
            isolation: isolate !important;
            overflow: visible !important;

            /* The shared helper owns the fill surface and hover light. */
            background: transparent !important;
            background-image: none !important;
            color: #D6B77E !important;
            -webkit-text-fill-color: #D6B77E !important;
            border: 1px solid rgba(214,183,126,.42) !important;
            border-radius: 7px !important;
            box-shadow: none !important;

            font-family: Georgia, serif !important;
            font-size: 14px !important;
            font-weight: 400 !important;
            letter-spacing: 0 !important;
            line-height: 1.5 !important;

            transition:
                color .22s ease,
                border-color .22s ease,
                transform .22s ease !important;
        }

        .st-key-journey_forge_button button:hover:not(:disabled) {
            background: transparent !important;
            background-image: none !important;
            color: #F0D39A !important;
            -webkit-text-fill-color: #F0D39A !important;
            border-color: #D6B77E !important;
            transform: translateY(-2px) !important;
        }

        .st-key-journey_forge_button button:active:not(:disabled) {
            transform: translateY(0) scale(.98) !important;
        }

        .st-key-journey_forge_button button:focus,
        .st-key-journey_forge_button button:focus-visible {
            outline: none !important;
            background: transparent !important;
            background-image: none !important;
            color: #D6B77E !important;
            -webkit-text-fill-color: #D6B77E !important;
            border-color: rgba(214,183,126,.42) !important;
            box-shadow: none !important;
        }

        .st-key-journey_forge_button button > div:first-child {
            position: relative !important;
            z-index: 2 !important;
            background: transparent !important;
        }

        .st-key-journey_forge_button button > svg.fable-button-border-reflection {
            z-index: 3 !important;
        }

        /* COMING SOON */

        .journey-coming-soon {
            box-sizing: border-box;
            width: calc(100% - 44px);

            margin: 0 22px 22px;
            padding: 13px;

            display: flex;
            align-items: center;
            justify-content: center;
            gap: 8px;

            color: var(--journey-inactive-gray);
            font-family: Georgia, serif;
            font-size: 14px;
            font-weight: 400;
            letter-spacing: 0;
            line-height: 1.5;
            text-align: center;
            text-transform: uppercase;

            border: 1px solid var(--journey-inactive-gray-border);
            border-radius: 7px;
            background: rgba(8, 11, 17, 0.54);

            /* Keep the original subtle lift/press feedback while remaining locked. */
            transition: transform .22s ease;
            user-select: none;
            cursor: default;
        }

        .journey-coming-soon:hover {
            transform: translateY(-2px);
        }

        .journey-coming-soon:active {
            transform: translateY(0) scale(.98);
        }

        /* CSS LOCK ICON */

        .journey-lock {
            position: relative;
            display: inline-block;
            width: 14px;
            height: 16px;
            flex: 0 0 14px;
            color: var(--journey-inactive-gray);
        }

        .journey-lock::before {
            content: "";
            position: absolute;
            top: 0;
            left: 3px;
            width: 8px;
            height: 9px;
            box-sizing: border-box;
            border: 1.5px solid currentColor;
            border-bottom: 0;
            border-radius: 6px 6px 0 0;
        }

        .journey-lock::after {
            content: "";
            position: absolute;
            left: 1px;
            bottom: 0;
            width: 12px;
            height: 9px;
            box-sizing: border-box;
            border: 1.5px solid currentColor;
            border-radius: 2px;
        }

        /* TOUCH DEVICES */

        @media (max-width: 800px) {

            .st-key-journey_forge_card .journey-description,
            .st-key-journey_dream_card .journey-description,
            .st-key-journey_surprise_card .journey-description {
                opacity: 1;
                visibility: visible;
                max-height: 90px;
                transform: none;
            }

        }

        /* SMALLER SCREENS */

        @media (max-width: 900px) {

            .st-key-journey_content > [data-testid="stVerticalBlock"] {
                min-height: auto;
                justify-content: flex-start;
            }

            .st-key-journey_forge_card,
            .st-key-journey_dream_card,
            .st-key-journey_surprise_card {
                height: 600px;
                margin-bottom: 18px;
            }

        }

        /* INACTIVE JOURNEY CARDS */

        .st-key-journey_dream_card,
        .st-key-journey_surprise_card {
            --journey-inactive-gray: #8E8A83;
            --journey-inactive-gray-border: rgba(142, 138, 131, 0.38);

            background: rgba(8, 11, 17, 0.54);
            border-color: var(--journey-inactive-gray-border);
            box-shadow: 0 8px 28px rgba(0, 0, 0, 0.20);
        }

        .st-key-journey_forge_card:hover {
            transform: translateY(-5px);
            border-color: rgba(214, 183, 126, 0.75);
            background: rgba(15, 17, 22, 0.88);
            box-shadow:
                0 12px 30px rgba(0, 0, 0, 0.3),
                0 0 18px rgba(214, 183, 126, 0.10);
        }

        .st-key-journey_dream_card:hover,
        .st-key-journey_surprise_card:hover {
            border-color: var(--journey-inactive-gray-border);
            background: rgba(8, 11, 17, 0.54);
            box-shadow: 0 8px 28px rgba(0, 0, 0, 0.20);
        }

        .st-key-journey_dream_card .journey-art,
        .st-key-journey_surprise_card .journey-art {
            filter: grayscale(0.85) brightness(0.65);
        }

        .st-key-journey_dream_card .journey-card-title,
        .st-key-journey_surprise_card .journey-card-title {
            color: var(--journey-inactive-gray);
        }

        .st-key-journey_dream_card .journey-card-rule,
        .st-key-journey_surprise_card .journey-card-rule {
            background: var(--journey-inactive-gray-border);
        }

        .st-key-journey_dream_card .journey-description,
        .st-key-journey_surprise_card .journey-description {
            color: var(--journey-inactive-gray);
        }

        .st-key-journey_dream_card .journey-coming-soon,
        .st-key-journey_surprise_card .journey-coming-soon {
            color: var(--journey-inactive-gray);
            border-color: var(--journey-inactive-gray-border);
            background: rgba(8, 11, 17, 0.54);
        }

        .st-key-journey_dream_card .journey-lock,
        .st-key-journey_surprise_card .journey-lock {
            color: var(--journey-inactive-gray);
        }

        </style>
        """
    )

    # TOP BAR

    render_navigation("journey", home_only=True)

    # CENTERED PAGE CONTENT

    with st.container(key="journey_content"):

        # PAGE HEADING

        st.html(
            """
            <h1 class="journey-title">
                Choose Your Creative Journey
            </h1>

            <div class="journey-subtitle">
                Three ways to bring your imagination to life
            </div>
            """
        )

        # JOURNEY CARDS

        columns = st.columns(3, gap="medium")

        for column, mode in zip(columns, modes):

            with column:

                with st.container(key=f"journey_{mode['key']}_card"):

                    st.html(
                        f"""
                        <div class="journey-card-inner">

                            <div
                                class="journey-art"
                                style="background-image: {mode['background']};"
                            >
                            </div>

                            <div class="journey-card-copy">

                                <div class="journey-card-heading">

                                    <div class="journey-card-title">
                                        {mode['title']}
                                    </div>

                                    <div class="journey-card-rule"></div>

                                </div>

                                <div class="journey-description">
                                    {mode['description']}
                                </div>

                            </div>

                        </div>
                        """
                    )

                    if mode["available"]:

                        st.button(
                            "CREATE A STORY  →",
                            key="journey_forge_button",
                            use_container_width=True,
                            on_click=navigate_to,
                            args=("concept",),
                        )

                    else:

                        st.html(
                            """
                            <div class="journey-coming-soon">
                                <span>COMING SOON</span>
                                <span class="journey-lock" aria-label="Locked"></span>
                            </div>
                            """
                        )

    # Use the same configured fill, inner/outer glow and animated SVG
    # reflection as the active Concept popup actions. This target is limited
    # to the available Create a Story button.
    with st.container(key="journey_button_border_helper"):
        components.html(
            build_gold_button_border_helper_html([
                {
                    "selector": ".st-key-journey_forge_button button",
                    "background": "#11151d",
                    "hoverBackground": "#383326",
                    "activeBackground": "#11151d",
                }
            ]),
            height=1,
            scrolling=False,
        )
