"""Local UI translations; stable technical identifiers are not translated."""
import json
import os
import stat
from tempfile import NamedTemporaryFile

from tools.eidos.repository import inspect
from tools.eidos.storage import local_appdata
from .eidos_locale_pl import MESSAGES

LANGUAGES = {"en": "English", "pl": "Polski"}
_language = "en"


def language():
    return _language


def set_language(code):
    global _language
    if code not in LANGUAGES:
        raise ValueError("Unsupported interface language.")
    _language = code


def preference_path():
    return local_appdata() / "EIDOS" / "language.json"


def read_preference(path):
    inspect(path.parent)
    info = inspect(path)
    if info is None:
        return "en"
    if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1 or info.st_size > 1024:
        raise ValueError("Invalid EIDOS language preference.")
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict) or set(value) != {"version", "language"} or value["version"] != 1 or not isinstance(value["language"], str) or value["language"] not in LANGUAGES:
        raise ValueError("Invalid EIDOS language preference.")
    return value["language"]


def load_language():
    try:
        set_language(read_preference(preference_path()))
    except (OSError, ValueError, TypeError):
        set_language("en")
    return language()


def save_language(code):
    if code not in LANGUAGES:
        raise ValueError("Unsupported interface language.")
    path = preference_path()
    read_preference(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = None
    try:
        with NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent, delete=False) as file:
            temporary = file.name
            json.dump({"version": 1, "language": code}, file)
            file.write("\n")
        read_preference(path)
        os.replace(temporary, path)
        temporary = None
    finally:
        if temporary is not None:
            os.unlink(temporary)


def tr(message, **values):
    text = MESSAGES.get(message, message) if _language == "pl" else message
    return text.format(**values) if values else text
