"""Select local questions for empty Concept tiles. Never write them to the story."""

import random

from .coauthor_dialogue import load_dialogue, update_humor_cooldown
from .coauthor_personalities import TARS, get_personality
from .coauthor_calibration import tone_weight
from .coauthor_shuffle_bag import draw_reaction
from .coauthor_dialogue_memory import fresh_line, remember_line


# ============================================================
# QUESTION CONTEXT
# ============================================================

QUESTIONS = load_dialogue("tars", "concept", "en", "questions")


def available_contexts(field, collected, visited):
    pools = QUESTIONS[field]
    contexts = []
    if not collected:
        contexts.append("first")
    elif len(collected) == len(QUESTIONS) - 1:
        contexts.append("last")
    else:
        for name in collected:
            if name in pools:
                contexts.append(name)
    if field in visited:
        contexts.append("returning")

    return contexts


# ============================================================
# QUESTION SELECTION
# ============================================================

def opening_question(field, collected, visited, bags, rng=random, *, tone=None):
    pools = QUESTIONS[field]
    contexts = available_contexts(field, collected, visited)
    if tone is None:
        tone = {}

    # At the default humor setting the mix is 65% context, 25% general, 10% dry humor.
    roll = rng.random()
    category = "general"
    humor = get_personality().humor
    allow_humor = humor > 0 and tone.get("cooldown", 0) == 0
    humor_chance = 0.10 * humor / TARS.humor
    if humor > TARS.humor:
        # Keep the familiar default mix and make the highest settings audible.
        humor_chance += 0.65 * (humor - TARS.humor) / (100 - TARS.humor)
    if allow_humor and roll < humor_chance:
        category = "humor"
    elif roll >= 0.35 and contexts:
        category = rng.choice(contexts)

    # Do not refill a short pool while another suitable pool still has fresh lines.
    candidates = ["general"] + contexts
    if category != "humor":
        category = prefer_fresh_pool(field, candidates, category, bags, rng)
    key = ("concept", "en", field, category)
    update_humor_cooldown(tone, category == "humor")
    def weight(line):
        return tone_weight(line, humor_pool=category == "humor")

    recent = tone.setdefault("recent", [])
    line = draw_reaction(bags, TARS.name, key, pools[category], rng, weight=weight,
                         eligible=lambda text: fresh_line(text, recent))
    if line is None:
        line = draw_reaction(bags, TARS.name, key, pools[category], rng, weight=weight)
    remember_line(line, recent)
    return line


def prefer_fresh_pool(field, candidates, category, bags, rng):
    pools = QUESTIONS[field]
    cycles = {}
    for candidate in candidates:
        key = ("concept", "en", field, candidate)
        pool = bags.get((TARS.name, key), {})
        # Integer division counts complete passes through pools of different sizes.
        draw_count = pool.get("draws", 0)
        cycles[candidate] = draw_count // len(pools[candidate])
    earliest = min(cycles.values())
    if cycles[category] > earliest:
        fresh = []
        for candidate in candidates:
            if cycles[candidate] == earliest:
                fresh.append(candidate)
        category = rng.choice(fresh)
    return category


# ============================================================
# MANUAL TESTS
# ============================================================

if __name__ == "__main__":
    from itertools import combinations
    from .coauthor_personalities import activate_tars

    def expected_questions(pools, collected, total_others):
        eligible = pools["general"] + pools["humor"]
        if not collected:
            eligible += pools["first"]
        elif len(collected) == total_others:
            eligible += pools["last"]
        else:
            for name in collected:
                eligible += pools.get(name, [])
        return eligible

    unique = set()
    scenarios = 0
    rng = random.Random(42)
    bags = {}
    for field, pools in QUESTIONS.items():
        empty_bags = {}
        activate_tars(0, 90)
        plain_count = len(pools["first"]) + len(pools["general"]) + len(pools["returning"])
        for cycle in range(3):
            seen = set()
            for visit in range(plain_count):
                question = opening_question(field, [], {field}, empty_bags, rng)
                assert question not in seen
                seen.add(question)
            print(field, "unique questions in cycle", cycle, len(seen))
            assert len(seen) == plain_count
        activate_tars(TARS.humor, TARS.honesty)
        others = list(QUESTIONS)
        others.remove(field)
        for category, lines in pools.items():
            assert category in others or category in ("general", "humor", "first", "last", "returning")
            for line in lines:
                assert line.strip() and line not in unique
                unique.add(line)
        for size in range(len(others) + 1):
            for collected in combinations(others, size):
                eligible = expected_questions(pools, collected, len(others))
                for visited in (set(), {field}):
                    if visited:
                        eligible += pools["returning"]
                    for _ in range(20):
                        question = opening_question(field, collected, visited, bags, rng)
                        assert question in eligible
                    scenarios += 1
    print("Distinct questions and scenarios", len(unique), scenarios)
    assert len(unique) == 406 and scenarios == 896
