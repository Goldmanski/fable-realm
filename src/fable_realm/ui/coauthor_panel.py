"""Public API for the shared AI Co-Author UI."""

# ============================================================
# SHARED CO-AUTHOR EXPORTS
# ============================================================

from .coauthor_theme import (
    BIOS_ACTIVE_SURFACE,
    BIOS_BACKGROUND,
    BIOS_BORDER,
    BIOS_DARK_SURFACE,
    BIOS_MUTED,
    BIOS_SURFACE,
    BIOS_TABS_BLUE,
    BIOS_TAB_ACTIVE,
    BIOS_TEXT,
    BIOS_TITLE_BLUE,
    COAUTHOR_DESCRIPTION,
    COAUTHOR_FONT,
    COAUTHOR_GLOW,
    COAUTHOR_GREEN,
    COAUTHOR_STARTUP_MESSAGE,
    GOLD_FRAME_CORNER_DATA_URI,
    GOLD_FRAME_CORNER_SVG,
    USER_TERMINAL_TEXT,
    gold_frame_corner_css,
)
from .coauthor_terminal import (
    _safe_classes,
    _safe_message_id,
    render_coauthor_bubble,
    render_coauthor_header,
    render_coauthor_surface,
)
from .coauthor_runtime import (
    render_coauthor_typewriter_runtime,
    render_workflow_progress_palette,
)
from .coauthor_workspace import (
    render_coauthor_workspace,
)


# ============================================================
# MANUAL TESTS
# ============================================================

if __name__ == "__main__":

    # --------------------------------------------------------
    # TEST SAFE CSS CLASSES
    # --------------------------------------------------------

    assert _safe_classes("gold bad! panel-2 x_y") == "gold panel-2 x_y"
    assert _safe_classes(None) == ""

    print("SAFE CSS CLASSES PASSED")

    # --------------------------------------------------------
    # TEST MESSAGE IDENTIFIERS
    # --------------------------------------------------------

    assert _safe_message_id("line 1") == "line-1"
    assert _safe_message_id("") == "coauthor"
    assert len(_safe_message_id("a" * 150)) == 100

    print("MESSAGE IDENTIFIERS PASSED")

    # --------------------------------------------------------
    # TEST SHARED GOLD FRAME
    # --------------------------------------------------------

    css = gold_frame_corner_css([".scene", ".panel"])
    assert ".scene::before" in css
    assert ".panel::after" in css

    print("SHARED GOLD FRAME PASSED")

    print("\n--- ALL TESTS PASSED ---")
