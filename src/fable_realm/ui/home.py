
import base64
from pathlib import Path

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


def load_video(filename):
    # Check the UI assets folder first, then project-level assets folders.
    # This keeps the video working if home.py is run from its package location.
    module_dir = Path(__file__).resolve().parent
    asset_dirs = [parent / "assets" for parent in (module_dir, *module_dir.parents)]

    candidates = []
    for asset_dir in asset_dirs:
        candidates.extend([
            asset_dir / filename,
            asset_dir / "hero(1).mp4",
            asset_dir / "hero_video.mp4",
        ])

    for video_path in candidates:
        if video_path.is_file():
            return video_path.read_bytes()

    # Also accept a differently suffixed hero MP4 without requiring a rename.
    for asset_dir in asset_dirs:
        if asset_dir.is_dir():
            matches = sorted(asset_dir.glob("hero*.mp4"))
            if matches:
                return matches[0].read_bytes()

    return None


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

    hero_video = load_video("hero.mp4")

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

        /* HERO VIDEO BACKGROUND */
        .st-key-landing_hero_video {{
            position: fixed !important;
            inset: 0 !important;
            width: 100vw !important;
            height: 100vh !important;
            min-height: 100vh !important;
            max-height: 100vh !important;
            margin: 0 !important;
            padding: 0 !important;
            overflow: hidden !important;
            z-index: 0 !important;
            pointer-events: none !important;
        }}

        .st-key-landing_hero_video > [data-testid="stVerticalBlock"] {{
            width: 100% !important;
            height: 100% !important;
            min-height: 100% !important;
            gap: 0 !important;
        }}

        .st-key-landing_hero_video [data-testid="stVideo"] {{
            position: fixed !important;
            inset: 0 !important;
            width: 100vw !important;
            height: 100vh !important;
            max-width: none !important;
            margin: 0 !important;
            padding: 0 !important;
            overflow: hidden !important;
            z-index: 0 !important;
            pointer-events: none !important;
            background: #080b11 !important;
        }}

        .st-key-landing_hero_video [data-testid="stVideo"] iframe {{
            position: absolute !important;
            inset: 0 !important;
            width: 100% !important;
            height: 100% !important;
            border: 0 !important;
        }}

        .st-key-landing_hero_video video {{
            width: 100% !important;
            height: 100% !important;
            object-fit: cover !important;
            object-position: center !important;
        }}

        /* Keep the established top-right language and sign-in controls intact. */
        .st-key-landing_content {{
            position: absolute !important;
            top: 27% !important;
            left: 67% !important;
            transform: translate(-50%, -50%);
            width: min(760px, 58vw) !important;
            z-index: 2;
        }}

        .landing-content {{
            position: relative;
            isolation: isolate;
            text-align: center;
            width: 100%;
            margin: 0 auto;
            padding: 0 15px;
            box-sizing: border-box;
        }}

        /* Keep the artwork fully visible behind the standalone brand mark. */

        /* FABLE REALM is the standalone brand mark. */
        .landing-title {{
            display: flex;
            align-items: center;
            justify-content: center;
            gap: clamp(10px, 1.1vw, 20px);
            color: #FFF0D0;
            font-family: Georgia, serif;
            font-size: clamp(48px, 6.1vw, 92px);
            font-weight: 600;
            letter-spacing: clamp(3px, .42vw, 7px);
            line-height: 1.08;
            margin: 0;
            white-space: nowrap;
            -webkit-text-stroke: 1px rgba(8, 6, 4, .58);
            paint-order: stroke fill;
            text-shadow:
                0 2px 2px rgba(0, 0, 0, .96),
                0 5px 10px rgba(0, 0, 0, .96),
                0 10px 28px rgba(0, 0, 0, .9),
                0 0 34px rgba(0, 0, 0, .48);
        }}

        .landing-title-star {{
            color: #D9B66F;
            display: inline-block;
            font-size: .42em;
            line-height: 1;
            text-shadow:
                0 0 9px rgba(217, 182, 111, .55),
                0 2px 12px rgba(0, 0, 0, .7);
        }}

        .landing-title-rule {{
            width: min(360px, 54%);
            height: 1px;
            margin: clamp(13px, 1.6vw, 23px) auto 0;
            background: linear-gradient(
                90deg,
                transparent 0%,
                rgba(217, 182, 111, .16) 12%,
                rgba(239, 211, 157, .82) 50%,
                rgba(217, 182, 111, .16) 88%,
                transparent 100%
            );
            box-shadow: 0 0 10px rgba(217, 182, 111, .2);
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
            text-shadow:
                0 2px 3px rgba(10, 6, 3, .8),
                0 3px 15px rgba(0, 0, 0, .72);
        }}

        .landing-welcome-title span {{
            display: block;
        }}

        .landing-welcome-title .landing-welcome-highlight {{
            color: #D9B66F;
            text-shadow:
                0 1px 3px rgba(10, 6, 3, .9),
                0 0 13px rgba(217, 182, 111, .2),
                0 3px 15px rgba(0, 0, 0, .72);
        }}

        .landing-welcome-description {{
            margin: 9px 0 0;
            color: #F0E4CF;
            font-family: Georgia, serif;
            font-size: 14px;
            font-weight: 400;
            line-height: 1.5;
            text-shadow:
                0 2px 3px rgba(10, 6, 3, .9),
                0 3px 12px rgba(0, 0, 0, .8);
        }}

        /* GAME-STYLE MAIN MENU */
        .st-key-landing_menu {{
            position: absolute !important;
            left: clamp(24px, 5vw, 72px) !important;
            top: 50% !important;
            transform: translateY(-50%);
            width: min(290px, 27vw) !important;
            z-index: 3;
            isolation: isolate;
        }}

        /* Irregular, feathered shadow around the welcome area and the full menu. */
        .st-key-landing_menu::before {{
            content: "";
            position: absolute;
            z-index: -1;
            pointer-events: none;
            /* Expand beyond the menu on every side, with a little extra room horizontally. */
            inset: -58px -82px -52px -68px;
            background:
                radial-gradient(
                    ellipse 43% 35% at 12% 13%,
                    rgba(4, 6, 9, .70) 0%,
                    rgba(4, 6, 9, .34) 58%,
                    transparent 100%
                ),
                radial-gradient(
                    ellipse 58% 42% at 38% 44%,
                    rgba(4, 6, 9, .66) 0%,
                    rgba(4, 6, 9, .38) 62%,
                    transparent 100%
                ),
                radial-gradient(
                    ellipse 46% 35% at 8% 82%,
                    rgba(4, 6, 9, .62) 0%,
                    rgba(4, 6, 9, .30) 64%,
                    transparent 100%
                ),
                radial-gradient(
                    ellipse 52% 32% at 88% 55%,
                    rgba(4, 6, 9, .38) 0%,
                    rgba(4, 6, 9, .18) 58%,
                    transparent 100%
                ),
                linear-gradient(
                    90deg,
                    rgba(4, 6, 9, .46) 0%,
                    rgba(4, 6, 9, .38) 48%,
                    rgba(4, 6, 9, .17) 76%,
                    transparent 100%
                );
            filter: blur(24px);
            opacity: .98;
            transform: scale(1.02);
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

        /* Preserve the original full-width menu widget containers. */
        .st-key-landing_new_story,
        .st-key-landing_continue,
        .st-key-landing_load_project,
        .st-key-landing_options,
        .st-key-landing_about {{
            width: 100% !important;
        }}

        /* MAIN MENU BUTTONS — same finish and interaction as map popup actions. */
        .st-key-landing_new_story button,
        .st-key-landing_continue button,
        .st-key-landing_load_project button,
        .st-key-landing_options button,
        .st-key-landing_about button {{
            width: 100% !important;
            min-height: 52px !important;
            box-sizing: border-box !important;
            padding: 0 19px !important;
            white-space: nowrap !important;
            text-align: left !important;
            position: relative !important;
            isolation: isolate !important;
            border: 1px solid rgba(214,183,126,.42) !important;
            border-radius: 7px !important;
            background: transparent !important;
            background-image: none !important;
            color: #D6B77E !important;
            -webkit-text-fill-color: #D6B77E !important;
            font-family: Georgia, serif !important;
            font-size: 14px !important;
            font-weight: 400 !important;
            letter-spacing: 0 !important;
            box-shadow: none !important;
            filter: none !important;
            opacity: 1 !important;
            cursor: pointer !important;
            transition:
                color .22s ease,
                border-color .22s ease,
                transform .22s ease !important;
        }}

        .st-key-landing_new_story button:hover:not(:disabled),
        .st-key-landing_continue button:hover:not(:disabled),
        .st-key-landing_load_project button:hover:not(:disabled),
        .st-key-landing_options button:hover:not(:disabled),
        .st-key-landing_about button:hover:not(:disabled) {{
            color: #F0D39A !important;
            -webkit-text-fill-color: #F0D39A !important;
            border-color: #D6B77E !important;
            transform: translateY(-2px) !important;
        }}

        .st-key-landing_new_story button:active:not(:disabled),
        .st-key-landing_continue button:active:not(:disabled),
        .st-key-landing_load_project button:active:not(:disabled),
        .st-key-landing_options button:active:not(:disabled),
        .st-key-landing_about button:active:not(:disabled) {{
            color: #F0D39A !important;
            -webkit-text-fill-color: #F0D39A !important;
            transform: translateY(0) scale(.98) !important;
        }}

        .st-key-landing_new_story button:focus:not(:active),
        .st-key-landing_new_story button:focus-visible:not(:active),
        .st-key-landing_continue button:focus:not(:active),
        .st-key-landing_continue button:focus-visible:not(:active),
        .st-key-landing_load_project button:focus:not(:active),
        .st-key-landing_load_project button:focus-visible:not(:active),
        .st-key-landing_options button:focus:not(:active),
        .st-key-landing_options button:focus-visible:not(:active),
        .st-key-landing_about button:focus:not(:active),
        .st-key-landing_about button:focus-visible:not(:active) {{
            outline: none !important;
            color: #D6B77E !important;
            -webkit-text-fill-color: #D6B77E !important;
            border-color: rgba(214,183,126,.42) !important;
        }}

        /* Match the map popup's glass treatment. Its parent panel uses
           blur(3px) saturate(1.05); Homepage needs the same treatment on each
           button fill because the buttons sit directly over the illustration. */
        .st-key-landing_new_story button::before,
        .st-key-landing_continue button::before,
        .st-key-landing_load_project button::before,
        .st-key-landing_options button::before,
        .st-key-landing_about button::before {{
            -webkit-backdrop-filter: blur(3px) saturate(1.05) !important;
            backdrop-filter: blur(3px) saturate(1.05) !important;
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
        if hero_video:
            with st.container(key="landing_hero_video"):
                st.video(
                    hero_video,
                    format="video/mp4",
                    autoplay=True,
                    loop=True,
                    muted=True,
                )

        # Do not alter the established top-right language and sign-in controls.
        render_navigation("home", hero=True)

        with st.container(key="landing_content"):
            st.html(
                """
                <div class="landing-content">
                    <h1 class="landing-title">
                        <span>FABLE</span><span class="landing-title-star">✦</span><span>REALM</span>
                    </h1>
                    <div class="landing-title-rule"></div>
                </div>
                """
            )

        with st.container(key="landing_menu"):
            st.html(
                """
                <div class="landing-welcome">
                    <h2 class="landing-welcome-title">
                        <span>Welcome back,</span>
                        <span class="landing-welcome-highlight">Storyteller.</span>
                    </h2>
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

    # All five actions share the popup fill and glow. Only NEW STORY gets
    # the moving SVG reflection; the other four keep a static gold outline.
    with st.container(key="landing_button_border_helper"):
        components.html(
            build_gold_button_border_helper_html([
                {
                    "selector": ".st-key-landing_new_story button",
                    "background": (
                        "linear-gradient(135deg, "
                        "rgba(4, 7, 12, .40) 0%, "
                        "rgba(4, 7, 12, .44) 46%, "
                        "rgba(4, 7, 12, .48) 100%)"
                    ),
                    "hoverBackground": (
                        "linear-gradient(135deg, "
                        "rgba(56, 51, 38, .78) 0%, "
                        "rgba(56, 51, 38, .78) 46%, "
                        "rgba(56, 51, 38, .78) 100%)"
                    ),
                    "activeBackground": (
                        "linear-gradient(135deg, "
                        "rgba(4, 7, 12, .48) 0%, "
                        "rgba(4, 7, 12, .52) 46%, "
                        "rgba(4, 7, 12, .56) 100%)"
                    ),
                },
                {
                    "selector": ".st-key-landing_continue button",
                    "activeSelector": "#fable-home-action-without-moving-reflection",
                    "background": (
                        "linear-gradient(135deg, "
                        "rgba(4, 7, 12, .40) 0%, "
                        "rgba(4, 7, 12, .44) 46%, "
                        "rgba(4, 7, 12, .48) 100%)"
                    ),
                    "hoverBackground": (
                        "linear-gradient(135deg, "
                        "rgba(56, 51, 38, .78) 0%, "
                        "rgba(56, 51, 38, .78) 46%, "
                        "rgba(56, 51, 38, .78) 100%)"
                    ),
                    "activeBackground": (
                        "linear-gradient(135deg, "
                        "rgba(4, 7, 12, .48) 0%, "
                        "rgba(4, 7, 12, .52) 46%, "
                        "rgba(4, 7, 12, .56) 100%)"
                    ),
                },
                {
                    "selector": ".st-key-landing_load_project button",
                    "activeSelector": "#fable-home-action-without-moving-reflection",
                    "background": (
                        "linear-gradient(135deg, "
                        "rgba(4, 7, 12, .40) 0%, "
                        "rgba(4, 7, 12, .44) 46%, "
                        "rgba(4, 7, 12, .48) 100%)"
                    ),
                    "hoverBackground": (
                        "linear-gradient(135deg, "
                        "rgba(56, 51, 38, .78) 0%, "
                        "rgba(56, 51, 38, .78) 46%, "
                        "rgba(56, 51, 38, .78) 100%)"
                    ),
                    "activeBackground": (
                        "linear-gradient(135deg, "
                        "rgba(4, 7, 12, .48) 0%, "
                        "rgba(4, 7, 12, .52) 46%, "
                        "rgba(4, 7, 12, .56) 100%)"
                    ),
                },
                {
                    "selector": ".st-key-landing_options button",
                    "activeSelector": "#fable-home-action-without-moving-reflection",
                    "background": (
                        "linear-gradient(135deg, "
                        "rgba(4, 7, 12, .40) 0%, "
                        "rgba(4, 7, 12, .44) 46%, "
                        "rgba(4, 7, 12, .48) 100%)"
                    ),
                    "hoverBackground": (
                        "linear-gradient(135deg, "
                        "rgba(56, 51, 38, .78) 0%, "
                        "rgba(56, 51, 38, .78) 46%, "
                        "rgba(56, 51, 38, .78) 100%)"
                    ),
                    "activeBackground": (
                        "linear-gradient(135deg, "
                        "rgba(4, 7, 12, .48) 0%, "
                        "rgba(4, 7, 12, .52) 46%, "
                        "rgba(4, 7, 12, .56) 100%)"
                    ),
                },
                {
                    "selector": ".st-key-landing_about button",
                    "activeSelector": "#fable-home-action-without-moving-reflection",
                    "background": (
                        "linear-gradient(135deg, "
                        "rgba(4, 7, 12, .40) 0%, "
                        "rgba(4, 7, 12, .44) 46%, "
                        "rgba(4, 7, 12, .48) 100%)"
                    ),
                    "hoverBackground": (
                        "linear-gradient(135deg, "
                        "rgba(56, 51, 38, .78) 0%, "
                        "rgba(56, 51, 38, .78) 46%, "
                        "rgba(56, 51, 38, .78) 100%)"
                    ),
                    "activeBackground": (
                        "linear-gradient(135deg, "
                        "rgba(4, 7, 12, .48) 0%, "
                        "rgba(4, 7, 12, .52) 46%, "
                        "rgba(4, 7, 12, .56) 100%)"
                    ),
                },
            ]),
            height=1,
            scrolling=False,
        )
