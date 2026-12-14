"""Shared typography standards for Fable Realm."""

import streamlit as st


# SECTION LABELS

SECTION_LABEL_FONT = "700 9px Arial, sans-serif"
SECTION_LABEL_SPACING = "1.5px"
SECTION_LABEL_COLOR = "#D6B77E"


# GLOBAL TYPOGRAPHY STYLES

TYPOGRAPHY_STYLES = f"""
<style>

.fable-section-label {{
    font: {SECTION_LABEL_FONT};
    letter-spacing: {SECTION_LABEL_SPACING};
    color: {SECTION_LABEL_COLOR};
    text-transform: uppercase;
}}

@media (max-width: 600px) {{

    .fable-section-label {{
        font-size: 7px;
        letter-spacing: .6px;
    }}

}}

</style>
"""


# RENDER TYPOGRAPHY SYSTEM

# ============================================================
# RENDER TYPOGRAPHY SYSTEM
# ============================================================

def render_typography_system():
    st.html(TYPOGRAPHY_STYLES)


# ============================================================
# MANUAL TESTS
# ============================================================

if __name__ == "__main__":

    from unittest.mock import patch

    # --------------------------------------------------------
    # TEST INSTALL TYPOGRAPHY STYLES
    # --------------------------------------------------------

    with patch.object(st, "html") as display:
        render_typography_system()
        display.assert_called_once_with(TYPOGRAPHY_STYLES)
        assert "font" in TYPOGRAPHY_STYLES

    print("INSTALL TYPOGRAPHY STYLES PASSED")

    print("\n--- ALL TESTS PASSED ---")
