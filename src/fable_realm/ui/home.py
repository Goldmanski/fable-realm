from pathlib import Path
import base64

import streamlit as st
import streamlit.components.v1 as components

from src.fable_realm.ui.navigation import navigate_to, render_navigation
from src.fable_realm.ui.gold_button_border import build_gold_button_border_helper_html
from src.fable_realm.ui.settings import render_settings
from src.fable_realm.ui.about import render_about


ASSETS_DIR = Path(__file__).parent / "assets"


def load_background(filename):
    image_path = ASSETS_DIR / filename

    if not image_path.exists():
        return None

    image_data = base64.b64encode(image_path.read_bytes()).decode("utf-8")
    return f"data:image/png;base64,{image_data}"


def open_settings():
    st.session_state["home_subpage"] = "settings"


def open_about():
    st.session_state["home_subpage"] = "about"


def show_continue_placeholder():
    st.toast("Continue will be available when project saving is implemented.")


def show_library_placeholder():
    st.toast("Your project library will be available when project saving is implemented.")


def render_home():
    subpage = st.session_state.get("home_subpage")

    if subpage == "settings":
        render_settings()
        return

    if subpage == "about":
        render_about()
        return

    hero_image = load_background("hero.png")

    if hero_image:
        background = (
            "linear-gradient("
            "rgba(8, 10, 15, 0.18), "
            "rgba(8, 10, 15, 0.24)"
            f"), url('{hero_image}')"
        )
    else:
        background = "linear-gradient(135deg, #10141d, #27231d, #0b0e14)"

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

        [data-testid="stMain"] {{
            overflow: hidden !important;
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
            background-repeat: no-repeat;
            isolation: isolate;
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

        /* Keep the established top-right language and sign-in controls intact. */
        .st-key-landing_content {{
            position: absolute !important;
            top: calc(44% + clamp(20px, 2vh, 30px)) !important;
            left: 67% !important;
            transform: translate(-50%, -50%);
            width: min(760px, 58vw) !important;
            z-index: 2;
        }}

        .landing-content {{
            text-align: center;
            width: 100%;
            margin: 0 auto;
            padding: 0 15px;
            box-sizing: border-box;
        }}

        .landing-title {{
            display: flex;
            align-items: center;
            justify-content: center;
            gap: clamp(10px, 1.1vw, 20px);
            color: #F1E6D2;
            font-family: Georgia, serif;
            font-size: clamp(42px, 5.3vw, 78px);
            font-weight: 500;
            letter-spacing: 3px;
            line-height: 1.1;
            margin: 0;
            white-space: nowrap;
            text-shadow: 0 3px 20px rgba(0, 0, 0, 0.4);
        }}

        .landing-title-star {{
            color: #D6B77E;
            display: inline-block;
            font-size: .48em;
            line-height: 1;
            text-shadow: 0 0 18px rgba(214, 183, 126, .28);
        }}

        .landing-description {{
            color: #E0DBD2;
            font-family: Georgia, serif;
            font-size: clamp(18px, 1.8vw, 24px);
            line-height: 1.5;
            margin: 18px auto 0;
            max-width: 700px;
            text-shadow: 0 2px 12px rgba(0, 0, 0, 0.45);
        }}

        /* WELCOME MESSAGE ABOVE THE MAIN MENU */
        .landing-welcome {{
            margin: 0 0 13px 2px;
            text-align: left;
        }}

        .landing-welcome-title {{
            margin: 0;
            color: #F1E6D2;
            font-family: Georgia, serif;
            font-size: clamp(27px, 2.05vw, 34px);
            font-weight: 500;
            line-height: 1.18;
            letter-spacing: 0;
            text-shadow: 0 2px 14px rgba(0, 0, 0, .5);
        }}

        .landing-welcome-description {{
            margin: 9px 0 0;
            color: rgba(224, 214, 196, .76);
            font-family: Georgia, serif;
            font-size: 14px;
            font-weight: 400;
            line-height: 1.5;
            text-shadow: 0 2px 10px rgba(0, 0, 0, .45);
        }}

        /* GAME-STYLE MAIN MENU */
        .st-key-landing_menu {{
            position: absolute !important;
            left: clamp(24px, 5vw, 72px) !important;
            top: 50% !important;
            transform: translateY(-50%);
            width: min(290px, 27vw) !important;
            z-index: 3;
        }}

        .st-key-landing_menu > [data-testid="stVerticalBlock"] {{
            gap: 11px !important;
        }}

        .landing-menu-heading {{
            color: #D6B77E;
            font-family: Georgia, serif;
            font-size: 13px;
            font-weight: 600;
            letter-spacing: 3px;
            margin: 0 0 7px 2px;
            text-shadow: 0 2px 12px rgba(0,0,0,.5);
        }}

        .landing-menu-rule {{
            width: 100%;
            height: 1px;
            margin: 0 0 5px;
            background: linear-gradient(90deg, rgba(214,183,126,.78), rgba(214,183,126,.08));
        }}

        .st-key-landing_new_story,
        .st-key-landing_continue,
        .st-key-landing_load_project,
        .st-key-landing_options,
        .st-key-landing_about {{
            width: 100% !important;
        }}

        .st-key-landing_new_story button,
        .st-key-landing_continue button,
        .st-key-landing_load_project button,
        .st-key-landing_options button,
        .st-key-landing_about button {{
            width: 100% !important;
            min-height: 50px !important;
            box-sizing: border-box !important;
            border-radius: 6px !important;
            font-family: Georgia, serif !important;
            font-size: 14px !important;
            font-weight: 600 !important;
            letter-spacing: 1.15px !important;
            text-align: left !important;
            padding: 0 19px !important;
            transition: transform .22s ease, box-shadow .22s ease, border-color .22s ease, background .22s ease, color .22s ease !important;
        }}

        .st-key-landing_new_story button {{
            background: linear-gradient(135deg, #D6B77E, #A7834A) !important;
            color: #17130D !important;
            border: 1px solid #D6B77E !important;
            box-shadow: 0 5px 20px rgba(193,143,65,.2), inset 0 1px rgba(255,255,255,.2) !important;
        }}

        .st-key-landing_new_story button:hover {{
            background: #E3C995 !important;
            border-color: #E3C995 !important;
            transform: translateY(-4px) !important;
            box-shadow: 0 8px 24px rgba(0,0,0,.28), 0 0 16px rgba(214,183,126,.14) !important;
        }}

        .st-key-landing_continue button,
        .st-key-landing_load_project button,
        .st-key-landing_options button,
        .st-key-landing_about button {{
            background: rgba(8, 10, 15, .55) !important;
            color: #E0D6C4 !important;
            border: 1px solid rgba(184,154,98,.48) !important;
            box-shadow: inset 2px 0 rgba(214,183,126,.35) !important;
        }}

        .st-key-landing_continue button:hover,
        .st-key-landing_load_project button:hover,
        .st-key-landing_options button:hover,
        .st-key-landing_about button:hover {{
            background: rgba(184,154,98,.17) !important;
            color: #F1E6D2 !important;
            border-color: #D6B77E !important;
            transform: translateY(-4px) !important;
            box-shadow: 0 8px 22px rgba(0,0,0,.25), inset 3px 0 #D6B77E !important;
        }}

        .st-key-landing_new_story button:active:not(:disabled),
        .st-key-landing_continue button:active:not(:disabled),
        .st-key-landing_load_project button:active:not(:disabled),
        .st-key-landing_options button:active:not(:disabled),
        .st-key-landing_about button:active:not(:disabled) {{
            transform: translateY(0) scale(.98) !important;
            filter: none !important;
            box-shadow: none !important;
        }}

        .st-key-landing_new_story button:focus,
        .st-key-landing_new_story button:focus-visible {{
            outline: none !important;
            box-shadow: none !important;
            border-color: #D6B77E !important;
        }}

        .st-key-landing_continue button:focus,
        .st-key-landing_continue button:focus-visible,
        .st-key-landing_load_project button:focus,
        .st-key-landing_load_project button:focus-visible,
        .st-key-landing_options button:focus,
        .st-key-landing_options button:focus-visible,
        .st-key-landing_about button:focus,
        .st-key-landing_about button:focus-visible {{
            outline: none !important;
            box-shadow: inset 2px 0 #D6B77E !important;
            border-color: #D6B77E !important;
        }}

        /* Hidden helper does not affect the page layout. */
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

        @media (max-width: 850px) {{
            .st-key-landing_screen {{
                padding: 20px 18px;
                background-size: auto 108%;
            }}

            .st-key-landing_content {{
                left: 66% !important;
                top: 34% !important;
                width: 58vw !important;
            }}

            .landing-title {{
                gap: 7px;
                font-size: clamp(28px, 5.5vw, 46px);
                letter-spacing: 1px;
            }}

            .landing-description {{
                margin-top: 12px;
                font-size: clamp(14px, 2.2vw, 18px);
            }}

            .st-key-landing_menu {{
                left: 18px !important;
                width: min(250px, 34vw) !important;
            }}

            .st-key-landing_menu > [data-testid="stVerticalBlock"] {{
                gap: 8px !important;
            }}

            .st-key-landing_new_story button,
            .st-key-landing_continue button,
            .st-key-landing_load_project button,
            .st-key-landing_options button,
            .st-key-landing_about button {{
                min-height: 44px !important;
                padding: 0 13px !important;
                font-size: 11px !important;
            }}
        }}

        @media (max-width: 560px) {{
            .st-key-landing_content {{
                top: 25% !important;
                left: 50% !important;
                width: calc(100vw - 32px) !important;
            }}

            .st-key-landing_menu {{
                top: 62% !important;
                left: 50% !important;
                transform: translate(-50%, -50%);
                width: min(310px, calc(100vw - 48px)) !important;
            }}

            .st-key-landing_menu > [data-testid="stVerticalBlock"] {{
                gap: 7px !important;
            }}

            .landing-menu-heading {{
                text-align: center;
            }}

            .landing-menu-rule {{
                background: linear-gradient(90deg, transparent, rgba(214,183,126,.78), transparent);
            }}
        }}
        </style>
        """
    )

    with st.container(key="landing_screen"):
        # Do not alter the established top-right language and sign-in controls.
        render_navigation("home", hero=True)

        with st.container(key="landing_content"):
            st.html(
                """
                <div class="landing-content">
                    <h1 class="landing-title">
                        <span>FABLE</span><span class="landing-title-star">✦</span><span>REALM</span>
                    </h1>
                    <p class="landing-description">
                        Where ideas unfold into fables.
                    </p>
                </div>
                """
            )

        with st.container(key="landing_menu"):
            st.html(
                """
                <div class="landing-welcome">
                    <h2 class="landing-welcome-title">Welcome back, Storyteller.</h2>
                    <p class="landing-welcome-description">
                        Every great story deserves another chapter.
                    </p>
                </div>
                <div class="landing-menu-heading">MAIN MENU</div>
                <div class="landing-menu-rule"></div>
                """
            )

            st.button(
                "✦  NEW STORY",
                key="landing_new_story",
                use_container_width=True,
                on_click=navigate_to,
                args=("journey",),
            )
            st.button(
                "▶  CONTINUE",
                key="landing_continue",
                use_container_width=True,
                on_click=show_continue_placeholder,
            )
            st.button(
                "▣  LOAD PROJECT",
                key="landing_load_project",
                use_container_width=True,
                on_click=show_library_placeholder,
            )
            st.button(
                "⚙  OPTIONS",
                key="landing_options",
                use_container_width=True,
                on_click=open_settings,
            )
            st.button(
                "ⓘ  ABOUT",
                key="landing_about",
                use_container_width=True,
                on_click=open_about,
            )

    # Keep the animated gold reflection, now attached only to NEW STORY.
    with st.container(key="landing_button_border_helper"):
        components.html(
            build_gold_button_border_helper_html(
                ".st-key-landing_new_story button"
            ),
            height=1,
            scrolling=False,
        )
