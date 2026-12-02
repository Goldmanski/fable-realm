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
previous_rendered_page = st.session_state.get("_fable_last_rendered_page")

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
    reset_blueprint_scroll = (
        scroll_reset_token is not None
        or previous_rendered_page != "blueprint"
    )

    render_blueprint(
        services=services,
        user_id=LOCAL_USER_ID,
    )

    if reset_blueprint_scroll:
        reset_render_id = st.session_state.get(
            "_fable_blueprint_reset_render_id", 0
        ) + 1
        st.session_state["_fable_blueprint_reset_render_id"] = reset_render_id
        components.html(
            r"""
            <script>
            (() => {
              const appWindow = window.parent;
              const appDocument = appWindow.document;
              const resetRenderId = __RESET_RENDER_ID__;
              appDocument.documentElement.dataset.blueprintScrollReset =
                String(resetRenderId);

              const hasBlueprint = () =>
                appDocument.querySelector('.st-key-blueprint_topbar') !== null;

              const nodeLabel = (element) => {
                if (!element) return String(element);
                if (element === appDocument) return 'document';
                const tag = element.tagName
                  ? element.tagName.toLowerCase()
                  : 'node';
                const id = element.id ? '#' + element.id : '';
                const testId = element.getAttribute
                  ? element.getAttribute('data-testid')
                  : '';
                const classes = typeof element.className === 'string'
                  ? element.className.trim().split(/\s+/).slice(0, 3).join('.')
                  : '';
                return tag + id + (classes ? '.' + classes : '') +
                  (testId ? '[data-testid=' + testId + ']' : '');
              };

              const layoutState = () => {
                const topbar = appDocument.querySelector(
                  '.st-key-blueprint_topbar'
                );
                const fixedHeader = appDocument.querySelector(
                  '.st-key-blueprint_workspace_top'
                );
                const topbarRect = topbar
                  ? topbar.getBoundingClientRect()
                  : null;
                const fixedRect = fixedHeader
                  ? fixedHeader.getBoundingClientRect()
                  : null;
                const scrollChain = [];
                let node = topbar;

                while (node) {
                  if (
                    node.scrollHeight > node.clientHeight + 1 ||
                    node.scrollTop !== 0
                  ) {
                    scrollChain.push({
                      node: nodeLabel(node),
                      top: node.scrollTop,
                      clientHeight: node.clientHeight,
                      scrollHeight: node.scrollHeight,
                    });
                  }
                  node = node.parentElement;
                }

                return {
                  windowY: appWindow.scrollY,
                  documentTop: appDocument.scrollingElement
                    ? appDocument.scrollingElement.scrollTop
                    : null,
                  topbarTop: topbarRect ? Math.round(topbarRect.top) : null,
                  topbarBottom: topbarRect ? Math.round(topbarRect.bottom) : null,
                  fixedHeaderBottom: fixedRect
                    ? Math.round(fixedRect.bottom)
                    : null,
                  topbarCovered: Boolean(
                    topbarRect &&
                    fixedRect &&
                    topbarRect.top < fixedRect.bottom
                  ),
                  activeElement: nodeLabel(appDocument.activeElement),
                  scrollChain,
                };
              };

              const trace = (eventName, details = {}) => {
                if (!hasBlueprint()) return;

                const entry = {
                  at: new Date().toISOString(),
                  event: eventName,
                  details,
                  layout: layoutState(),
                };
                const log = appWindow.__fableScrollTraceLog || [];
                log.push(entry);
                if (log.length > 250) log.splice(0, log.length - 250);
                appWindow.__fableScrollTraceLog = log;
                console.warn('[FABLE_SCROLL_TRACE]', entry);
              };

              if (!appWindow.__fableScrollTraceInstalled) {
                appWindow.__fableScrollTraceInstalled = true;

                const elementPrototype = appWindow.Element.prototype;
                const originalScrollIntoView =
                  elementPrototype.scrollIntoView;
                if (typeof originalScrollIntoView === 'function') {
                  elementPrototype.scrollIntoView = function (...args) {
                    trace('Element.scrollIntoView', {
                      target: nodeLabel(this),
                      args,
                      stack: new Error().stack,
                    });
                    return originalScrollIntoView.apply(this, args);
                  };
                }

                const originalElementScrollTo = elementPrototype.scrollTo;
                if (typeof originalElementScrollTo === 'function') {
                  elementPrototype.scrollTo = function (...args) {
                    trace('Element.scrollTo', {
                      target: nodeLabel(this),
                      args,
                      stack: new Error().stack,
                    });
                    return originalElementScrollTo.apply(this, args);
                  };
                }

                const originalWindowScrollTo = appWindow.scrollTo;
                appWindow.scrollTo = function (...args) {
                  trace('window.scrollTo', {
                    args,
                    stack: new Error().stack,
                  });
                  return originalWindowScrollTo.apply(this, args);
                };

                let scrollTopOwner = elementPrototype;
                let scrollTopDescriptor;
                while (scrollTopOwner && !scrollTopDescriptor) {
                  scrollTopDescriptor = Object.getOwnPropertyDescriptor(
                    scrollTopOwner,
                    'scrollTop'
                  );
                  if (!scrollTopDescriptor) {
                    scrollTopOwner = Object.getPrototypeOf(scrollTopOwner);
                  }
                }

                if (
                  scrollTopOwner &&
                  scrollTopDescriptor &&
                  scrollTopDescriptor.configurable &&
                  scrollTopDescriptor.get &&
                  scrollTopDescriptor.set
                ) {
                  const nativeScrollTop = scrollTopDescriptor;
                  Object.defineProperty(scrollTopOwner, 'scrollTop', {
                    configurable: true,
                    enumerable: nativeScrollTop.enumerable,
                    get() {
                      return nativeScrollTop.get.call(this);
                    },
                    set(value) {
                      const before = nativeScrollTop.get.call(this);
                      if (before !== Number(value)) {
                        trace('scrollTop assignment', {
                          target: nodeLabel(this),
                          from: before,
                          to: Number(value),
                          stack: new Error().stack,
                        });
                      }
                      return nativeScrollTop.set.call(this, value);
                    },
                  });
                }

                let lastScrollLogAt = 0;
                appDocument.addEventListener('scroll', (event) => {
                  const now = Date.now();
                  if (now - lastScrollLogAt < 80) return;
                  lastScrollLogAt = now;
                  trace('scroll event', {
                    target: nodeLabel(event.target),
                    scrollTop: event.target
                      ? event.target.scrollTop
                      : null,
                  });
                }, true);

                appDocument.addEventListener('focusin', (event) => {
                  trace('focusin', {
                    target: nodeLabel(event.target),
                  });
                }, true);

                ['wheel', 'touchmove', 'pointerdown', 'keydown'].forEach(
                  (eventName) => {
                    appWindow.addEventListener(eventName, (event) => {
                      trace('user ' + eventName, {
                        target: nodeLabel(event.target),
                        key: event.key || null,
                      });
                    }, { passive: true, capture: true });
                  }
                );
              }

              trace('Blueprint entry', { resetRenderId });

              let attempts = 0;
              let userStartedScrolling = false;

              try {
                appWindow.history.scrollRestoration = 'manual';
              } catch (error) {}

              const resetBlueprintScroll = () => {
                const topbar = appDocument.querySelector(
                  '.st-key-blueprint_topbar'
                );
                const scrollTargets = new Set([
                  appDocument.scrollingElement,
                  appDocument.documentElement,
                  appDocument.body,
                  ...appDocument.querySelectorAll(
                    '[data-testid="stAppViewContainer"], ' +
                    '[data-testid="stMain"], ' +
                    '[data-testid="stMainBlockContainer"]'
                  ),
                ]);

                let ancestor = topbar;
                while (ancestor) {
                  scrollTargets.add(ancestor);
                  ancestor = ancestor.parentElement;
                }

                scrollTargets.forEach((element) => {
                  if (element && element.scrollTop !== 0) {
                    element.scrollTop = 0;
                  }
                });
                appWindow.scrollTo(0, 0);
              };

              const cancelOnUserScroll = (event) => {
                if (event.type === 'keydown' && ![
                  'ArrowDown', 'ArrowUp', 'PageDown', 'PageUp', 'Home', 'End', ' '
                ].includes(event.key)) {
                  return;
                }
                userStartedScrolling = true;
                removeScrollIntentListeners();
              };

              const removeScrollIntentListeners = () => {
                appWindow.removeEventListener('wheel', cancelOnUserScroll);
                appWindow.removeEventListener('touchmove', cancelOnUserScroll);
                appWindow.removeEventListener(
                  'pointerdown',
                  cancelOnUserScroll,
                  true
                );
                appWindow.removeEventListener('keydown', cancelOnUserScroll);
              };

              const revealBlueprintHeader = () => {
                if (userStartedScrolling) return;

                resetBlueprintScroll();

                attempts += 1;
                if (attempts < 50) {
                  appWindow.setTimeout(revealBlueprintHeader, 50);
                } else {
                  removeScrollIntentListeners();
                }
              };

              appWindow.addEventListener('wheel', cancelOnUserScroll, {
                passive: true,
              });
              appWindow.addEventListener('touchmove', cancelOnUserScroll, {
                passive: true,
              });
              appWindow.addEventListener('pointerdown', cancelOnUserScroll, {
                passive: true,
                capture: true,
              });
              appWindow.addEventListener('keydown', cancelOnUserScroll);

              appWindow.requestAnimationFrame(() => {
                appWindow.requestAnimationFrame(() => {
                  resetBlueprintScroll();
                  revealBlueprintHeader();
                });
              });
            })();
            </script>
            """.replace("__RESET_RENDER_ID__", str(reset_render_id)),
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

st.session_state["_fable_last_rendered_page"] = current_page
