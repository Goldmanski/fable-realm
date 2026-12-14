"""Co-Author colours, typography and shared gold frames."""

import base64
from src.fable_realm.ai.coauthor_personalities import get_personality


COAUTHOR_GREEN = "#59B96D"


COAUTHOR_GLOW = (
    "0 0 1px rgba(145,224,158,.38), "
    "0 0 4px rgba(74,190,103,.18)"
)


USER_TERMINAL_TEXT = "#A6ADB7"


BIOS_BACKGROUND = "#252630"


BIOS_SURFACE = "#252630"


BIOS_DARK_SURFACE = "#161A20"


BIOS_ACTIVE_SURFACE = "#454B54"


BIOS_BORDER = "#5A6069"


BIOS_TITLE_BLUE = "#0B126C"


BIOS_TABS_BLUE = "#101760"


BIOS_TAB_ACTIVE = BIOS_SURFACE


BIOS_TEXT = "#A6ADB7"


BIOS_MUTED = "#7F8998"


COAUTHOR_DESCRIPTION = "SYSTEM READY // ENTER STORY DATA TO CONTINUE..."


GOLD_FRAME_CORNER_SVG = (
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 18 18">'
    '<defs><linearGradient id="fable-gold-frame-corner" '
    'gradientUnits="userSpaceOnUse" x1="18" y1="1" x2="1" y2="18">'
    '<stop offset="0%" stop-color="#D6B77E" stop-opacity=".76"/>'
    '<stop offset="14.7%" stop-color="#D6B77E" stop-opacity=".88"/>'
    '<stop offset="30%" stop-color="#D6B77E" stop-opacity=".95"/>'
    '<stop offset="50%" stop-color="#D6B77E" stop-opacity=".98"/>'
    '<stop offset="70%" stop-color="#D6B77E" stop-opacity=".95"/>'
    '<stop offset="85.3%" stop-color="#D6B77E" stop-opacity=".88"/>'
    '<stop offset="100%" stop-color="#D6B77E" stop-opacity=".88"/>'
    '</linearGradient></defs>'
    '<path d="M18 1 H13 A12 12 0 0 0 1 13 V18" fill="none" '
    'stroke="url(#fable-gold-frame-corner)" stroke-width="2.5" '
    'stroke-linecap="butt" stroke-linejoin="round"/>'
    '</svg>'
)


GOLD_FRAME_CORNER_DATA_URI = (
    "url('data:image/svg+xml;base64,"
    + base64.b64encode(GOLD_FRAME_CORNER_SVG.encode("utf-8")).decode("ascii")
    + "')"
)


COAUTHOR_STARTUP_MESSAGE = (
    "fable realm // ai core boot\n"
    f"$ core.load --profile={get_personality().name.lower()}\n"
    "[ok] story context attached\n"
    "[ok] narrative engine online\n"
    "[ready] preparing welcome message..."
)


COAUTHOR_FONT = '"Fixedsys", "Terminal", "Lucida Console", monospace'


# ============================================================
# GOLD FRAME CORNER CSS
# ============================================================

def gold_frame_corner_css(selectors, inner_radius=12):
    """Return the shared gold gradient corner treatment for outer UI frames."""
    selectors = tuple(selectors)
    base_selectors = ",\n".join(selectors)
    before = []
    after = []
    for selector in selectors:
        before.append(f"{selector}::before")
        after.append(f"{selector}::after")
    before_selectors = ",\n".join(before)
    after_selectors = ",\n".join(after)
    return f"""
    {base_selectors} {{
        isolation: isolate !important;
    }}
    {before_selectors} {{
        content: "" !important;
        position: absolute !important;
        inset: 0 !important;
        width: auto !important;
        height: auto !important;
        box-sizing: border-box !important;
        border: 0 !important;
        border-radius: {int(inner_radius)}px !important;
        background:
            {GOLD_FRAME_CORNER_DATA_URI} left top / 18px 18px no-repeat,
            linear-gradient(180deg,transparent 0,transparent 18px,rgba(214,183,126,.88) 18px,rgba(214,183,126,.72) 24%,rgba(214,183,126,.5) 52%,rgba(214,183,126,.28) 78%,rgba(214,183,126,.1) 94%,transparent 100%) left top / 2px 100% no-repeat !important;
        pointer-events: none !important;
        z-index: 2 !important;
    }}
    {after_selectors} {{
        content: "" !important;
        position: absolute !important;
        inset: 0 !important;
        width: auto !important;
        height: auto !important;
        border-radius: {int(inner_radius)}px !important;
        background: linear-gradient(90deg,transparent 0,transparent 18px,rgba(214,183,126,.76) 18px,rgba(214,183,126,.72) 24%,rgba(214,183,126,.5) 52%,rgba(214,183,126,.28) 78%,rgba(214,183,126,.1) 94%,transparent 100%) left top / 100% 2px no-repeat !important;
        pointer-events: none !important;
        z-index: 1 !important;
    }}
    """


# ============================================================
# MANUAL TESTS
# ============================================================
# 1. Open Concept, Blueprint and Studio. Compare the shared font, gold frame and BIOS colors.
