"""Select local dialogue for the current communication style."""

from .coauthor_dialogue import load_dialogue
from .coauthor_personalities import TARS, get_personality
from .coauthor_shuffle_bag import draw_reaction


# ============================================================
# TONE PREFERENCES
# ============================================================

RESPONSES = load_dialogue("tars", "setup", "en", "responses")
TONE = load_dialogue("tars", "concept", "en", "tone")


def line_tone(line, humor_pool=False):
    # Untagged questions and reactions use a neutral editorial tone.
    humor = 0
    directness = 1
    if humor_pool or line.startswith("*"):
        humor = 2
    if line in TONE["subtle"]:
        humor = 1
    elif line in TONE["sarcastic"]:
        humor = 3
    if line in TONE["gentle"]:
        directness = 0
    elif line in TONE["direct"]:
        directness = 3
    return humor, directness


def tone_weight(line, *, humor_pool=False, seriousness_required=False, ratings=None):
    profile = get_personality()
    humor, directness = line_tone(line, humor_pool)
    if ratings is not None:
        humor, directness = ratings
    humor_target = profile.humor * 3 / 100
    directness_target = profile.honesty * 3 / 100
    humor_fit = 1 / (1 + (humor - humor_target) ** 2)
    directness_fit = 1 / (1 + (directness - directness_target) ** 2)
    if seriousness_required:
        humor_fit = 1
    return humor_fit * directness_fit


# ============================================================
# ONE RESPONSE PER APPLIED CONFIGURATION
# ============================================================

def setup_event(previous, humor, honesty, reset):
    if reset and (humor, honesty) == (TARS.humor, TARS.honesty):
        return "defaults"
    old_humor, old_honesty = previous
    if previous == (humor, honesty):
        return "unchanged"
    if humor == 0:
        return "silent"
    if humor == 100 and honesty == 100:
        return "maximum"
    if humor == 100 and old_humor != humor:
        return "comic"
    if honesty == 100 and old_honesty != honesty:
        return "direct"
    if honesty <= 20 and old_honesty != honesty:
        return "gentle"
    if old_humor != humor and old_honesty != honesty:
        return "both"
    if old_humor < humor:
        return "up_humor"
    if old_humor > humor:
        return "down_humor"
    if old_honesty < honesty:
        return "up_honesty"
    return "down_honesty"


def setup_response(previous, humor, honesty, reset, bags):
    event = setup_event(previous, humor, honesty, reset)
    key = ("setup", "en", event)
    def weight(line):
        return tone_weight(line, seriousness_required=humor == 0)

    return draw_reaction(bags, TARS.name, key, RESPONSES[event], weight=weight)


# ============================================================
# MANUAL TESTS
# ============================================================

if __name__ == "__main__":
    bags = {}
    unique = set()
    for event, lines in RESPONSES.items():
        seen = set()
        for _ in lines:
            reply = draw_reaction(bags, TARS.name, ("setup", "en", event), lines)
            seen.add(reply)
        print(event, len(seen))
        assert len(seen) == len(lines)
        unique.update(seen)
    assert len(unique) == 120
    for target, expected in [((0, 90), "silent"), ((100, 100), "maximum"), ((75, 10), "gentle")]:
        result = setup_event((75, 90), *target, False)
        print(target, result)
        assert result == expected
