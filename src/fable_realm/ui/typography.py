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


# Shared supporting text and project typography (opt-in roles).
SUPPORTING_TEXT_FONT = "11px/1.4 Georgia, serif"
SUPPORTING_TEXT_COLOR = "rgba(224,214,196,.55)"
PROJECT_TITLE_FONT = "18px/1.3 Georgia, serif"
PROJECT_TITLE_COLOR = "#F1E6D2"
PROJECT_STATUS_DRAFT_COLOR = SECTION_LABEL_COLOR
PROJECT_STATUS_COMPLETED_COLOR = "#59B96D"


def workspace_typography_css():
    """Shared roles, applied only to explicitly opted-in elements."""
    return f"""
<style>
.fable-section-label.fable-workspace-label {{
    font: {SECTION_LABEL_FONT} !important;
    letter-spacing: {SECTION_LABEL_SPACING} !important;
    color: {SECTION_LABEL_COLOR} !important;
    text-transform: uppercase;
}}
.fable-supporting-text {{
    font: {SUPPORTING_TEXT_FONT} !important;
    color: {SUPPORTING_TEXT_COLOR} !important;
}}
.fable-project-title {{
    font: {PROJECT_TITLE_FONT} !important;
    color: {PROJECT_TITLE_COLOR} !important;
}}
.fable-project-status {{ color: inherit; }}
.fable-project-status::before {{
    content: "";
    display: inline-block;
    width: 6px;
    height: 6px;
    border-radius: 50%;
    background: currentColor;
    margin-right: 6px;
    vertical-align: 1px;
}}
.fable-project-status--draft {{ color: {PROJECT_STATUS_DRAFT_COLOR}; }}
.fable-project-status--completed {{ color: {PROJECT_STATUS_COMPLETED_COLOR}; }}
@media (max-width: 600px) {{
    .fable-section-label.fable-workspace-label {{
        font-size: 7px !important;
        letter-spacing: .6px !important;
    }}
}}
</style>
"""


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
