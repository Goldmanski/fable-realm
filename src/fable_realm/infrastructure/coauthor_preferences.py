"""Local installation preferences. No project or story data lives here."""

import hashlib
import json
import os
from pathlib import Path
from tempfile import NamedTemporaryFile


# ============================================================
# PER-USER PROFILE STORAGE
# ============================================================

def preference_path(user_id, profile):
    account = hashlib.sha256(str(user_id).encode("utf-8")).hexdigest()
    directory = Path.home() / ".fable_realm" / "preferences"
    return directory / account / (profile + ".json")


def read_preferences(path, defaults):
    if not path.exists():
        return defaults
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError("Invalid preferences")
    return data.get("humor"), data.get("honesty")


def write_preferences(path, humor, honesty):
    write_preference_data(path, {"humor": humor, "honesty": honesty})


def write_preference_data(path, data):
    # A failed write must leave the previous settings usable.
    path.parent.mkdir(parents=True, exist_ok=True)
    file = NamedTemporaryFile(dir=path.parent, delete=False, mode="w", encoding="utf-8")
    temporary = Path(file.name)
    try:
        with file:
            json.dump(data, file)
            file.flush()
            os.fsync(file.fileno())
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)


# ============================================================
# MANUAL TESTS
# ============================================================

if __name__ == "__main__":
    from tempfile import TemporaryDirectory

    with TemporaryDirectory() as folder:
        path = Path(folder) / "test.json"
        write_preferences(path, 0, 100)
        saved = read_preferences(path, (75, 90))
        print("Saved profile", saved)
        assert saved == (0, 100)
        assert preference_path("A", "tars") != preference_path("B", "tars")
