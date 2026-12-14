# ============================================================
# IMPORTS
# ============================================================

from ._assets import read_ui_asset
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


# ============================================================
# LOAD BACKGROUND
# ============================================================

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


# ============================================================
# RENDER JOURNEY
# ============================================================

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

    styles = read_ui_asset("journey_page.html")
    st.html(styles)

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


# ============================================================
# MANUAL TESTS
# ============================================================

if __name__ == "__main__":

    from unittest.mock import patch
    from tempfile import TemporaryDirectory
    from pathlib import Path

    # --------------------------------------------------------
    # TEST BACKGROUND IMAGE
    # --------------------------------------------------------

    with TemporaryDirectory() as folder:
        image_path = Path(folder) / "map.png"
        image_path.write_bytes(b"abc")
        with patch("__main__.ASSETS_DIR", Path(folder)):
            assert load_background("map.png") == "data:image/png;base64,YWJj"
            assert load_background("missing.png") is None

    print("BACKGROUND IMAGE PASSED")

    print("\n--- ALL TESTS PASSED ---")
