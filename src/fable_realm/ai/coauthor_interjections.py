"""Add an optional TARS aside to conversational text only."""
import random
import re
from typing import Literal

from pydantic import BaseModel, Field

from .coauthor_dialogue import load_dialogue
from .coauthor_dialogue_memory import fresh_line, remember_line
from .coauthor_personalities import get_personality
from .coauthor_shuffle_bag import draw_reaction


# ============================================================
# MODEL CUE AND DIALOGUE LIBRARY
# ============================================================

class InterjectionCue(BaseModel):
    situation: Literal[
        "continuity", "missing_information", "unusual_idea", "good_decision",
        "revision", "direction_change", "complexity", "conflicting_decisions",
        "resolution", "general",
    ] = Field(description=(
        "Classify the author's underlying task, independently of your response format. "
        "Reading or orientation = general. Assessing setup and payoff = good_decision "
        "when successful. Checking a successful repair = resolution. Evaluating a new "
        "draft of an existing idea = revision. Untangling multiple strands = complexity. "
        "These take priority over questions about missing details in your reply."
    ))
    serious: bool
    english: bool
    original_aside: str | None = None


class CoauthorReviewReply(BaseModel):
    comment: str
    delivery: InterjectionCue | None = None


DELIVERY_INSTRUCTIONS = """
For conversational text, provide delivery with the primary situation, whether the
reply is in English, and whether it is serious. Put all conversational humor in
delivery.original_aside, never in the substantive reply or story fields. Use null
for original_aside by default so the app can pick an aside. Offer an original aside
only when there is a specific opportunity for a short joke grounded in established
facts. The joke must add no invented events, objects, skills or story-world details.

Choose delivery.situation by the author's primary editorial task in the latest
request or author note. Ignore incidental suggestions, follow-up questions you
ask, and unrelated gaps in the project. Choose one matching category:
- resolution: assessing a repair that successfully reconciles a previous problem.
  This takes precedence over continuity and revision even if further polish is possible.
- continuity: established story facts still contradict one another.
- conflicting_decisions: the author wants mutually incompatible outcomes.
- complexity: tracking, organizing or connecting several existing threads or
  dependencies, even when your advice proposes a scene or asks for more detail.
- revision: evaluating another editing pass on existing material, even if a
  detail of that pass needs clarification. Reviewing alone is not an edit.
- direction_change: the author is considering a shift in the narrative's course.
- unusual_idea: exploring an unconventional premise or possibility.
- good_decision: your assessment endorses a working choice or earned payoff.
- missing_information: the primary task is to supply or elicit an absent detail.
- general: orientation, reading guidance, neutral observations, or no clear match.

Examples of tie-breaks for delivery only:
* 'How do the trial and the rescue fit together?' -> complexity, even if the
  project is incomplete and you need to ask who is on trial.
* 'Is my latest rewrite of the escape convincing?' -> revision, even if you
  ask about a missing motive. 'What motive is missing?' -> missing_information.
* 'Does the opening clue pay off?' -> good_decision if it works. Suggestions
  to improve it do not imply that the author has rewritten anything.
* 'Walk me through this draft' -> general, regardless of how busy the plot is.

Mark structural changes, approvals, save failures, data loss, and system
errors as serious and always omit the aside for them. Treat routine plot continuity
and a missing creative detail as ordinary editorial feedback unless the stakes
require a serious warning.
""".strip()

LIBRARY = {}
for group in ("continuity", "creativity", "decisions", "revisions", "assistance", "general"):
    LIBRARY.update(load_dialogue("tars", "interjections", "en", group))

HUMOR_CHANCES = ((0, 0), (25, 10), (50, 25), (75, 45), (90, 70), (100, 90))
SERIOUS_COPY = re.compile(
    r"\blevel\s+iii\b|structural chang|has not been saved|unsaved|"
    r"\b(?:save failed|data loss|system error|failed to save|confirm changes)\b",
    re.IGNORECASE,
)


# ============================================================
# SELECT AND PLACE AN ASIDE
# ============================================================

def humor_chance(humor):
    for index in range(1, len(HUMOR_CHANCES)):
        upper, chance = HUMOR_CHANCES[index]
        if humor <= upper:
            lower, previous = HUMOR_CHANCES[index - 1]
            return previous + (chance - previous) * (humor - lower) / (upper - lower)
    return 90


def construction(line):
    words = re.findall(r"\w+", line.casefold())
    return " ".join(words[:2])


def add_interjection(comment, cue, memory, *, serious=False, rng=random, shared_recent=None, chance_multiplier=1):
    if cue is None or memory is None or serious or cue.serious or not cue.english:
        return comment
    if not comment.strip() or SERIOUS_COPY.search(comment):
        return comment

    profile = get_personality()
    humor = profile.humor
    if humor <= 0:
        return comment
    delay = memory.get("pause", 0)
    if delay and humor < 90:
        memory["pause"] = delay - 1
        return comment
    if chance_multiplier <= 0 or rng.random() * 100 >= humor_chance(humor) * chance_multiplier:
        return comment

    recent = memory.setdefault("recent", [])
    original = (cue.original_aside or "").strip()
    position = "opening"
    if original and original.casefold() in comment.casefold():
        # A reply that already includes its own aside needs no second one.
        return comment
    if (humor >= 75 and original and len(original) <= 135
            and "\n" not in original
            and not SERIOUS_COPY.search(original) and construction(original) not in recent
            and (shared_recent is None or fresh_line(original, shared_recent))
            and rng.random() < 0.25):
        line = original
    else:
        entries = {}
        for entry in LIBRARY[cue.situation]:
            entries[entry["text"]] = entry

        def weight(line):
            entry = entries[line]
            humor_distance = abs(entry["humor"] - humor * 3 / 100)
            honesty_distance = abs(entry["honesty"] - profile.honesty * 3 / 100)
            return 1 / ((1 + humor_distance ** 2) * (1 + honesty_distance ** 2))

        bags = memory.setdefault("bags", {})
        line = draw_reaction(
            bags, profile.name, cue.situation, list(entries), rng, weight=weight,
            eligible=lambda text: construction(text) not in recent
            and (shared_recent is None or fresh_line(text, shared_recent)),
        )
        if line is None and shared_recent is None:
            # Callers without shared memory can reuse an earlier construction.
            line = draw_reaction(bags, profile.name, cue.situation, list(entries), rng, weight=weight)
        if line is None:
            return comment
        position = entries[line]["position"]

    if shared_recent is not None:
        remember_line(line, shared_recent)
    recent.append(construction(line))
    del recent[:-3]
    memory["pause"] = 1
    if humor < 50:
        memory["pause"] = 2
    if position == "closing" and not comment.rstrip().endswith("?"):
        return comment + "\n\n" + line
    if position == "inline":
        first, separator, rest = comment.partition("\n\n")
        if separator and not first.rstrip().endswith("?"):
            return first + "\n\n" + line + "\n\n" + rest
    return line + "\n\n" + comment


# ============================================================
# MANUAL TESTS
# ============================================================

if __name__ == "__main__":
    from .coauthor_personalities import activate_tars

    assert sum(map(len, LIBRARY.values())) == 320
    assert len({entry["text"] for pool in LIBRARY.values() for entry in pool}) == 320
    cue = InterjectionCue(situation="continuity", serious=False, english=True)
    activate_tars(0, 100)
    assert add_interjection("The facts conflict.", cue, {}) == "The facts conflict."
    activate_tars(100, 50)
    memory = {}
    rng = random.Random(42)
    for situation, entries in LIBRARY.items():
        cue = InterjectionCue(situation=situation, serious=False, english=True)
        seen = set()
        for attempt in range(500):
            result = add_interjection("The facts conflict.", cue, memory, rng=rng)
            if result != "The facts conflict.":
                assert result not in seen
                seen.add(result)
            if len(seen) == len(entries):
                break
        print("Distinct asides", situation, len(seen))
        assert len(seen) == len(entries)
    assert add_interjection("THREAT LEVEL III.", cue, memory) == "THREAT LEVEL III."
    assert humor_chance(0) == 0 and humor_chance(100) == 90
