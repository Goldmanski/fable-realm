"""Session-local, independent reaction cycles for each personality and situation."""

import random


# ============================================================
# DRAW WITHOUT REPLACEMENT
# ============================================================

def draw_reaction(bags, profile, category, lines, rng=random, *, allow_humor=True, weight=None, avoid=None, eligible=None):
    if not lines:
        return None

    pool = bags.setdefault((profile, category), {})
    if not pool.get("remaining"):
        # Shuffle a copy so another session can use the original library.
        remaining = list(lines)
        rng.shuffle(remaining)
        pool["remaining"] = remaining

    remaining = pool["remaining"]
    previous = pool.get("last")
    # Search from the end. A deferred joke stays in this cycle for a later draw.
    candidates = []
    weights = []
    for index in range(len(remaining) - 1, -1, -1):
        line = remaining[index]
        repeats_previous = len(lines) > 1 and (line == previous or line == avoid)
        blocked_joke = line.startswith("*") and not allow_humor
        allowed = eligible is None or eligible(line)
        if allowed and not repeats_previous and not blocked_joke:
            candidates.append(index)
            if weight is not None:
                weights.append(weight(line))

    if not candidates:
        return None
    selected_index = candidates[0]
    if weight is not None:
        selected_index = rng.choices(candidates, weights=weights, k=1)[0]
    pool["last"] = remaining.pop(selected_index)
    pool["draws"] = pool.get("draws", 0) + 1
    return pool["last"]


# ============================================================
# MANUAL TESTS
# ============================================================

if __name__ == "__main__":
    bags = {}
    rng = random.Random(12)
    sample = ["a", "b", "c"]
    previous = None
    for cycle in range(10):
        results = []
        for _ in sample:
            results.append(draw_reaction(bags, "TARS", "test", sample, rng))
        print("Reaction cycle", results)
        assert sorted(results) == sample and results[0] != previous
        previous = results[-1]
    other = draw_reaction(bags, "Other", "test", ["one"], rng)
    print("Independent profile", other)
    assert other == "one" and len(bags) == 2

    options = ["*Joke", "Plain"]
    first = draw_reaction(bags, "TARS", "tone", options, rng, allow_humor=False)
    print("Serious response", first)
    assert first == "Plain"
    deferred = draw_reaction(bags, "TARS", "tone", options, rng, allow_humor=False)
    print("No eligible line", deferred)
    assert deferred is None
    released = draw_reaction(bags, "TARS", "tone", options, rng)
    print("Deferred line still available", released)
    assert released == "*Joke"
