"""Choose Concept questions and identify the topic of the next conversation turn."""

import random
import re

from .coauthor_dialogue import update_humor_cooldown
from .coauthor_concept_focus import QUESTIONS, QUESTION_TOPICS, invited_topics, message_topics, recent_topics
from .coauthor_concept_groups import GROUP_TOPICS, draw_question_size, group_follow_up
from .coauthor_personalities import TARS, get_personality
from .coauthor_calibration import tone_weight
from .coauthor_shuffle_bag import draw_reaction
from .coauthor_dialogue_memory import fresh_line, remember_line


# ============================================================
# QUESTION CONTEXT
# ============================================================

def direct_author_request(author):
    """Identify explicit requests and instructions outside the interview."""
    # A question in quoted dialogue is not a request from the author.
    request = re.sub(r'"[^"]*"|\u201c[^\u201d]*\u201d', "", author).strip()
    return request.endswith("?") or re.search(
        r"(?:^|[.!?\n]\s*|,\s*|\band\s+)(?:(?:please|just|only|can you|could you)\s+)*"
        r"(?:list|recap|summari[sz]e|review|critique|suggest|compare|explain|brainstorm|"
        r"give me|tell me|what.s missing|status|confirm|approve|accept|no questions|don.t ask|do not ask|"
        r"(?:save|record|log) (?:it|this|that|only)|podsumuj|oce\u0144|bez pyta\u0144|tylko zapisz)\b",
        request, re.I,
    ) is not None


def recent_interview_questions(history):
    """Keep the last five questions that led the author through Concept."""
    questions = []
    explicit_request = False
    for turn in history:
        if turn.role == "user":
            explicit_request = direct_author_request(turn.content)
        elif turn.role == "assistant":
            text = turn.content.strip()
            fields = message_topics(turn)
            if fields and not explicit_request and (text.endswith("?") or text in GROUP_TOPICS):
                questions.append(fields)
            explicit_request = False
    return questions[-5:]


def group_allowed(questions):
    """Reserve room after a pair or triple and cap groups in any five questions."""
    recent = questions[-4:]
    group_count = sum(1 for fields in recent if len(fields) > 1)
    if group_count >= 2:
        return False
    if recent and len(recent[-1]) > 1:
        return False
    return len(recent) < 2 or len(recent[-2]) < 3


def author_linked_topics(author, added):
    """Recognize an author-initiated connection across newly supplied topics."""
    return len(added) >= 2 and bool(re.search(
        r"\b(?:because|therefore|depends on|shapes?|forces?|affects?|influences?|"
        r"leads? to|as a result|dlatego|ponieważ|wpływa na|prowadzi do)\b", author, re.I,
    ))


_INDEPENDENT_QUESTION = re.compile(
    r"[,;]?\s+and\s+(?:what|which|who|where|why|how|can you|could you|would you|"
    r"describe|outline|tell me)\b", re.I,
)


def connected_question(reply):
    """Look for a relationship inside a single decision."""
    if reply in GROUP_TOPICS:
        return True
    question = re.split(r"(?<=[.!])\s+|\n+", reply)[-1]
    if _INDEPENDENT_QUESTION.search(question):
        return False
    return bool(re.search(
        r"\b(?:if|when|as a result|because|relat\w+|connect\w+|shap\w+|"
        r"affect\w+|influenc\w+|chang\w+|driv\w+|forc\w+|depend\w+|"
        r"wpływa\w*|zmienia\w*|gdy|jeśli)\b", question, re.I,
    ))


def collection_reply(content, history, author, added, missing, *, rng=None):
    """Keep useful model replies. Rescue a stalled interview without another API call."""
    reply = content.response
    if not missing or content.discussion_only or content.needs_clarification or content.impacts:
        return reply
    if direct_author_request(author):
        return reply

    # Keep a useful closing question even when it follows a long synopsis.
    reply = reply.strip()
    one_question = reply.endswith("?") and reply.count("?") == 1
    if one_question and len(reply.split()) > 50:
        reply = re.split(r"(?<=[.!])\s+|\n+", reply)[-1]

    asked = invited_topics(reply)
    if one_question:
        asked.update(content.focused_sections)
    recent = recent_topics(history)
    repeated = bool(asked) and asked <= recent
    previous = []
    for turn in history:
        if turn.role == "assistant":
            previous.append(turn.content.strip())
    if not added and not asked:
        return content.response

    questions = recent_interview_questions(history)
    previous_groups = []
    for fields in questions:
        if len(fields) > 1:
            previous_groups.append(fields)
    size = 1
    linked_by_author = author_linked_topics(author, added)
    room_for_group = group_allowed(questions)
    if rng is not None and room_for_group:
        if linked_by_author or len(author.split()) > 8:
            size = draw_question_size(rng)
    if linked_by_author and asked <= set(added) | set(missing):
        # The author can continue their own connected thread during the cooldown.
        if len(asked.intersection(added)) >= 2:
            size = max(size, len(asked))

    model_group = (
        2 <= len(asked) <= min(size, 3) and asked not in previous_groups
        and bool(asked.intersection(missing)) and connected_question(reply)
    )
    if one_question and (len(asked) <= 1 or model_group) and not repeated and reply not in previous:
        content.focused_sections = sorted(asked)
        return reply

    if one_question and len(asked) > 1 and reply not in GROUP_TOPICS:
        # Keep a usable story-specific question from a compound request.
        boundary = _INDEPENDENT_QUESTION.search(reply)
        if boundary:
            first = reply[:boundary.start()].rstrip(" ,;") + "?"
            fields = invited_topics(first)
            if len(fields) == 1 and fields <= set(missing) and not fields <= recent and first not in previous:
                content.focused_sections = sorted(fields)
                return first

    if rng is not None and size > 1 and room_for_group:
        cue = content.delivery
        quiet = bool(cue and (cue.serious or cue.emotional != "ordinary"))
        grouped = group_follow_up(added, missing, recent, previous, quiet, rng,
                                  size=size, excluded=previous_groups)
        if grouped:
            content.focused_sections = list(GROUP_TOPICS[grouped])
            return grouped

    # Prefer questions linked to the new material. History persists across reloads.
    alternatives = []
    for field in missing:
        if field not in recent:
            alternatives.append(field)
    if not alternatives:
        alternatives = missing
    used = []
    for context in added + ["general"]:
        candidates = []
        for field in alternatives:
            for line in QUESTIONS[field].get(context, []):
                if line.count("?") == 1 and line.endswith("?"):
                    if line in previous:
                        used.append(line)
                    else:
                        candidates.append(line)
        if candidates:
            question = (rng or random).choice(candidates)
            break
    else:
        # All seven general pools have questions. Reuse the oldest after exhaustion.
        newest_first = list(reversed(previous))
        question = max(used, key=newest_first.index)
    content.focused_sections = [QUESTION_TOPICS[question]]
    return question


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
    from .coauthor_concept_schema import ConceptResponseSchema
    from types import SimpleNamespace

    from .coauthor_concept_groups import GROUP_QUESTIONS

    all_group_lines = []
    for group, lines in GROUP_QUESTIONS.items():
        fields = group.split("+")
        assert 2 <= len(fields) <= 3 and set(fields) <= set(QUESTIONS)
        assert len(set(fields)) == len(fields)
        assert any(line["text"].endswith("?") for line in lines)
        assert any(line["text"].endswith(".") for line in lines)
        all_group_lines.extend(line["text"] for line in lines)
    print("Distinct group lines", len(set(all_group_lines)))
    assert len(set(all_group_lines)) == len(all_group_lines) == 672

    class FixedRoll(random.Random):
        def __init__(self, roll):
            super().__init__(7)
            self.roll = roll

        def random(self):
            return self.roll

    for roll, size in ((0.74, 1), (0.75, 2), (0.95, 3)):
        model = ConceptResponseSchema(response="Here is the synopsis again.")
        reply = collection_reply(model, [], "Every day at dawn, the streets of Orra turn toward the sea.", ["world"],
                                 ["atmosphere", "main_characters"], rng=FixedRoll(roll))
        print("Collection topics", size, reply, model.focused_sections)
        assert len(model.focused_sections) == size
        assert invited_topics(reply) == set(model.focused_sections)
        if size > 1:
            assert "world" in model.focused_sections

    model = ConceptResponseSchema(
        response="What does the fog do to the mood of Orra?", focused_sections=["atmosphere"],
    )
    preserved = collection_reply(model, [], "Orra changes at dawn.", ["world"],
                                 ["atmosphere", "main_characters"], rng=FixedRoll(0.95))
    print("Keep a useful model question", preserved)
    assert preserved == model.response and model.focused_sections == ["atmosphere"]

    compound = ConceptResponseSchema(
        response="What genre fits Ada's maps, and can you describe the main characters?",
        focused_sections=["genre", "main_characters"],
    )
    reply = collection_reply(compound, [], "Ada tracks the streets as they move toward the sea.",
                             ["world"], ["genre", "main_characters"], rng=FixedRoll(0.95))
    print("Keep a single story-specific decision", reply)
    assert reply == "What genre fits Ada's maps?" and compound.focused_sections == ["genre"]

    pair = {"world", "genre"}
    triple = {"world", "genre", "atmosphere"}
    single = {"main_characters"}
    spacing = [group_allowed(history) for history in ([pair], [triple, single],
               [triple, single, single], [pair, single, pair, single])]
    print("Space out grouped questions", spacing)
    assert spacing == [False, False, True, False]

    rng = FixedRoll(0.80)
    history = []
    for _ in range(10):
        reply = group_follow_up(["world"], ["atmosphere"], set(), history, True, rng)
        assert not history or reply != history[-1]
        history.append(reply)
    print("Quiet group cycle", len(set(history)))
    assert len(set(history)) > 1

    blocked = group_follow_up(["world"], ["atmosphere"], {"atmosphere"}, [], False, rng)
    print("Recently asked group", blocked)
    assert blocked is None

    synopsis = "The story is titled The Atlas. Ada faces a dilemma in a shifting city."
    history = []
    for author, added, missing in (
        ('Ada finds a list marked "Who remembers?"', ["story_idea"], ["genre", "world", "atmosphere"]),
        ("A surreal mystery in a shifting city.", ["genre", "world"], ["atmosphere", "main_conflict"]),
    ):
        model = ConceptResponseSchema(response=synopsis)
        question = collection_reply(model, history, author, added, missing)
        print("Replace repeated synopsis", question, model.focused_sections)
        assert synopsis not in question and question.endswith("?") and question.count("?") == 1
        assert invited_topics(question) == set(model.focused_sections) <= set(missing)
        for turn in history:
            assert question != turn.content
        history.append(SimpleNamespace(role="assistant", content=question))
    for request in ("Please summarize this.", "Just save this.", "Does this premise work?"):
        answer = collection_reply(model, history, request, ["world"], ["genre"])
        print("Honor direct request", request, answer)
        assert answer == synopsis
    closing = "Who would risk everything to keep Ada's maps hidden?"
    model = ConceptResponseSchema(response=(synopsis + " ") * 5 + closing, focused_sections=["main_characters"])
    answer = collection_reply(model, [], "Ada draws maps.", ["story_idea"], ["main_characters"])
    print("Keep the closing question", answer)
    assert answer == closing

    history = [SimpleNamespace(role="assistant", content="What genre fits the distress call?")]
    model = ConceptResponseSchema(response="What genre do you envision? Mystery or fantasy?")
    follow_up = collection_reply(model, history, "Tess keeps the light.", ["main_characters"],
                                 ["world", "genre", "main_conflict"])
    print("Skipped genre", follow_up, model.focused_sections)
    assert invited_topics(follow_up) == set(model.focused_sections)
    assert model.focused_sections[0] in ("world", "main_conflict")
    recap = collection_reply(model, history, "List the gaps.", ["main_characters"], ["genre"])
    print("Requested summary", recap)
    assert recap == model.response
    model.response = "Let's focus on the world, atmosphere, main conflict and story direction."
    follow_up = collection_reply(model, history, "Tess keeps the light.", ["main_characters"],
                                 ["world", "atmosphere", "main_conflict", "story_direction"])
    print("Replace checklist", follow_up)
    assert follow_up.count("?") == 1 and invited_topics(follow_up) == set(model.focused_sections)
    model.response = "Who would recognize Tess's voice through the fog?"
    model.focused_sections = ["main_characters"]
    follow_up = collection_reply(model, history, "The fog carries voices.", ["world"], ["main_characters"])
    print("Keep a story-specific question", follow_up)
    assert follow_up == model.response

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
