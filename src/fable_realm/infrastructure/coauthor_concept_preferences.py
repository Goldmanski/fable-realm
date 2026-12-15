"""Persist local Concept dialogue state alongside BIOS preferences."""
import hashlib
import json
from time import time

from .coauthor_preferences import preference_path, write_preference_data
from ..ai.coauthor_dialogue_memory import fresh_line, remember_line

def memory_path(user_id, project_id):
    project = hashlib.sha256(str(project_id).encode("utf-8")).hexdigest()
    return preference_path(user_id, "tars-concept-" + project)


def load_memory(path):
    memory = {"bags": {}, "tone": {}, "interjections": {"bags": {}}, "behavior": {}}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        memory["bags"] = {(profile, tuple(key)): bag for profile, key, bag in data["bags"]}
        memory["tone"] = data["tone"]
        memory["behavior"] = data["behavior"]
        memory["interjections"] = data["interjections"]
        memory["interjections"]["bags"] = {
            (profile, key): bag for profile, key, bag in data["interjection_bags"]
        }
    except (OSError, ValueError, KeyError, TypeError):
        return {"bags": {}, "tone": {}, "interjections": {"bags": {}}, "behavior": {}}
    return memory


def store_memory(path, memory):
    interjections = memory["interjections"]
    data = {
        "bags": [[profile, key, bag] for (profile, key), bag in memory["bags"].items()],
        "tone": memory["tone"],
        "behavior": memory["behavior"],
        "interjections": {key: value for key, value in interjections.items() if key != "bags"},
        "interjection_bags": [
            [profile, key, bag] for (profile, key), bag in interjections.get("bags", {}).items()
        ],
    }
    try:
        write_preference_data(path, data)
    except OSError:
        # Keep the working session available if preference storage is read-only.
        pass


def after_break(behavior, *, now=None):
    if now is None:
        now = time()
    previous = behavior.get("last_active", now)
    behavior["last_active"] = now
    return now - previous >= 86400


# ============================================================
# MANUAL TESTS
# ============================================================

if __name__ == "__main__":
    from pathlib import Path
    from tempfile import TemporaryDirectory

    with TemporaryDirectory() as directory:
        path = Path(directory) / "dialogue.json"
        memory = load_memory(path)
        memory["bags"][("TARS", ("concept", "en", "new"))] = {"remaining": ["Second."]}
        recent = memory["tone"].setdefault("recent", [])
        remember_line("One.", recent)
        store_memory(path, memory)
        restored = load_memory(path)
        print("Restored dialogue preferences", restored)
        assert restored == memory
        assert not fresh_line("One!", restored["tone"]["recent"])
        assert not after_break(restored["behavior"], now=10)
        assert after_break(restored["behavior"], now=86411)
