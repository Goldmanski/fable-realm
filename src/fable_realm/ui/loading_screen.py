"""Reusable full-screen loading presentation for long-running workflows."""

from contextlib import contextmanager
import json

import streamlit as st


FULLSCREEN_LOADING_STYLES = """
<style>
/* Black out the outgoing workspace while a long-running operation executes. */
[data-testid="stAppViewContainer"]:has([data-testid="stSpinner"])::before {
    content: "";
    position: fixed !important;
    inset: 0 !important;
    z-index: 999999 !important;
    background: #080b11 !important;
    pointer-events: auto !important;
}

/* Hide page navigation, but leave the global fullscreen and refresh controls. */
body:has([data-testid="stSpinner"]) .st-key-app_navigation,
body:has([data-testid="stSpinner"]) .st-key-studio_back_to_blueprint {
    display: none !important;
}

[data-testid="stSpinner"] {
    position: fixed !important;
    left: 50% !important;
    top: 50% !important;
    right: auto !important;
    bottom: auto !important;
    z-index: 1000003 !important;
    display: flex !important;
    flex-direction: row !important;
    align-items: center !important;
    justify-content: center !important;
    gap: 10px !important;
    box-sizing: border-box !important;
    width: max-content !important;
    max-width: calc(100vw - 32px) !important;
    min-height: 0 !important;
    padding: 9px 16px !important;
    transform: translate(-50%, -50%) !important;
    border: 1px solid rgba(214,183,126,.4) !important;
    border-radius: 999px !important;
    background: rgba(12,16,23,.96) !important;
    box-shadow: 0 4px 15px rgba(0,0,0,.2) !important;
    color: #E0D6C4 !important;
}

[data-testid="stSpinner"] > div {
    display: flex !important;
    align-items: center !important;
    justify-content: center !important;
    gap: 0 !important;
    flex: 0 0 18px !important;
    width: 18px !important;
    height: 18px !important;
}

/* Keep Streamlit's accessible status text, without showing it twice. */
[data-testid="stSpinner"] > div > div {
    position: absolute !important;
    width: 1px !important;
    height: 1px !important;
    padding: 0 !important;
    margin: -1px !important;
    overflow: hidden !important;
    clip: rect(0, 0, 0, 0) !important;
    clip-path: inset(50%) !important;
    white-space: nowrap !important;
}

[data-testid="stSpinner"]::before {
    content: none !important;
    display: none !important;
}

[data-testid="stSpinner"]::after {
    content: __LOADING_MESSAGE__;
    display: block;
    color: #F1E6D2;
    font: 12px/18px Georgia, serif;
    white-space: nowrap;
}

[data-testid="stSpinner"] > div > i {
    box-sizing: content-box !important;
    flex: 0 0 14px !important;
    width: 14px !important;
    height: 14px !important;
    margin: 0 !important;
    border-width: 2px !important;
    border-color: rgba(214,183,126,.25) !important;
    border-top-color: #D6B77E !important;
    border-right-color: #D6B77E !important;
    border-radius: 50% !important;
}

/* The two global utility controls must remain above the black loading layer. */
.st-key-app_fullscreen_control,
.st-key-app_refresh_button {
    z-index: 1000001 !important;
}

@media (max-width: 620px) {
    [data-testid="stSpinner"] {
        max-width: calc(100vw - 28px) !important;
        padding: 9px 12px !important;
    }

    [data-testid="stSpinner"]::after {
        max-width: calc(100vw - 80px);
        white-space: normal;
        text-align: left;
    }
}

@media (prefers-reduced-motion: reduce) {
    [data-testid="stSpinner"] > div > i {
        animation-duration: 2.4s !important;
    }
}
</style>
"""


# ============================================================
# FULLSCREEN LOADING SCREEN
# ============================================================

@contextmanager
def fullscreen_loading_screen(message):
    """Show a centered gold spinner on a black screen during a long operation."""
    styles = FULLSCREEN_LOADING_STYLES.replace(
        "__LOADING_MESSAGE__",
        json.dumps(message, ensure_ascii=False),
    )
    st.html(styles)
    with st.spinner(message):
        yield


# ============================================================
# MANUAL TESTS
# ============================================================

if __name__ == "__main__":

    from unittest.mock import patch

    # --------------------------------------------------------
    # TEST LOADING MESSAGE
    # --------------------------------------------------------

    message = "Opening Orra"
    with patch.object(st, "html") as display, patch.object(st, "spinner") as spinner:
        with fullscreen_loading_screen(message):
            spinner.assert_called_once_with(message)
            styles = display.call_args.args[0]
            assert message in styles
            assert "__LOADING_MESSAGE__" not in styles
        spinner.return_value.__exit__.assert_called_once()

    print("LOADING MESSAGE PASSED")

    print("\n--- ALL TESTS PASSED ---")
