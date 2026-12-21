"""First Studio entry and opening requirements."""

import json
from pathlib import Path
from uuid import uuid4

import streamlit as st
import streamlit.components.v1 as components

from ..ai.coauthor_personalities import get_personality
from ..domain.story_settings import OpeningRequirements
from . import coauthor_theme
from .coauthor_runtime import coauthor_runtime_assets
from .coauthor_developer_tools import can_access_developer_tools, developer_session_message
from .coauthor_setup import DEFAULTS as BIOS_DEFAULTS, commit_settings, resolve_bios_command
from .buttons import BUTTON_STYLES
from .navigation import navigate_to, render_navigation
from .workflow_progress import WORKFLOW_PROGRESS_POSITION


_entry = components.declare_component(
    "fable_studio_entry",
    path=str(Path(__file__).with_name("coauthor_studio_entry_frontend")),
)
DEFAULT_OPENING = (2, 3, 6)
OPENING_LIMITS = ((1, 5), (1, 6), (0, 12))


def _terminal_assets():
    """Share the BIOS controls and terminal theme with the embedded screen."""
    bios_styles, runtime = coauthor_runtime_assets()
    theme = coauthor_theme
    terminal_styles = f"""
        :root {{
            --terminal-font: {theme.COAUTHOR_FONT};
            --surface: {theme.BIOS_SURFACE};
            --green: {theme.COAUTHOR_GREEN};
            --label: {theme.BIOS_TEXT};
            --border: {theme.BIOS_BORDER};
            --title-blue: {theme.BIOS_TITLE_BLUE};
            --tabs-blue: {theme.BIOS_TABS_BLUE};
        }}
        {theme.gold_frame_corner_css(("#console",))}
        {bios_styles}
        {WORKFLOW_PROGRESS_POSITION}
    """
    javascript = runtime.strip().removeprefix("<script>").removesuffix("</script>")
    return terminal_styles, javascript


def _read_requirements(values):
    if not isinstance(values, list) or len(values) != len(OPENING_LIMITS):
        raise ValueError("Invalid opening options.")
    for value, (minimum, maximum) in zip(values, OPENING_LIMITS):
        if type(value) is not int or not minimum <= value <= maximum:
            raise ValueError("Opening options are out of range.")
    return OpeningRequirements(*values)


def confirm_studio(project_id, user_id):
    """Render the entry screen and return validated settings after launch."""
    state = st.session_state
    key = f"studio_entry_{project_id}"
    draft_key = f"studio_opening_draft_{project_id}"
    token = state.setdefault(key, uuid4().hex)
    bios_key = f"{key}_bios_result"
    personality = get_personality()
    prior = state.get(draft_key, DEFAULT_OPENING)
    failure = state.get(f"studio_opening_failure_{project_id}")
    st.html("""
        <style>
        .st-key-studio_initialization {
            position: fixed !important;
            inset: 0 !important;
            z-index: 2147483645 !important;
            width: 100vw !important;
            height: 100% !important;
            background: #080b11;
            overflow: hidden;
        }
        html:has(.st-key-studio_initialization), body:has(.st-key-studio_initialization) {
            overflow: hidden !important;
            scrollbar-gutter: auto !important;
        }
        /* Position the shared navigation above the fullscreen terminal. */
        body:has(.st-key-studio_initialization) .st-key-app_navigation {
            z-index: 2147483646 !important;
        }
        /* Streamlit stacks columns on narrow screens. Keep the toolbar above TARS. */
        @media (max-width: 640px) {
            body:has(.st-key-studio_initialization) .st-key-app_navigation [data-testid="stHorizontalBlock"] {
                flex-wrap: nowrap !important;
            }
            body:has(.st-key-studio_initialization) .st-key-app_navigation [data-testid="stHorizontalBlock"] > :is([data-testid="column"], [data-testid="stColumn"]) {
                flex: 1 1 0 !important;
                min-width: 0 !important;
            }
            body:has(.st-key-studio_initialization) .st-key-app_navigation [data-testid="stHorizontalBlock"] > :is([data-testid="column"], [data-testid="stColumn"]):last-child {
                display: none;
            }
        }
        .st-key-studio_initialization iframe {
            width: 100vw !important;
            height: 100dvh !important;
            display: block;
        }
        </style>
    """)
    render_navigation("studio_initialization", back_page="blueprint")
    terminal_styles, terminal_runtime = _terminal_assets()
    with st.container(key="studio_initialization"):
        action = _entry(
            key=token,
            token=token,
            scope=f"{user_id}:{project_id}",
            profile=personality.name,
            humor=personality.humor,
            honesty=personality.honesty,
            values=prior,
            defaults=DEFAULT_OPENING,
            limits=OPENING_LIMITS,
            failure=failure,
            terminal_runtime=terminal_runtime,
            terminal_styles=terminal_styles,
            button_styles=BUTTON_STYLES,
            bios_defaults=BIOS_DEFAULTS,
            developer_tools=can_access_developer_tools(user_id),
            developer_message=developer_session_message(user_id),
            bios_result=state.get(bios_key),
            default=None,
        )
    if not isinstance(action, dict) or action.get("token") != token:
        return None

    if action.get("action") == "refresh":
        _read_requirements(action.get("values"))
        state[draft_key] = action["values"]
        state[key] = uuid4().hex
        st.rerun()

    if action.get("action") == "bios":
        request_id = action.get("request_id")
        previous = state.get(bios_key, {})
        if not isinstance(request_id, str) or request_id == previous.get("request_id"):
            return None
        _read_requirements(action.get("values"))
        state[draft_key] = action["values"]
        preference = action.get("preference")
        result = {"request_id": request_id, "reply": "", "command": {}}
        try:
            if not isinstance(preference, dict):
                raise ValueError("Invalid BIOS request.")
            if preference.get("kind") == "command":
                result["command"] = resolve_bios_command(preference, local_only=True)
            else:
                result["reply"] = commit_settings(json.dumps(preference))
        except (ValueError, OSError):
            result["reply"] = "Save failed. Previous settings retained."
            result["command"] = {"reply": "I couldn't interpret that command, Cooper. Try again."}
        state[bios_key] = result
        st.rerun()

    destination = {"back": "blueprint", "home": "home", "map": "intro"}.get(action.get("action"))
    if destination is None and action.get("action") != "launch":
        return None
    requirements = _read_requirements(action.get("values"))
    state[draft_key] = action["values"]
    state.pop(key, None)
    state.pop(bios_key, None)
    state.pop(f"studio_opening_failure_{project_id}", None)
    if destination:
        navigate_to(destination)
        st.rerun()
    if action.get("action") == "launch":
        return requirements, token
    return None


# ============================================================
# MANUAL TESTS
# ============================================================
# From approved Blueprint, open Studio and wait for the terminal to draw.
# Change an opening value, apply BIOS settings, then check the opening value
# survives and the next response uses the new personality. Use a test account.
# On a stubbed generation failure, verify the opening values survive a retry.
if __name__ == "__main__":
    opening = _read_requirements(list(DEFAULT_OPENING))
    print(opening)
    assert opening == OpeningRequirements(2, 3, 6)
    try:
        _read_requirements([6, 3, 6])
    except ValueError:
        print("Rejected chapter minimum outside the supported slider range.")
    else:
        raise AssertionError("Invalid opening was accepted.")
