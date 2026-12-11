from pathlib import Path
import base64
import mimetypes

import streamlit as st
from src.fable_realm.ui.navigation import navigate_to, render_navigation
from src.fable_realm.ui.buttons import (
    BUTTON_GOLD_MOVING,
    BUTTON_INACTIVE,
    render_button_system,
)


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

        /* Anchor the workspace to the viewport so preceding navigation and
           Streamlit helper elements cannot change its vertical position. */
        .st-key-journey_content {
            --journey-side-padding: clamp(24px, 5vw, 64px);
            position: fixed !important;
            inset: 0 !important;
            box-sizing: border-box !important;
            width: 100% !important;
            max-width: calc(1500px + 2 * var(--journey-side-padding)) !important;
            margin: 0 auto !important;
            padding: 88px var(--journey-side-padding) 30px !important;
            display: flex !important;
            flex-direction: column;
            justify-content: safe center;
            overflow: auto;
            overscroll-behavior-y: contain;
        }

        .st-key-journey_content > [data-testid="stVerticalBlock"] {
            flex: 0 0 auto;
            width: 100%;
        }

        /* Keep the same safe space above and below when there is room.
           On shorter screens, the workspace can scroll from the heading. */
        @media (min-width: 901px) and (min-height: 850px) {
            .st-key-journey_content {
                padding-bottom: 88px !important;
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

        /* BUTTON PLACEMENT — appearance and interaction are owned by buttons.py. */

        .st-key-journey_forge_button button {
            width: calc(100% - 44px) !important;
            margin: 0 22px 22px !important;
        }

        /* INACTIVE BUTTON PLACEMENT — visual style comes from buttons.py. */

        .journey-coming-soon {
            box-sizing: border-box;
            width: calc(100% - 44px);
            margin: 0 22px 22px;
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

            .st-key-journey_content {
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
                                <span class="fable-button__label">COMING SOON</span>
                                <span class="fable-button__lock" aria-label="Locked"></span>
                            </div>
                            """
                        )

    # Register all Journey actions with the global button design system.
    # The locked options remain non-interactive HTML controls; the shared
    # runtime applies BUTTON_INACTIVE without adding click/navigation behavior.
    render_button_system(
        [
            {
                "selector": ".st-key-journey_forge_button button",
                "variant": BUTTON_GOLD_MOVING,
            },
            {
                "selector": ".st-key-journey_dream_card .journey-coming-soon",
                "variant": BUTTON_INACTIVE,
                "moving_light": False,
            },
            {
                "selector": ".st-key-journey_surprise_card .journey-coming-soon",
                "variant": BUTTON_INACTIVE,
                "moving_light": False,
            },
        ],
        helper_key="journey_button_system",
    )
