"""Shared scrollbar appearance for Fable Realm."""

import streamlit as st


SCROLLBAR_WIDTH = 4
SCROLLBAR_COLOR = "#79694C"
SCROLLBAR_HOVER_COLOR = "#AA9062"


# ============================================================
# SCROLLBAR CSS
# ============================================================

def scrollbar_css(selector):
    """Return CSS for one scrolling element or a grouped selector."""

    return f"""
    {selector} {{
        scrollbar-width: thin !important;
        scrollbar-color: {SCROLLBAR_COLOR} transparent !important;
    }}

    @supports selector(::-webkit-scrollbar) {{
        {selector} {{
            scrollbar-width: auto !important;
            scrollbar-color: auto !important;
        }}

        {selector}::-webkit-scrollbar {{
            width: {SCROLLBAR_WIDTH}px !important;
            height: {SCROLLBAR_WIDTH}px !important;
        }}

        {selector}::-webkit-scrollbar-track {{
            background: transparent !important;
        }}

        {selector}::-webkit-scrollbar-thumb {{
            background: {SCROLLBAR_COLOR} !important;
            border: 0 !important;
            border-radius: 999px !important;
            cursor: default !important;
        }}

        {selector}::-webkit-scrollbar-thumb:hover {{
            background: {SCROLLBAR_HOVER_COLOR} !important;
            box-shadow: inset 0 0 2px rgba(214, 183, 126, .25) !important;
        }}

        {selector}::-webkit-scrollbar-button {{
            display: none !important;
            width: 0 !important;
            height: 0 !important;
        }}

        {selector}::-webkit-scrollbar-corner {{
            background: transparent !important;
        }}
    }}
    """


# ============================================================
# RENDER SCROLLBAR SYSTEM
# ============================================================

def render_scrollbar_system(*selectors):
    # The generator sends one CSS fragment per selector directly to join.
    st.html(
        "<style>"
        + "\n".join(scrollbar_css(s) for s in selectors)
        + "</style>"
    )


# ============================================================
# MANUAL TESTS
# ============================================================

if __name__ == "__main__":

    # --------------------------------------------------------
    # TEST SCROLLBAR SELECTOR
    # --------------------------------------------------------

    styles = scrollbar_css(".dialogue")
    assert ".dialogue::-webkit-scrollbar" in styles
    assert SCROLLBAR_COLOR in styles
    assert SCROLLBAR_HOVER_COLOR in styles

    print("SCROLLBAR SELECTOR PASSED")

    print("\n--- ALL TESTS PASSED ---")
