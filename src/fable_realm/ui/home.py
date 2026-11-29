from pathlib import Path
import base64

import streamlit as st

from src.fable_realm.ui.navigation import render_navigation

ASSETS_DIR = Path(__file__).parent / "assets"


def load_background(filename):

    image_path = ASSETS_DIR / filename

    if not image_path.exists():
        return None

    image_data = base64.b64encode(
        image_path.read_bytes()
    ).decode("utf-8")

    return f"data:image/png;base64,{image_data}"


def render_home():

    hero_image = load_background("hero.png")

    if hero_image:

        background = (
            "linear-gradient("
            "rgba(8, 10, 15, 0.35), "
            "rgba(8, 10, 15, 0.45)"
            f"), url('{hero_image}')"
        )

    else:

        background = (
            "linear-gradient(135deg, #10141d, #27231d, #0b0e14)"
        )

    # CUSTOM STYLING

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

        /* FULLSCREEN LANDING SCREEN */

        .st-key-landing_screen {{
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
            background-size: 108% 108%;
            background-position: 50% 48%;
            background-repeat: no-repeat;
            animation: landingBackgroundDrift 32s ease-in-out infinite alternate;

            overflow: hidden;
            z-index: 1;
        }}

        @keyframes landingBackgroundDrift {{
            from {{
                background-position: 50% 46%;
            }}

            to {{
                background-position: 50% 54%;
            }}
        }}

        @media (prefers-reduced-motion: reduce) {{
            .st-key-landing_screen {{
                animation: none;
            }}
        }}

        /* CONTENT POSITIONING */

        .st-key-landing_screen > [data-testid="stVerticalBlock"] {{
            position: relative;
            z-index: 1;
            height: 100%;
            min-height: 0;
            justify-content: space-between;
        }}

        /* BRAND */

        .landing-brand {{
            color: #D6B77E;
            font-family: Georgia, serif;
            font-size: 17px;
            letter-spacing: 4px;
        }}

        /* TOP BAR PLACEHOLDERS */

        .landing-language,
        .landing-login {{
            display: flex;
            align-items: center;
            justify-content: center;
            box-sizing: border-box;
            min-height: 42px;
            padding: 10px 14px;

            background: rgba(8, 10, 15, 0.35);
            color: #D6B77E;

            border: 1px solid rgba(184, 154, 98, 0.35);
            border-radius: 6px;

            font-size: 12px;
            font-weight: 600;
            letter-spacing: 1px;
            white-space: nowrap;
        }}

        .landing-language {{
            color: #E0D6C4;
            border-color: rgba(255, 255, 255, 0.20);
            border-radius: 25px;
        }}

        .landing-language-icon {{
            margin-right: 7px;
            color: #D6B77E;
        }}

        .landing-placeholder-mark {{
            margin-left: 8px;
            color: rgba(214, 183, 126, 0.65);
        }}

        /* MAIN CONTENT */

        .landing-content {{
            text-align: center;
            max-width: 850px;
            margin: 30px auto;
            padding: 35px 15px;
        }}

        .landing-emblem {{
            color: #D6B77E;
            font-size: 42px;
            margin-bottom: 12px;
            animation: landingEmblemGlow 5s ease-in-out infinite alternate;
        }}

        @keyframes landingEmblemGlow {{
            from {{
                opacity: 0.78;
                text-shadow: 0 0 8px rgba(214, 183, 126, 0.15);
            }}

            to {{
                opacity: 1;
                text-shadow: 0 0 22px rgba(214, 183, 126, 0.45);
            }}
        }}

        @media (prefers-reduced-motion: reduce) {{
            .landing-emblem {{
                animation: none;
            }}
        }}

        .landing-title {{
            color: #F1E6D2;
            font-family: Georgia, serif;
            font-size: clamp(46px, 6vw, 82px);
            font-weight: 500;
            letter-spacing: 3px;
            line-height: 1.1;
            margin: 0;
            text-shadow: 0 3px 20px rgba(0, 0, 0, 0.4);
        }}

        .landing-subtitle {{
            color: #D6B77E;
            font-size: 11px;
            letter-spacing: 5px;
            margin-top: 22px;
        }}

        .landing-description {{
            color: #E0DBD2;
            font-family: Georgia, serif;
            font-size: clamp(17px, 2vw, 20px);
            line-height: 1.7;
            margin: 35px auto;
            max-width: 650px;
            text-shadow: 0 2px 12px rgba(0, 0, 0, 0.45);
        }}

        /* GET STARTED BUTTON */

        .st-key-landing_get_started button {{
            background: linear-gradient(135deg, #D6B77E, #A7834A) !important;
            color: #17130D !important;
            border: 1px solid #D6B77E !important;
            border-radius: 7px !important;
            min-height: 52px;
            font-size: 15px;
            font-weight: 700;
            letter-spacing: 1px;
        }}

        .st-key-landing_get_started button:hover {{
            background: #E3C995 !important;
            border-color: #E3C995 !important;
        }}

        /* SMALL SCREENS */

        @media (max-width: 700px) {{
            .st-key-landing_screen {{
                padding: 20px 18px;
                background-size: auto 108%;
            }}

            .landing-brand {{
                font-size: 13px;
                letter-spacing: 2px;
            }}

            .landing-language,
            .landing-login {{
                min-height: 38px;
                padding: 8px 10px;
                font-size: 10px;
                letter-spacing: 0.5px;
            }}

            .landing-content {{
                padding: 20px 8px;
            }}

            .landing-subtitle {{
                font-size: 9px;
                letter-spacing: 3px;
            }}

            .landing-description {{
                margin: 25px auto;
            }}
        }}

        </style>
        """
    )

    # LANDING SCREEN

    with st.container(key="landing_screen"):

        # TOP BAR

        render_navigation("home")

        # MAIN CONTENT

        st.html("""
        <div class="landing-content">

            <div class="landing-emblem">
                ✦
            </div>

            <h1 class="landing-title">
                FABLE REALM
            </h1>

            <div class="landing-subtitle">
                AI CREATIVE WRITING STUDIO
            </div>

            <p class="landing-description">
                Turn a spark of imagination into a story worth remembering.
            </p>

        </div>
        """)

        # GET STARTED

        left, center, right = st.columns([1, 1.3, 1])

        with center:

            if st.button(
                "GET STARTED  →",
                key="landing_get_started",
                use_container_width=True,
            ):

                st.session_state["current_page"] = "journey"
                st.rerun()