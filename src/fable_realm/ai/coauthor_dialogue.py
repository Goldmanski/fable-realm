"""Read local dialogue using stable profile, stage, language and library keys."""

import json
from pathlib import Path


# ============================================================
# DIALOGUE LIBRARIES
# ============================================================

DIALOGUE_ROOT = Path(__file__).with_name("dialogue")


def load_dialogue(profile, stage, language, library):
    path = DIALOGUE_ROOT / profile / stage / language / f"{library}.json"
    content = path.read_text(encoding="utf-8")
    return json.loads(content)


# ============================================================
# HUMOR BETWEEN RESPONSES
# ============================================================

def update_humor_cooldown(tone, used_humor):
    # Tile questions and reactions share a two-response pause after a joke.
    if used_humor:
        tone["cooldown"] = 2
    else:
        remaining = tone.get("cooldown", 0)
        tone["cooldown"] = max(0, remaining - 1)


# ============================================================
# MANUAL TESTS
# ============================================================

if __name__ == "__main__":
    questions = load_dialogue("tars", "concept", "en", "questions")
    print("Concept sections", len(questions))
    assert len(questions) == 7
    arrival = load_dialogue("tars", "concept", "en", "arrival")
    print("New project greetings", len(arrival["new"]))
    assert arrival["new"]

    tone = {}
    for used_humor, expected in [(True, 2), (False, 1), (False, 0), (False, 0)]:
        update_humor_cooldown(tone, used_humor)
        print("Responses before humor is available again", tone["cooldown"])
        assert tone["cooldown"] == expected
