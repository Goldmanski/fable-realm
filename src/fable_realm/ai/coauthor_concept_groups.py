"""Choose a related group of Concept elements for the local follow-up."""

from .coauthor_calibration import line_tone, tone_weight
from .coauthor_dialogue import load_dialogue
from .coauthor_personalities import TARS, get_personality
from .coauthor_shuffle_bag import draw_reaction
from ..domain.story_origin import CONCEPT_FIELDS


GROUP_QUESTIONS = load_dialogue("tars", "concept", "en", "group_pairs")
GROUP_QUESTIONS.update(load_dialogue("tars", "concept", "en", "group_triples"))
GROUP_TOPICS = {}
GROUP_TONES = {}
for group, entries in GROUP_QUESTIONS.items():
    fields = tuple(group.split("+"))
    for entry in entries:
        text = entry["text"]
        GROUP_TOPICS[text] = fields
        GROUP_TONES[text] = (entry.get("humor"), entry.get("directness"))


def draw_question_size(rng):
    roll = rng.random()
    if roll < 0.75:
        return 1
    if roll < 0.95:
        return 2
    return 3


def group_follow_up(added, missing, recent, previous, quiet, rng, *, size=None, excluded=()):
    """Draw a group only if it connects new material with a topic to develop."""
    if size is None:
        size = draw_question_size(rng)
    if size == 1:
        return None

    gaps = set(missing) - recent
    known = set(CONCEPT_FIELDS) - set(missing)
    if not gaps:
        return None
    allow_humor = not quiet and get_personality().humor > 0
    for reply in previous[-2:]:
        if reply in GROUP_TONES and group_tone(reply)[0] > 0:
            allow_humor = False

    candidates = {}
    for group, entries in GROUP_QUESTIONS.items():
        fields = set(group.split("+"))
        if (len(fields) == size and fields not in excluded
                and fields.intersection(added) and fields.intersection(gaps)):
            eligible = []
            for entry in entries:
                text = entry["text"]
                requirements_met = set(entry["requires"]) <= known
                targets_gap = set(entry["targets"]).intersection(gaps)
                humor, _ = group_tone(text)
                if requirements_met and targets_gap and (allow_humor or humor == 0):
                    eligible.append(text)
            if eligible:
                candidates[group] = eligible
    if not candidates:
        return None

    group = rng.choice(list(candidates))
    lines = candidates[group]
    # Prefer the least used lines even when eligibility changes during a cycle.
    counts = dict.fromkeys(lines, 0)
    last = None
    for reply in previous:
        if reply in counts:
            counts[reply] += 1
            last = reply
    least_used = min(counts.values())
    remaining = []
    for line in lines:
        if counts[line] == least_used:
            remaining.append(line)
    key = ("concept", "en", "group", group)
    bags = {(TARS.name, key): {"remaining": remaining, "last": last}}
    return draw_reaction(bags, TARS.name, key, lines, rng, weight=group_weight)


def group_tone(text):
    humor, directness = GROUP_TONES[text]
    legacy_humor, legacy_directness = line_tone(text)
    if humor is None:
        humor = legacy_humor
    if directness is None:
        directness = legacy_directness
    return humor, directness


def group_weight(text):
    return tone_weight(text, ratings=group_tone(text))


# ============================================================
# MANUAL TESTS
# ============================================================

if __name__ == "__main__":
    from itertools import combinations
    from random import Random

    expected = set()
    tested = 0
    for size in (2, 3):
        for fields in combinations(CONCEPT_FIELDS, size):
            expected.add(frozenset(fields))
    actual = {frozenset(key.split("+")) for key in GROUP_QUESTIONS}
    print("Covered groups", len(actual))
    assert actual == expected

    for mask in range(128):
        missing = []
        added = []
        for index, field in enumerate(CONCEPT_FIELDS):
            if mask & (1 << index):
                added.append(field)
            else:
                missing.append(field)
        for seed in range(100):
            reply = group_follow_up(added, missing, set(), [], True, Random(mask * 100 + seed))
            if reply:
                fields = GROUP_TOPICS[reply]
                assert set(fields).intersection(added)
                assert set(fields).intersection(missing)
                assert group_tone(reply)[0] == 0
            tested += 1
    print("State and draw checks", tested)
    assert tested == 12800
