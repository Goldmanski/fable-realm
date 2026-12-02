import streamlit as st
import streamlit.components.v1 as components

from src.fable_realm.bootstrap import create_services

from src.fable_realm.ui.home import render_home
from src.fable_realm.ui.journey import render_journey
from src.fable_realm.ui.concept import render_concept
from src.fable_realm.ui.blueprint import render_blueprint
from src.fable_realm.ui.navigation import navigate_to


st.set_page_config(
    page_title="Fable Realm",
    page_icon="📖",
    layout="wide",
)


# GLOBAL UI STYLING

st.html("""
<style>

/* HIDE NATIVE STREAMLIT TOOLBAR */

header[data-testid="stHeader"] {
    display: none !important;
}

[data-testid="stToolbar"] {
    display: none !important;
}

#MainMenu {
    display: none !important;
}

footer {
    display: none !important;
}

/* GENERAL APP BACKGROUND */

html,
body {
    overflow-anchor: none !important;
    scrollbar-gutter: stable !important;
}

[data-testid="stAppViewContainer"],
[data-testid="stMain"],
[data-testid="stMainBlockContainer"] {
    overflow-anchor: none !important;
}

/* Keep style-only st.html blocks out of Streamlit's vertical layout flow. */
[data-testid="stElementContainer"]:has(.stHtml > style:only-child) {
    display: none !important;
}

/* Hide a measurement panel left in the browser document by the temporary probe. */
#fable-journey-scroll-probe {
    display: none !important;
}

[data-testid="stAppViewContainer"] {
    background: #080b11;
}

/* GLOBAL BUTTON ANIMATION */

div[data-testid="stButton"] button {
    transition:
        transform 0.22s ease,
        box-shadow 0.22s ease,
        border-color 0.22s ease,
        filter 0.22s ease !important;
}

div[data-testid="stButton"] button:hover {
    transform: translateY(-2px);
    filter: brightness(1.12);
    border-color: #D6B77E !important;
    box-shadow: 0 0 14px rgba(214,183,126,0.25);
}

div[data-testid="stButton"] button:active {
    transform: translateY(0) scale(0.98);
}

/* GLOBAL TAB ANIMATION */

.stTabs [data-baseweb="tab"] {
    transition:
        transform 0.22s ease,
        color 0.22s ease,
        background 0.22s ease,
        box-shadow 0.22s ease;

    border-radius: 6px;
}

.stTabs [data-baseweb="tab"]:hover {
    transform: translateY(-2px);
    color: #E4BE7C !important;
    background: rgba(214,183,126,0.08);
}

.stTabs [data-baseweb="tab"][aria-selected="true"] {
    color: #E4BE7C !important;
}

/* COMMON TOOLTIP STYLE */

.st-key-app_refresh_button::after,
.st-key-app_fullscreen_control::after {
    position: fixed;

    /* SAME POSITION FOR BOTH TOOLTIPS */
    top: 70px;
    right: 69px;
    left: auto;

    width: max-content;
    max-width: min(220px, calc(100vw - 24px));
    box-sizing: border-box;

    padding: 8px 12px;

    background: rgba(30, 32, 40, 0.98);
    color: #F2EEE6;

    border: 1px solid rgba(184,154,98,0.35);
    border-radius: 8px;

    font-family: sans-serif;
    font-size: 13px;
    font-weight: 500;
    line-height: 1.2;

    text-align: center;
    white-space: normal;

    box-shadow: 0 6px 20px rgba(0,0,0,0.35);

    opacity: 0;
    visibility: hidden;
    pointer-events: none;

    transform: translate(50%, -4px);

    transition:
        opacity 0.2s ease,
        transform 0.2s ease,
        visibility 0.2s ease;

    z-index: 1000002;
}

/* REFRESH TOOLTIP */

.st-key-app_refresh_button::after {
    content: "Refresh application";
}

/* FULLSCREEN TOOLTIP */

.st-key-app_fullscreen_control::after {
    content: attr(data-tooltip);
}

/* SHOW TOOLTIPS */

.st-key-app_refresh_button:hover::after,
.st-key-app_fullscreen_control:hover::after {
    opacity: 1;
    visibility: visible;
    transform: translate(50%, 0);
}

/* REFRESH BUTTON */

.st-key-app_refresh_button {
    position: fixed;
    top: 30px;
    right: 20px;
    z-index: 1000001;
    width: 48px;
}

.st-key-app_refresh_button button {
    width: 42px;
    height: 42px;
    min-height: 42px;

    background: rgba(18, 20, 26, 0.85) !important;
    color: #D6B77E !important;

    border: 1px solid rgba(184, 154, 98, 0.4) !important;
    border-radius: 8px !important;

    font-size: 22px !important;
    padding: 0 !important;
}

.st-key-app_refresh_button button:hover {
    background: rgba(184, 154, 98, 0.2) !important;
    border-color: #D6B77E !important;

    transform: translateY(-2px) !important;
    filter: brightness(1.12);
    box-shadow: 0 0 14px rgba(214,183,126,0.25);
}

/* The hover lift returns to the shared pressed position while clicking. */
.st-key-app_refresh_button button:active:not(:disabled) {
    transform: translateY(0) scale(0.98) !important;
    filter: none !important;
    box-shadow: none !important;
}

.st-key-app_refresh_button button:focus,
.st-key-app_refresh_button button:focus-visible {
    outline: none !important;
    box-shadow: none !important;
    border-color: rgba(214, 183, 126, 0.72) !important;
    color: #D6B77E !important;
    background: rgba(18, 20, 26, 0.85) !important;
}

/* FULLSCREEN BUTTON */

.st-key-app_fullscreen_control {
    position: fixed !important;
    top: 28px !important;
    right: 70px !important;
    z-index: 1000001 !important;

    width: 48px !important;
    height: 48px !important;

    overflow: visible !important;
}

.st-key-app_fullscreen_control iframe {
    border: none !important;
}

</style>
""")


# FULLSCREEN BUTTON

FULLSCREEN_HTML = """
<!DOCTYPE html>
<html>
<head>

<style>

html, body {
    margin: 0;
    padding: 0;
    background: transparent;
    overflow: hidden;
}

body {
    box-sizing: border-box;
    padding-top: 2px;
}

button {
    display: block;
    box-sizing: border-box;
    width: 42px;
    height: 42px;

    background: rgba(18, 20, 26, 0.85);
    color: #D6B77E;

    border: 1px solid rgba(184, 154, 98, 0.4);
    border-radius: 8px;

    font-size: 23px;
    cursor: pointer;

    transition:
        transform 0.22s ease,
        box-shadow 0.22s ease,
        border-color 0.22s ease,
        filter 0.22s ease;
}

button:hover {
    background: rgba(184,154,98,0.2);
    border-color: #D6B77E;

    transform: translateY(-2px);
    filter: brightness(1.12);
    box-shadow: 0 0 14px rgba(214,183,126,0.25);
}

button:active {
    transform: translateY(0) scale(0.98);
}

button:focus,
button:focus-visible {
    outline: none;
    box-shadow: none;
    border-color: rgba(214, 183, 126, 0.72);
    color: #D6B77E;
    background: rgba(18, 20, 26, 0.85);
}

</style>

</head>

<body>

<button id="fullscreen_button"
        aria-label="Enter full screen">
    ⛶
</button>

<script>

const parentDocument = window.parent.document;
const button = document.getElementById("fullscreen_button");

const fullscreenControl = parentDocument.querySelector(
    ".st-key-app_fullscreen_control"
);


function updateButton() {

    const fullscreenActive = Boolean(
        parentDocument.fullscreenElement
    );

    if (fullscreenActive) {

        button.textContent = "×";
        button.setAttribute("aria-label", "Exit full screen");

        fullscreenControl.dataset.tooltip = "Exit full screen";

    } else {

        button.textContent = "⛶";
        button.setAttribute("aria-label", "Enter full screen");

        fullscreenControl.dataset.tooltip = "Enter full screen";

    }

}


button.addEventListener("click", async function () {

    try {

        if (parentDocument.fullscreenElement) {

            await parentDocument.exitFullscreen();

        } else {

            await parentDocument.documentElement.requestFullscreen();

        }

    } catch (error) {

        fullscreenControl.dataset.tooltip = (
            "Fullscreen unavailable. Use F11."
        );

    }

});


parentDocument.addEventListener(
    "fullscreenchange",
    updateButton
);

updateButton();

</script>

</body>
</html>
"""


with st.container(key="app_fullscreen_control"):

    components.html(
        FULLSCREEN_HTML,
        width=48,
        height=48,
        scrolling=False,
    )


# REFRESH BUTTON

st.button(
    "↻",
    key="app_refresh_button",
)


# APPLICATION CONFIGURATION

LOCAL_USER_ID = "local_dev_user"


@st.cache_resource
def get_services():
    return create_services()


services = get_services()


# NAVIGATION

if "current_page" not in st.session_state:
    st.session_state["current_page"] = "home"


current_page = st.session_state["current_page"]

if current_page == "home":
    render_home()

elif current_page == "journey":
    render_journey()

elif current_page == "concept":
    render_concept(
        services=services,
        user_id=LOCAL_USER_ID,
    )

elif current_page == "blueprint":
    scroll_reset_token = st.session_state.pop(
        "blueprint_scroll_reset_token",
        None,
    )

    render_blueprint(
        services=services,
        user_id=LOCAL_USER_ID,
    )

    if scroll_reset_token is not None:
        components.html(
            """
            <script>
            const resetToken = __SCROLL_RESET_TOKEN__;
            requestAnimationFrame(() => {
                const doc = window.parent.document;
                const heading = doc.querySelector('.blueprint-page-head');
                if (heading) {
                    heading.scrollIntoView({
                        block: 'start',
                        inline: 'nearest',
                        behavior: 'smooth',
                    });
                }
            });
            </script>
            """.replace(
                "__SCROLL_RESET_TOKEN__",
                str(scroll_reset_token),
            ),
            height=0,
            scrolling=False,
        )

elif current_page == "studio":
    st.html("""
      <div style="max-width:760px; margin:15vh auto 0; padding:32px; text-align:center;">
        <div style="color:#E4BE7C; font:700 10px Arial,sans-serif; letter-spacing:2px;">STORY DEVELOPMENT · STEP THREE</div>
        <h1 style="margin:12px 0; color:#F1E6D2; font:32px Georgia,serif;">The Studio is coming soon</h1>
        <p style="color:rgba(224,214,196,.68); font:14px/1.5 Georgia,serif;">Your blueprint is complete. The Studio workspace will be available here.</p>
      </div>
    """)
    st.button(
        "← BACK TO BLUEPRINT",
        key="studio_back_to_blueprint",
        on_click=navigate_to,
        args=("blueprint",),
    )
