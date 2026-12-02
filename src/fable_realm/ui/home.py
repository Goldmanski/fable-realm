from pathlib import Path
import base64

import streamlit as st
import streamlit.components.v1 as components

from src.fable_realm.ui.navigation import render_navigation
from src.fable_realm.ui.gold_button_border import build_gold_button_border_helper_html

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

    st.html(
        f"""
        <style>

        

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
            background-position: 50% 50%;
            isolation: isolate;
            background-repeat: no-repeat;

            overflow: hidden;
            z-index: 1;
        }}

        .st-key-landing_screen > [data-testid="stVerticalBlock"] {{
            position: relative;
            display: block !important;
            z-index: 1;
            height: 100%;
            min-height: 0;
        }}

        .st-key-landing_content {{
            position: absolute !important;
            top: calc(43% + clamp(28px, 3vh, 36px)) !important;
            left: 50% !important;
            transform: translate(-50%, -50%);
            width: min(850px, calc(100vw - 48px)) !important;
            z-index: 2;
        }}

        

        .landing-brand {{
            color: #D6B77E;
            font-family: Georgia, serif;
            font-size: 17px;
            letter-spacing: 4px;
        }}

        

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

        

        .landing-content {{
            text-align: center;
            width: 100%;
            max-width: none;
            margin: 0 auto;
            padding: 0 15px;
            box-sizing: border-box;
        }}

        .landing-title-star {{
            color: #D6B77E;
            display: inline-block;
            font-size: .48em;
            line-height: 1;
            text-shadow: 0 0 18px rgba(214, 183, 126, .28);
        }}

        .landing-title {{
            display: flex;
            align-items: center;
            justify-content: center;
            gap: clamp(10px, 1.1vw, 20px);
            color: #F1E6D2;
            font-family: Georgia, serif;
            font-size: clamp(46px, 6vw, 82px);
            font-weight: 500;
            letter-spacing: 3px;
            line-height: 1.1;
            margin: 0;
            white-space: nowrap;
            text-shadow: 0 3px 20px rgba(0, 0, 0, 0.4);
        }}

        .landing-description {{
            color: #E0DBD2;
            font-family: Georgia, serif;
            font-size: clamp(19px, 2.1vw, 24px);
            line-height: 1.5;
            margin: 18px auto 0;
            max-width: 700px;
            text-shadow: 0 2px 12px rgba(0, 0, 0, 0.45);
        }}

        

        .st-key-landing_get_started button {{
            background: linear-gradient(135deg, #D6B77E, #A7834A) !important;
            color: #17130D !important;
            border: 1px solid #D6B77E !important;
            border-radius: 7px !important;
            min-height: 52px;
            font-size: 15px;
            font-weight: 700;
            letter-spacing: 1px;
            transition: transform 0.22s ease, box-shadow 0.22s ease, border-color 0.22s ease, filter 0.22s ease !important;
        }}

        .st-key-landing_get_started {{
            position: fixed !important;
            left: 50% !important;
            bottom: clamp(48px, 8vh, 88px) !important;
            transform: translateX(-50%) !important;
            width: min(680px, calc(100vw - 48px)) !important;
            z-index: 1000002 !important;
        }}

        .st-key-landing_get_started button:hover {{
            background: #E3C995 !important;
            border-color: #E3C995 !important;
            transform: translateY(-2px) !important;
        }}

        .st-key-landing_get_started button:active:not(:disabled) {{
            transform: translateY(0) scale(0.98) !important;
            filter: none !important;
            box-shadow: none !important;
        }}

        .st-key-landing_get_started button:focus,
        .st-key-landing_get_started button:focus-visible {{
            outline: none !important;
            box-shadow: none !important;
            border-color: #D6B77E !important;
            color: #17130D !important;
            background: linear-gradient(135deg, #D6B77E, #A7834A) !important;
        }}

        /* The helper is fixed and does not participate in the landing layout. */
        .st-key-landing_button_border_helper {{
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
        }}

        .st-key-landing_button_border_helper iframe {{
            display: block !important;
            width: 1px !important;
            height: 1px !important;
            border: 0 !important;
        }}

        

        @media (max-width: 700px) {{
            .st-key-landing_screen {{
                padding: 20px 18px;
                background-size: auto 108%;
            }}

            .st-key-landing_content {{
                top: calc(42% + clamp(20px, 2.5vh, 30px)) !important;
                width: calc(100vw - 28px) !important;
            }}

            .landing-brand {{
                font-size: 13px;
                letter-spacing: 2px;
            }}

            .landing-title {{
                gap: clamp(7px, 2vw, 12px);
                font-size: clamp(30px, 8vw, 48px);
                letter-spacing: 1px;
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

            .landing-description {{
                margin: 16px auto 0;
                font-size: 18px;
            }}

            .st-key-landing_get_started {{
                bottom: 36px !important;
                width: calc(100vw - 36px) !important;
            }}
        }}

        </style>

        """
    )

    with st.container(key="landing_screen"):

        render_navigation("home", hero=True)

        with st.container(key="landing_content"):
            st.html("""
            <div class="landing-content">

                <h1 class="landing-title">
                    <span>FABLE</span><span class="landing-title-star">✦</span><span>REALM</span>
                </h1>

                <p class="landing-description">
                    Where ideas unfold into fables.
                </p>

            </div>
            """)

        left, center, right = st.columns([1, 1.3, 1])

        with center:
            if st.button(
                "GET STARTED  →",
                key="landing_get_started",
                use_container_width=True,
            ):

                st.session_state["current_page"] = "journey"
                st.rerun()

    # The effect is restricted to the GET STARTED transition button.
    with st.container(key="landing_button_border_helper"):
        components.html(
            build_gold_button_border_helper_html(
                ".st-key-landing_get_started button"
            ),
            height=1,
            scrolling=False,
        )
