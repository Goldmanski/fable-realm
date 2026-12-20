"""An isolated Streamlit fragment commits BIOS preferences without submitting a story draft."""

from html import escape
import json
import re

import streamlit as st

from ..ai.coauthor_calibration import setup_response
from ..application.coauthor_settings_intent import classify_settings_intent
from ..ai.coauthor_personalities import TARS, activate_tars
from ..infrastructure.coauthor_preferences import preference_path, read_preferences, write_preferences


# ============================================================
# SESSION INITIALIZATION
# ============================================================

DEFAULTS = (TARS.humor, TARS.honesty)


def initialize_personality(user_id):
    path = preference_path(user_id, "tars")
    session = st.session_state
    if session.get("bios_owner") != user_id:
        session["bios_owner"] = user_id
        session["bios_values"] = DEFAULTS
        session["bios_reply"] = ""
        try:
            values = read_preferences(path, DEFAULTS)
            activate_tars(*values)
            session["bios_values"] = values
        except (ValueError, OSError):
            session["bios_reply"] = "Could not read settings. Using defaults."
    activate_tars(*session["bios_values"])


def commit_settings(payload):
    session = st.session_state
    previous = session["bios_values"]
    path = preference_path(session["bios_owner"], "tars")
    if len(payload) > 160:
        raise ValueError("Invalid settings")
    request = json.loads(payload)
    if not isinstance(request, dict):
        raise ValueError("Invalid request")
    humor = request.get("humor")
    honesty = request.get("honesty")
    activate_tars(humor, honesty)
    try:
        write_preferences(path, humor, honesty)
    except OSError:
        activate_tars(*previous)
        raise
    session["bios_values"] = (humor, honesty)
    bags = session.setdefault("coauthor_reaction_bags", {})
    return setup_response(previous, humor, honesty, request.get("reset") is True, bags)


# ============================================================
# TARS HOME COMMANDS
# ============================================================

HOME_CONFIRM = {"yes", "confirm", "apply", "tak", "potwierdź", "zastosuj"}
HOME_CANCEL = {"no", "cancel", "nie", "anuluj"}
HOME_STATUS = {
    "settings", "personality settings", "show settings", "show your settings",
    "show personality settings", "show your personality settings",
    "what are your settings", "what are your personality settings",
    "what's your settings", "what's your setting", "what are your current settings",
    "show humor and honesty", "show your humor and honesty",
    "ustawienia", "pokaż ustawienia", "pokaż swoje ustawienia",
    "jakie masz ustawienia", "jakie są twoje ustawienia",
}
HOME_FIELDS = {"humor": "humor", "honesty": "honesty",
               "szczerość": "honesty", "szczerości": "honesty"}
HOME_ADJUSTMENTS = {
    "less humor": ("humor", -10), "more humor": ("humor", 10),
    "less joking": ("humor", -10), "more jokes": ("humor", 10),
    "more honest": ("honesty", 10), "be more honest": ("honesty", 10),
    "mniej żartów": ("humor", -10), "więcej żartów": ("humor", 10),
    "mniej humoru": ("humor", -10), "więcej humoru": ("humor", 10),
    "więcej szczerości": ("honesty", 10), "mniej szczerości": ("honesty", -10),
}


def settings_text(message):
    line = re.sub(r"\s+", " ", message.strip().casefold().replace("’", "'")).rstrip(" .!?")
    line = re.sub(r"^tars(?:,\s*|\s+)|,\s*tars$", "", line).strip()
    line = re.sub(r"^(?:can you |could you |would you |please )|,? please$", "", line)
    return line.strip()


def home_personality_command(message, pending=None, *, bios=False):
    """Handle unambiguous settings controls locally on either screen."""
    line = settings_text(message)
    number = re.fullmatch(r"(?:0?([1-3])|\[0?([1-3])\])", line)
    option = None
    if number:
        option = number[1] or number[2]
    if bios:
        if option == "1" or line in HOME_CONFIRM or line in {"apply settings", "save settings", "zapisz ustawienia"}:
            return ("confirm",)
        if option == "2" or line in {"restore defaults", "restore default settings", "restore your default settings", "przywróć ustawienia domyślne"}:
            return ("defaults",)
        if option == "3" or line in HOME_CANCEL or line == "discard changes":
            return ("cancel",)
    if pending and (option == "1" or line in HOME_CONFIRM or line == "apply settings"):
        return ("confirm", *pending)
    if pending and (option == "2" or line in HOME_CANCEL or line == "cancel settings"):
        return ("cancel",)
    if line in HOME_STATUS:
        return ("status", None)
    query = re.fullmatch(
        r"(?:what is |what's |show |pokaż )(?:your |swój |swoją )?(humor|honesty|szczerość)(?: setting)?",
        line,
    )
    if query:
        return ("status", HOME_FIELDS[query[1]])
    change = re.fullmatch(
        r"(set|increase|decrease|ustaw|zwiększ|zmniejsz) (?:your |swój |swoją )?"
        r"(humor|honesty|szczerość) (to|by|na|o) ([+-]?\d{1,4})\s*%?",
        line,
    )
    if change:
        verb, field, connector, amount = change.groups()
        if verb in ("set", "ustaw") and connector in ("to", "na"):
            return ("set", HOME_FIELDS[field], int(amount))
        if verb in ("increase", "decrease", "zwiększ", "zmniejsz") and connector in ("by", "o"):
            return (verb, HOME_FIELDS[field], int(amount))
    correction = re.fullmatch(
        r"(?:yes,? but |tak,? ale )?(?:make |keep )?(?:your )?"
        r"(humor|honesty|szczerość) (?:at |to |(?:daj |ustaw )?(?:jednak )?na )([+-]?\d{1,4})\s*%?",
        line,
    )
    if correction:
        return ("set", HOME_FIELDS[correction[1]], int(correction[2]))
    return None


SETTINGS_CUES = re.compile(
    r"\b(?:tars|settings?|profile|configur\w*|humou?r\w*|honest\w*|direct\w*|jok\w*|"
    r"sarcas\w*|witty|wit|wisecrack\w*|banter|gentl\w*|blunt\w*|candid\w*|ease up|tone it down|"
    r"ustawieni\w*|szczer\w*|twoj\w*|cię|ciebie|jesteś|żart\w*|sarkaz\w*|bezpośredni\w*)\b"
)


def settings_intent(message, *, screen, pending, preview, previous_reply="", prior_request=""):
    ai_service = st.session_state.get("tars_settings_ai")
    fallback = HOME_ADJUSTMENTS.get(settings_text(message))
    if ai_service is None:
        if fallback:
            return ("suggest", *fallback)
        return ("unavailable",)
    humor, honesty = st.session_state.get("bios_values", DEFAULTS)
    context = {
        "screen": screen,
        "saved": {"humor": humor, "honesty": honesty},
        "preview": preview,
        "pending": pending,
        "previous_reply": previous_reply,
        "prior_request": prior_request,
    }
    try:
        intent = classify_settings_intent(
            ai_service, message, context, st.session_state["tars_settings_usage"],
            st.session_state.get("account_id"),
        )
    except Exception:
        # A failed interpretation cannot approve or overwrite the draft.
        if fallback:
            return ("suggest", *fallback)
        return ("unavailable",)
    if intent.action == "story":
        return None
    if intent.action == "status":
        return ("status", intent.field)
    if intent.action in ("more", "less") and intent.field:
        amount = 10 if intent.action == "more" else -10
        return ("suggest", intent.field, amount)
    if screen == "bios":
        if intent.action in ("confirm", "cancel", "defaults"):
            return (intent.action,)
    elif pending:
        if intent.action == "confirm":
            return ("confirm", *pending)
        if intent.action == "cancel":
            return ("cancel",)
    return ("clarify",)


def resolve_home_personality_command(message, collection, previous_reply):
    pending = collection.get("personality_pending")
    command = home_personality_command(message, pending)
    prior_request = collection.pop("personality_clarification", "")
    if command or message.startswith("@tars:"):
        return command
    line = settings_text(message)
    if pending or prior_request or line in HOME_ADJUSTMENTS or SETTINGS_CUES.search(line):
        command = settings_intent(
            message, screen="home", pending=pending, preview=None,
            previous_reply=previous_reply, prior_request=prior_request,
        )
        if command == ("clarify",):
            collection["personality_clarification"] = message[:250]
        return command
    return None


def settings_notice(action):
    if action == "unavailable":
        return "I couldn't interpret that right now. Try an exact setting or use BIOS SETUP."
    return "Do you mean my settings or the story? If it’s my settings, which one?"


def target_setting(command, current):
    action, _, amount = command[:3]
    if action in ("increase", "decrease", "zwiększ", "zmniejsz") and not 0 <= amount <= 100:
        return None
    if action in ("increase", "zwiększ", "suggest"):
        return min(100, max(0, current + amount))
    if action in ("decrease", "zmniejsz"):
        return max(0, current - amount)
    if 0 <= amount <= 100:
        return amount
    return None


def apply_home_personality_command(command, collection):
    action = command[0]
    session = st.session_state
    humor, honesty = session.get("bios_values", DEFAULTS)
    values = {"humor": humor, "honesty": honesty}
    if action == "status":
        field = command[1]
        if field:
            return f"{field.upper()} // {values[field]}%"
        return f"HUMOR // {humor}% · HONESTY // {honesty}%"
    if action in ("clarify", "unavailable"):
        return settings_notice(action)
    if action == "cancel":
        collection.pop("personality_pending", None)
        return "Settings unchanged."

    field = command[1]
    current = values[field]
    if action == "confirm" and current != command[3]:
        collection.pop("personality_pending", None)
        return f"{field.upper()} is now {current}%. Ask for the adjustment again."
    target = target_setting(command, current)
    if target is None:
        return "Use a value between 0% and 100%."
    if target == current:
        collection.pop("personality_pending", None)
        return f"{field.upper()} is already at {current}%."
    if action == "suggest":
        collection["personality_pending"] = (field, target, current)
        return f"{field.upper()} // {current}% → {target}%. Apply this change? Reply Yes or No."

    values[field] = target
    try:
        reaction = commit_settings(json.dumps(values))
    except (OSError, ValueError):
        return "Save failed. Previous settings retained."
    collection.pop("personality_pending", None)
    return f"{field.upper()} // {target}% · SAVED\n{reaction}"


def resolve_bios_command(request, *, local_only=False):
    message = request.get("message", "")
    draft = request.get("draft")
    if not isinstance(message, str) or not 1 <= len(message) <= 2000 or not isinstance(draft, dict):
        raise ValueError("Invalid BIOS command")
    saved = dict(zip(("humor", "honesty"), st.session_state.get("bios_values", DEFAULTS)))
    for field in saved:
        if type(draft.get(field)) is not int or not 0 <= draft[field] <= 100:
            raise ValueError("Invalid BIOS preview")
    command = home_personality_command(message, bios=True)
    if command is None and local_only:
        fallback = HOME_ADJUSTMENTS.get(settings_text(message))
        if fallback:
            command = ("suggest", *fallback)
    if command is None and not local_only:
        command = settings_intent(
            message, screen="bios", pending=draft != saved, preview=draft,
            previous_reply=str(request.get("previous_reply", ""))[:180],
            prior_request=str(request.get("prior_request", ""))[:120],
        )
    if command is None:
        # The browser already holds the original text. Return only the route.
        return {"action": "story"}
    action = command[0]
    if action in ("confirm", "cancel", "defaults"):
        return {"action": action}
    if action in ("clarify", "unavailable"):
        return {"reply": settings_notice(action), "clarify": action == "clarify"}
    if action == "status":
        fields = [command[1]] if command[1] else list(saved)
        values = " · ".join(f"{field.upper()} // {saved[field]}%" for field in fields)
        changes = " · ".join(f"{field.upper()} // {draft[field]}%" for field in fields if draft[field] != saved[field])
        if changes:
            values += " · UNSAVED PREVIEW " + changes
        return {"reply": values}

    field = command[1]
    target = target_setting(command, draft[field])
    if target is None:
        return {"reply": "Use a value between 0% and 100%."}
    return {"field": field, "value": target,
            "reply": f"{field.upper()} // {target}% · Preview. Apply to save."}


# ============================================================
# BROWSER BRIDGE
# ============================================================

@st.fragment
def render_setup_bridge():
    session = st.session_state
    with st.container(key="coauthor_bios_bridge"):
        with st.form("bios_preferences", clear_on_submit=True):
            payload = st.text_input("BIOS configuration", max_chars=8192)
            apply = st.form_submit_button("Apply BIOS settings")

        if apply:
            session["bios_command_result"] = {}
            session["bios_request_id"] = ""
            try:
                request = json.loads(payload)
                if isinstance(request, dict):
                    session["bios_request_id"] = str(request.get("request_id", ""))[:32]
                if isinstance(request, dict) and request.get("kind") == "command":
                    session["bios_command_result"] = resolve_bios_command(request)
                else:
                    session["bios_reply"] = commit_settings(payload)
            except (OSError, ValueError):
                session["bios_reply"] = "Save failed. Previous settings retained."
            session["bios_sequence"] = session.get("bios_sequence", 0) + 1

        humor, honesty = session.get("bios_values", DEFAULTS)
        reply = escape(session.get("bios_reply", ""), quote=True)
        sequence = session.get("bios_sequence", 0)
        command_result = escape(json.dumps(session.get("bios_command_result", {})), quote=True)
        request_id = escape(session.get("bios_request_id", ""), quote=True)
        st.html(
            f'<span data-bios-request-id="{request_id}" data-bios-sequence="{sequence}" data-humor="{humor}" data-honesty="{honesty}" '
            f'data-default-humor="{TARS.humor}" data-default-honesty="{TARS.honesty}" '
            f'data-reply="{reply}" data-command-result="{command_result}"></span>'
        )


# ============================================================
# MANUAL TESTS
# ============================================================
# Open BIOS while editing a draft. Apply settings and verify the draft and scroll survive.
# Reopen the project and verify both stored values. Discard must not change either value.
# In Concept TARS HOME, read the profile and set humor to 30%. Check the BIOS slider.
# Ask for less humor. Check that the value only changes after you confirm.
# Ask for a character to use less humor. Check that the request reaches the story conversation.
