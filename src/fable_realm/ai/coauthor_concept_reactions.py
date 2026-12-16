"""Local Concept dialogue. Only the presentation layer sees these lines."""

import random
import re

from .coauthor_dialogue import load_dialogue, update_humor_cooldown
from .coauthor_personalities import TARS, get_personality
from .coauthor_calibration import tone_weight
from .coauthor_shuffle_bag import draw_reaction
from .coauthor_dialogue_memory import fresh_line, remember_line
from ..domain.story_origin import CONCEPT_FIELDS


# ============================================================
# CONCEPT DIALOGUE LIBRARIES
# ============================================================

LIBRARIES = (
    "arrival", "collection", "confirmation", "editing", "impact", "resolution",
    "behavior", "finish", "clarification", "record", "review", "recovery",
)
RECOVERY_EVENTS = {"stale_proposal", "ai_failed", "message_failed", "recover_partial",
                   "recover_missing", "decision_block"}

# Keep consequential messages literal regardless of the humor slider.
SERIOUS_EVENTS = {"critical", "conflict", "dependency", "recover"}

WARNING_EVENTS = {"I": "low", "II": "moderate", "III": "critical"}


def load_reactions():
    pools = {}
    for group in LIBRARIES:
        reactions = load_dialogue("tars", "concept", "en", group)
        for event, lines in reactions.items():
            if event in pools:
                raise ValueError(f"Duplicate Concept dialogue event: {event}")
            pools[event] = lines
    return pools


POOLS = load_reactions()

COLLECTION_EVENTS = {"first", "next", "multiple", "updated", "half", "one_gap",
                     "all_at_once", "last", "recover"}
CONFIRMATION_EVENTS = {"first_confirm", "single", "several", "one_pending",
                       "batch", "finished", "unlock", "refinished", "revised", "resolved"}


def speak(event, values, bags, tone, rng=random, *, structural=False):
    key = ("concept", "en", event)
    humor = get_personality().humor
    last = tone.get("last_line")
    serious = structural or event in SERIOUS_EVENTS or event in RECOVERY_EVENTS or event in {"auto_partial", "keep_related"} or humor == 0
    allow_humor = not serious and tone.get("cooldown", 0) == 0
    if allow_humor and humor < 100:
        allow_humor = rng.randrange(100) < humor

    def weight(line):
        score = tone_weight(line, seriousness_required=serious)
        if humor == 100 and allow_humor and line.startswith("*"):
            # Prefer a punchline early in the cycle while respecting the shared pause.
            score *= 12
        return score

    lines = POOLS[event]
    recent = tone.setdefault("recent", [])

    def eligible(line):
        return fresh_line(line.lstrip("*").format(**values), recent)

    line = None
    if not serious:
        line = draw_reaction(bags, TARS.name, key, lines, rng,
                             allow_humor=allow_humor, weight=weight, avoid=last, eligible=eligible)
        if line is None:
            line = draw_reaction(bags, TARS.name, key, lines, rng,
                                 allow_humor=allow_humor, weight=weight, avoid=last)
    if line is None:
        # Keep deferred jokes in the main cycle. The plain pool stays available
        # through a cooldown or a run of serious replies.
        plain = []
        for candidate in lines:
            if not candidate.startswith("*"):
                plain.append(candidate)
        plain_key = ("concept", "en", event, "serious")
        line = draw_reaction(bags, TARS.name, plain_key, plain, rng, weight=weight,
                             avoid=last, eligible=eligible)
        if line is None:
            line = draw_reaction(bags, TARS.name, plain_key, plain, rng, weight=weight, avoid=last)
        if line is None and plain:
            # The next cycle can avoid the last line even if this cycle cannot.
            bags.pop((TARS.name, plain_key), None)
            line = draw_reaction(bags, TARS.name, plain_key, plain, rng, weight=weight, avoid=last)
    if line is None:
        update_humor_cooldown(tone, False)
        return ""

    tone["last_line"] = line
    update_humor_cooldown(tone, line.startswith("*"))
    spoken = line.lstrip("*").format(**values)
    remember_line(spoken, recent)
    return spoken


# ============================================================
# STORY RECORD AND PROGRESS
# ============================================================

def label(field):
    return field.replace("_", " ").title()


def record_snapshot(concept, rows, state):
    # Hashes are only compared inside this session. Keep story text out of reaction memory.
    entries = {}
    confirmed = set()
    for field in CONCEPT_FIELDS:
        value = (getattr(concept, field).value or "").strip()
        if value:
            entries[field] = hash(value)
            if getattr(concept, field).accepted:
                confirmed.add(field)
    changes = []
    for row in rows:
        changes.append((row["key"], hash(row["previous_full"]), hash(row["proposed_full"])))
    return {
        "entries": entries,
        "confirmed": confirmed,
        "changes": tuple(sorted(changes)),
        "warning": bool(state.get("warnings")),
        "ready": concept.status == "Ready",
    }


def arrival(snapshot, new):
    count = len(snapshot["entries"])
    if snapshot["changes"]:
        return "conflict"
    if snapshot["ready"]:
        return "complete"
    if count == len(CONCEPT_FIELDS):
        return "pending"
    if count:
        return "partial"
    if new:
        return "new"
    return "empty"


def collection_event(before, now, action, values):
    entries = now["entries"]
    old = before["entries"]
    # Subtract earlier field names to count only sections filled for the first time.
    added = entries.keys() - old.keys()
    count = len(entries)
    values["added"] = len(added)
    names = []
    for field in CONCEPT_FIELDS:
        if field in added:
            names.append(label(field))
        elif field not in entries:
            values["missing"] = label(field)
    values["field"] = ", ".join(names)
    if not added:
        if old.keys() == entries.keys() and old != entries:
            return "updated"
        return None
    if action == "recover":
        return "recover"
    if count == len(CONCEPT_FIELDS):
        if not old:
            return "all_at_once"
        return "last"
    if count == len(CONCEPT_FIELDS) - 1:
        return "one_gap"
    if len(added) > 1:
        return "multiple"
    if count == 1:
        return "first"
    if count == len(CONCEPT_FIELDS) // 2 + 1:
        return "half"
    return "next"


def approval_event(before, now, action, values, memory):
    approved = now["confirmed"] - before["confirmed"]
    values["number"] = len(approved)
    if before["changes"]:
        if action == "discard":
            memory["discarded"] = before["changes"]
            return "discard"
        if action != "confirm":
            return None
        if before["warning"] or memory.get("had_conflict"):
            return "resolved"
        if len(approved) == 1 and not now["ready"] and not before["confirmed"]:
            return "updated"
        if now["ready"] and len(before["confirmed"]) == len(CONCEPT_FIELDS):
            return "refinished"
        if len(approved) > 1:
            return "several"
        return "revised"
    if not approved:
        return None
    if now["ready"]:
        if action == "confirm_all" and len(approved) > 1:
            return "batch"
        if memory.get("completed"):
            return "refinished"
        return random.choice(("finished", "unlock"))
    if len(approved) > 1:
        return "several"
    # Exactly one field remains after the empty and multiple-selection checks.
    approved_field, = approved
    values["field"] = label(approved_field)
    pending = now["entries"].keys() - now["confirmed"]
    if len(pending) == 1:
        pending_field, = pending
        values["pending"] = label(pending_field)
        return "one_pending"
    if not before["confirmed"]:
        return "first_confirm"
    return "single"


# ============================================================
# REVIEW AND EDITING DECISIONS
# ============================================================

def review_event(memory, now, state, action, values):
    step = state["step"]
    if state.get("question"):
        return "creative"
    if step == "edit":
        if action == "resume":
            return "reopen"
        if memory.get("proposal_edits"):
            return "again"
        return "own"
    if state.get("dependency"):
        if action in ("keep", "auto", "return", "submit", "resume"):
            return "dependency"
        return None
    if step == "ready":
        return "ready"
    if action == "undo":
        if memory.pop("undo_dependency", False):
            return "restore"
        return "undo"
    if action == "keep" and state.get("kept"):
        last_kept = state["kept"][-1]
        field = last_kept.split(".")[-1]
        values["field"] = label(field)
        return "keep"
    if action == "auto":
        return "automatic"
    if action == "resume":
        return "resume"
    if action in ("apply", "skip", "review"):
        return skipped_item_event(memory, state, action)
    if action in ("submit", "recover"):
        if state["warnings"]:
            highest_level = state["warnings"][0][0]
            return WARNING_EVENTS[highest_level]
        if now["changes"] == memory.get("discarded"):
            return "revisit"
        return "proposal"
    return None


def skipped_item_event(memory, state, action):
    # Mention a run of deferred choices only once, even when the queue wraps.
    if state["index"] in state["skipped"]:
        if memory.get("revisiting_skips"):
            return None
        memory["revisiting_skips"] = True
        return "skipped"
    memory.pop("revisiting_skips", None)
    if action == "skip" and len(state["skipped"]) == 2 and not memory.get("defer_notice"):
        memory["defer_notice"] = True
        return "defer"
    return None


def editing_event(memory, now, action, field, values):
    values["field"] = label(field)
    if action == "return" or memory.get("unfinished") == field:
        return "reopen"
    memory["unfinished"] = field
    edits = memory.get("edits", {}).get(field, 0)
    # Count the edit being opened and comment only on every third visit.
    if (edits + 1) % 3 == 0:
        return "repeat"
    if field in now["confirmed"]:
        return "edit_saved"
    return "edit_draft"


# ============================================================
# EVENT PRIORITY AND SESSION MEMORY
# ============================================================

def choose_event(memory, before, now, action, state, collection, values):
    mode = collection.get("mode", "menu")
    if collection.get("paused"):
        if mode == "menu" and action in ("home", "return"):
            return "pause"
        return None
    if now["changes"]:
        if action == "return" and not state.get("question") and not state.get("dependency"):
            if state["step"] == "edit":
                return "reopen"
            return "conflict"
        return review_event(memory, now, state, action, values)
    if mode == "edit":
        return editing_event(memory, now, action, collection["field"], values)
    if mode != "menu":
        return None
    if collection.get("clarification"):
        return "creative"
    if action in ("new", "return"):
        return arrival(now, action == "new")
    if action in ("confirm", "discard", "confirm_one", "confirm_all"):
        return approval_event(before, now, action, values, memory)
    newly_confirmed = now["confirmed"] - before["confirmed"]
    if action == "submit" and newly_confirmed and not before["changes"]:
        return approval_event(before, now, action, values, memory)
    if action in ("submit", "recover"):
        return collection_event(before, now, action, values)
    return None


def saved_decision(messages):
    # Free-text decisions can return without a command. Check the saved reply.
    if messages:
        reply = messages[-1].content or ""
        if reply.startswith("I discarded the proposal"):
            return "discard"
        if reply.startswith("Confirmed, Coop."):
            return "confirm"
    return "decision"


def remember_edits(memory, before, now, state, collection, action):
    has_changes = bool(now["changes"])
    submitted_proposal = action == "submit" and has_changes and memory.get("editing_proposal")
    if submitted_proposal and state.get("dependency") is None:
        memory["proposal_edits"] = True
    if action == "submit" and memory.get("editing_field"):
        field = memory.pop("unfinished", memory["editing_field"])
        if now["entries"].get(field) != before["entries"].get(field) or now["changes"]:
            edits = memory.setdefault("edits", {})
            edits[field] = edits.get(field, 0) + 1
    memory["editing_field"] = None
    if not has_changes and collection.get("mode") == "edit":
        memory["editing_field"] = collection.get("field")
    memory["editing_proposal"] = has_changes and state["step"] == "edit"
    if action == "keep":
        memory["undo_dependency"] = bool(state.get("dependency"))
    if now["warning"]:
        memory["had_conflict"] = True


def update_progress_memory(memory, now):
    if now["ready"]:
        memory["completed"] = True
    if not now["changes"]:
        memory.pop("defer_notice", None)
        memory.pop("revisiting_skips", None)
        memory.pop("had_conflict", None)
        memory.pop("proposal_edits", None)


def has_model_welcome(event, messages):
    # The opening reply already welcomes the author, including on a reopen
    # before the author has sent their first message.
    if event in ("new", "empty", "return_later") and len(messages) == 1:
        opening = messages[0]
        if opening.role == "assistant" and (opening.content or "").strip():
            return True

    return False


def refresh_reaction(session, concept, rows, state, collection, error, messages):
    memory = collection.setdefault("dialogue", {})
    now = record_snapshot(concept, rows, state)
    before = memory.get("snapshot", now)
    action = collection.pop("dialogue_action", None)
    if action is None and session.get("concept_coauthor_startup_intro_pending"):
        action = "new"
    elif action is None and not memory:
        action = "return"
    memory["snapshot"] = now
    # A rerun without an action reuses the visible line unless the record changed elsewhere.
    changed_elsewhere = not error and not action and before != now
    if (error and "error_event" not in collection) or changed_elsewhere:
        memory.pop("line", None)
        memory.pop("event", None)
        return
    if not action and not error:
        return

    if action == "decision" and not rows:
        action = saved_decision(messages)
    remember_edits(memory, before, now, state, collection, action)
    values = {"count": len(now["entries"])}
    event = None
    local = collection.get("reaction_preferences")
    if local is not None:
        behavior = local["behavior"]
        if not rows:
            for name in ("keep", "apply", "deferred_announced"):
                behavior.pop(name, None)
        previous = memory.get("view")
        memory["view"] = None
        previous_question = memory.pop("question_text", None)
        if state.get("question") or collection.get("clarification"):
            memory["view"] = "question"
            memory["question_text"] = clarification_text(state, collection)
        if error:
            event = collection.pop("error_event", "message_failed")
        else:
            event = contextual_event(
                concept, rows, state, collection, action, previous, behavior,
                previous_question=previous_question,
            )
            behavior.pop("after_break", None)
    if not event:
        event = choose_event(memory, before, now, action, state, collection, values)
    update_progress_memory(memory, now)
    memory["event"] = event
    memory["line"] = ""
    if not event or has_model_welcome(event, messages):
        return

    if local is None:
        bags = session.setdefault("coauthor_reaction_bags", {})
        tone = session.setdefault("concept_tars_tone", {})
    else:
        bags = local["bags"]
        tone = local["tone"]
    structural = collection.get("quiet_reply", False)
    for level, _, _ in (state or {}).get("warnings", []):
        if level == "III":
            structural = True
    memory["line"] = speak(event, values, bags, tone, structural=structural)


# ============================================================
# CONTEXTUAL REACTIONS
# ============================================================

def clarification_text(state, collection):
    question = state.get("question") or collection.get("clarification_message") or ""
    if not question:
        return None
    choices = state.get("clarification") or collection.get("clarification") or []
    return " ".join(re.findall(r"\w+", " ".join([question, *choices]).casefold()))


def contextual_event(concept, rows, state, collection, action, previous, behavior, *, previous_question=None):
    mode = collection.get("mode", "menu")
    paused = collection.get("paused")
    if state.get("question") or (mode == "menu" and collection.get("clarification")):
        if not action or action in ("navigate", "home", "record", "element"):
            return None
        if action in ("auto", "auto_choice"):
            return "auto_choice"
        if collection.get("clarification_structural") or any(
            level == "III" for level, _, _ in state.get("warnings", [])
        ):
            return "clarify_structural"
        if previous == "question" and previous_question:
            if previous_question == clarification_text(state, collection):
                return "clarify_again"
        if len(state.get("clarification") or collection.get("clarification", [])) >= 2:
            return "clarify_options"
        if collection.get("delivery_situation") == "missing_information":
            return "clarify_missing"
        return "clarify_intent"
    if rows and not paused:
        return contextual_review(rows, state, action, behavior)
    if action == "return" and behavior.get("after_break") and mode == "menu" and not rows:
        return "return_later"
    if action == "recover" and not rows:
        if collection.get("recovery_outcome") in ("recover_partial", "recover_missing"):
            return collection["recovery_outcome"]
    record_actions = ("record", "element", "list", "confirmed", "navigate", "return")
    entered_record = action in record_actions or bool(action and action.startswith("section:"))
    if mode == "item" and entered_record:
        section = getattr(concept, collection["field"])
        if section.accepted and (section.value or "").strip():
            return "record_item_confirmed"
    if mode in ("list", "confirmed", "item") and not paused and entered_record:
        target = (mode, collection.get("field") if mode == "item" else None)
        visited = collection.setdefault("record_reactions", set())
        if target in visited:
            return None
        visited.add(target)
        if mode == "confirmed":
            return "record_confirmed"
        if mode == "list":
            if all((getattr(concept, field).value or "").strip() for field in CONCEPT_FIELDS):
                return "record_complete"
            return "record_partial"
        section = getattr(concept, collection["field"])
        if (section.value or "").strip():
            return "record_item_pending"
    return None


def contextual_review(rows, state, action, behavior):
    step = state["step"]
    warnings = state.get("warnings", [])
    if action == "auto":
        return "auto_partial" if state.get("dependency") else "auto_verified"
    if action == "keep" and state.get("dependency"):
        return "keep_related"
    if action in ("keep", "apply"):
        count = behavior.get(action, 0) + 1
        behavior[action] = count
        behavior.pop("apply" if action == "keep" else "keep", None)
        if count == 3 and step != "ready":
            return "keep_streak" if action == "keep" else "apply_streak"
    elif action in ("skip", "undo", "discard", "confirm", "submit"):
        behavior.pop("keep", None)
        behavior.pop("apply", None)
    if action in ("inspect", "affected") and step == "inspect":
        keys = {row["key"] for row in rows}
        for _, key, _ in state.get("warnings", []):
            keys.add(key)
        if len(keys) >= 5:
            return "scope_major"
        return "scope_single" if len(keys) == 1 else "scope_many"
    if action == "review" and step == "item":
        return "individual_start"
    if action in ("full",) and step == "full":
        if state["index"] not in state["done"]:
            return "individual_full"
    if action in ("apply", "skip") and step in ("item", "full"):
        pending = set(range(len(rows))) - set(state["done"])
        if pending and pending.issubset(state["skipped"]):
            if not behavior.get("deferred_announced"):
                behavior["deferred_announced"] = True
                return "individual_deferred"
        else:
            behavior.pop("deferred_announced", None)
        if action == "apply":
            if len(pending) == 1:
                return "individual_last"
            if len(state["done"]) == 1:
                return "individual_first"
    if action == "submit" and state.get("revision_feedback"):
        return state["revision_feedback"]
    if action == "review" and step in ("alert", "local"):
        return "proposal_revisit"
    return None


# ============================================================
# HOME MESSAGE FORMATTING
# ============================================================

FIELD_LABELS = "|".join(label(field) for field in CONCEPT_FIELDS)
FIELD_LIST = rf"(?:{FIELD_LABELS})(?:(?:, and |, | and )(?:{FIELD_LABELS}))*"
COLLECTION_TARGET = (
    rf"{FIELD_LIST}(?: details| you provided)?"
    r"|(?:these|those|the|your|new) (?:details|entries|updates|changes|elements)"
    r"|(?:that|this|it)"
)
COLLECTION_ACKNOWLEDGMENT = re.compile(
    # Match a complete status sentence. A description after "as" or a colon is story context.
    rf"^(?:I(?:['’]ve| have)? (?:noted(?: down)?|recorded|added|updated|collected|logged)"
    rf" (?:(?:the|your) )?(?:{COLLECTION_TARGET})"
    rf"|(?:the |your )?(?:{COLLECTION_TARGET}) (?:has|have) been"
    r" (?:noted|recorded|added|updated|collected|logged|detailed and captured|defined and added))"
    r"(?:, COOP)?\.(?:\s+|$)",
    re.IGNORECASE,
)


def collection_follow_up(message):
    # A standalone acknowledgment adds no detail. Keep every sentence that follows the status.
    message = re.sub(r"^(?:Got it|Understood|Noted|Great progress)(?:, COOP)?[.!](?:\s+|$)",
                     "", message.lstrip(), flags=re.IGNORECASE)
    return COLLECTION_ACKNOWLEDGMENT.sub("", message, count=1)


def home_message(message, collection):
    """Retain model questions, actual save details and the existing next-step guidance."""
    memory = collection.get("dialogue", {})
    line = memory.get("line")
    if not line:
        return message
    event = memory["event"]
    if event == "discard":
        return line
    progress = event in COLLECTION_EVENTS or event in CONFIRMATION_EVENTS
    # Only replace the service's known confirmation prefix. Keep names and linked saves.
    confirmation = re.match(r"^Confirmed, Coop\. I (?:saved|updated) ([^.]+)\.\s*", message)
    if progress and confirmation:
        target = confirmation.group(1)
        message = message[confirmation.end():]
        if "your Blueprint for review" in target:
            message = "I updated " + target + ". " + message
        elif target.casefold() not in line.casefold() and not target.startswith("all ") and target != "your Concept":
            message = "Confirmed · " + target + ". " + message
        message = message.replace("All seven Concept elements are confirmed. Choose Continue to Blueprint.",
                                  "Choose Continue to Blueprint.")
        message = message.strip()
    elif event in COLLECTION_EVENTS:
        message = collection_follow_up(message)
    if event in ("all_at_once", "last", "pending", "recover", "one_pending"):
        message = message.removeprefix("All seven elements are collected and awaiting confirmation. ")
        message = message.removeprefix("All seven elements are collected. ")
    if event == "complete" and message.startswith("All seven Concept elements are confirmed."):
        message = "Choose Continue to Blueprint."
    if event == "one_pending" and "Blueprint is locked until you confirm the remaining 1:" in message:
        message = message.split("\n\n")[-1]
    if event == "new":
        # Preserve the model's first task and remove only a greeting.
        message = re.sub(r"^(?:hello|hi|welcome|greetings)[, ]*(?:coop(?:er)?)?[.!] *", "", message, flags=re.I)
    if message:
        if progress:
            return line + " " + message
        return line + "\n\n" + message
    return line


# ============================================================
# MANUAL TESTS
# ============================================================

if __name__ == "__main__":
    from copy import deepcopy
    from types import SimpleNamespace
    from unittest.mock import patch
    from ..domain.concept import Concept
    from .coauthor_concept_questions import QUESTIONS

    from .coauthor_personalities import activate_tars

    activate_tars(100, TARS.honesty)
    rng = random.Random(12)
    values = dict(count=3, field="World", pending="Genre", missing="Atmosphere", number=2, added=3)
    unique = set()
    for name, pool in POOLS.items():
        bags = {}
        last = ""
        for cycle in range(3):
            seen = set()
            for attempt in range(100):
                line = speak(name, values, bags, {}, rng)
                if line:
                    assert line != last and line not in seen and "{" not in line, (name, cycle, line)
                    seen.add(line)
                    last = line
                if len(seen) == len(pool):
                    break
            assert len(seen) == len(pool), name
        for line in pool:
            unique.add(line.lstrip("*"))
    print("New reactions", len(unique), "categories", len(POOLS))
    assert len(unique) == 1106
    for pools in QUESTIONS.values():
        for lines in pools.values():
            unique.update(lines)
    print("All distinct Concept lines", len(unique))
    assert len(unique) == 1512

    checked = set()
    fields = list(CONCEPT_FIELDS)

    def sample(count, accepted=0):
        concept = Concept("local", "isolated")
        for index, name in enumerate(fields[:count]):
            section = getattr(concept, name)
            section.value = "Test " + name
            section.accepted = index < accepted
        concept.update_status()
        return concept

    def scenario(expected, old, current, action="submit", *, mode="menu", memory=None,
                 step="alert", changes=False, previous=False, paused=False, **state):
        rows = [dict(key="concept.world", previous_full="old", proposed_full="new")]
        previous_rows = []
        if previous:
            previous_rows = rows
        prior = record_snapshot(old, previous_rows, {})
        dialogue = dict(snapshot=prior)
        dialogue.update(memory or {})
        collection = dict(mode=mode, field="world", paused=paused, dialogue=dialogue, dialogue_action=action)
        state.update(step=step)
        session = {}
        active = []
        if changes:
            active = rows
        original = deepcopy(current.__dict__)
        messages = [
            SimpleNamespace(role="user", content="My outline"),
            SimpleNamespace(role="assistant", content="A question?"),
        ]
        refresh_reaction(session, current, active, state, collection, None, messages)
        print("Expected event", expected, "selected", dialogue["event"])
        assert dialogue["event"] == expected, (expected, dialogue)
        if expected:
            assert dialogue["line"]
            checked.add(expected)
        stable = deepcopy(session)
        line = dialogue["line"]
        refresh_reaction(session, current, active, state, collection, None, messages)
        assert session == stable and dialogue["line"] == line
        assert messages[-1].content == "A question?"
        for name in fields:
            assert vars(getattr(current, name)) == vars(original[name])
        refresh_reaction(session, current, active, state, collection, "Failed", messages)
        assert not dialogue.get("line")
        return prior["changes"]

    for event, total, approved in (("new", 0, 0), ("empty", 0, 0), ("partial", 3, 0),
                                   ("pending", 7, 4), ("complete", 7, 7)):
        action = "return"
        if event == "new":
            action = "new"
        scenario(event, sample(0), sample(total, approved), action)
    for event, start, end in (("first", 0, 1), ("next", 2, 3), ("multiple", 1, 4),
                              ("half", 3, 4), ("one_gap", 5, 6), ("last", 6, 7), ("all_at_once", 0, 7)):
        scenario(event, sample(start), sample(end))
    changed = sample(3)
    changed.world.value = "Different"
    scenario("updated", sample(3), changed)
    scenario("recover", sample(1), sample(3), "recover")
    scenario("first_confirm", sample(3), sample(3, 1), "confirm_one")
    scenario("single", sample(5, 1), sample(5, 2), "confirm_one")
    scenario("one_pending", sample(5, 3), sample(5, 4), "confirm_one")
    scenario("batch", sample(7), sample(7, 7), "confirm_all")
    scenario("several", sample(4), sample(4, 2), "confirm", previous=True)
    scenario("refinished", sample(7, 7), sample(7, 7), "confirm", previous=True)
    scenario("revised", sample(4, 1), sample(4, 1), "confirm", previous=True)
    scenario("resolved", sample(4), sample(4, 1), "confirm", previous=True, memory={"had_conflict": True})
    for event in ("unlock", "finished"):
        with patch.object(random, "choice", return_value=event):
            scenario(event, sample(7, 6), sample(7, 7), "confirm_one")
    discarded = scenario("discard", sample(3), sample(3), "discard", previous=True)
    for event, accepted, memory in (("edit_saved", 3, {}), ("edit_draft", 0, {}),
                                    ("repeat", 3, {"edits": {"world": 2}}), ("reopen", 0, {"unfinished": "world"})):
        scenario(event, sample(3), sample(3, accepted), "edit", mode="edit", memory=memory)

    def review_case(event, action="submit", **options):
        scenario(event, sample(3), sample(3), action, changes=True, **options)

    review_case("proposal", warnings=[])
    review_case("revisit", warnings=[], memory={"discarded": discarded})
    review_case("conflict", "return")
    for level, event in (("I", "low"), ("II", "moderate"), ("III", "critical")):
        review_case(event, warnings=[(level, "concept.world", "Reason")])
    review_case("creative", question="Choose?")
    review_case("dependency", "keep", dependency="Needs revision.")
    review_case("automatic", "auto", step="inspect")
    review_case("own", "revise", step="edit")
    review_case("again", "revise", step="edit", memory={"proposal_edits": True})
    review_case("keep", "keep", kept=["concept.world"])
    review_case("undo", "undo")
    review_case("restore", "undo", memory={"undo_dependency": True})
    review_case("ready", "accept_all", step="ready")
    review_case("pause", "home", paused=True)
    review_case("resume", "resume")
    review_case("skipped", "apply", index=1, skipped=[1])
    review_case("defer", "skip", index=2, skipped=[0, 1])
    review_case(None, "full", step="full")
    review_case(None, "skip", index=1, skipped=[0])
    review_case(None, "inspect", step="inspect")
    def context_case(expected, *, action="submit", mode="menu", count=0,
                     step="alert", collected=1, approved=0, prior=None,
                     progress=None, initial=None, previous_question=None, **review_values):
        concept = sample(collected, approved)
        collection = dict(mode=mode, field=fields[0])
        collection.update(initial or {})
        state = dict(step=step, index=0, done=[], skipped=[])
        state.update(review_values)
        rows = [{"key": f"concept.{index}"} for index in range(count)]
        event = contextual_event(concept, rows, state,
                                 collection, action, prior, progress or {},
                                 previous_question=previous_question)
        print("Context", expected, "selected", event)
        assert event == expected
        checked.add(event)

    context_case("clarify_missing", initial={"clarification": ["Detail"],
                                           "delivery_situation": "missing_information"})
    context_case("clarify_options", question="Choose?", clarification=["A", "B"])
    context_case("clarify_intent", question="What did you mean?")
    context_case("clarify_again", question="Still open?", prior="question", previous_question="still open")
    context_case("clarify_intent", question="New topic?", prior="question", previous_question="still open")
    context_case("clarify_structural", question="Choose?", warnings=[("III", "concept.world", "Scope")])
    context_case("auto_choice", question="Choose?", action="auto_choice")
    context_case("record_partial", action="list", mode="list")
    context_case("record_complete", action="list", mode="list", collected=7)
    context_case("record_confirmed", action="confirmed", mode="confirmed", approved=1)
    context_case("record_item_pending", action="navigate", mode="item")
    context_case("record_item_confirmed", action="navigate", mode="item", approved=1)
    confirmed_concept = sample(3, accepted=3)
    confirmed_view = {"mode": "item", "field": "world", "record_reactions": {("item", "world")}}
    event = contextual_event(confirmed_concept, [], {}, confirmed_view, "navigate", None, {})
    print("Confirmed tile reopened with legacy visit history", event)
    assert event == "record_item_confirmed"
    assert contextual_event(confirmed_concept, [], {}, confirmed_view, None, None, {}) is None
    context_case("scope_single", action="inspect", step="inspect", count=1)
    wide_scope = contextual_review(
        [{"key": "concept.genre"}],
        {"step": "inspect", "warnings": [("II", "concept.world", "Check the setting.")]},
        "inspect",
        {},
    )
    print("Scope including advisory", wide_scope)
    assert wide_scope == "scope_many"
    context_case("scope_many", action="inspect", step="inspect", count=3)
    context_case("scope_major", action="inspect", step="inspect", count=5)
    context_case("individual_start", action="review", step="item", count=3)
    context_case("individual_first", action="apply", step="item", count=3, done=[0], index=1)
    context_case("individual_last", action="apply", step="item", count=3, done=[0, 1], index=2)
    context_case("individual_full", action="full", step="full", count=3)
    context_case("individual_deferred", action="skip", step="item", count=3, done=[0], skipped=[1, 2])
    context_case("proposal_revisit", action="review", count=3)
    context_case("auto_verified", action="auto", count=3)
    context_case("auto_partial", action="auto", count=3, dependency="Related issue remains")
    context_case("keep_related", action="keep", count=3, dependency="Original retained")
    context_case("keep_streak", action="keep", count=3, progress={"keep": 2})
    context_case("apply_streak", action="apply", count=4, progress={"apply": 2})
    context_case("return_later", action="return", progress={"after_break": True})
    for feedback in ("proposal_updated", "revision_cleared", "revision_new_conflict"):
        context_case(feedback, count=3, revision_feedback=feedback)
    for result in ("recover_partial", "recover_missing"):
        context_case(result, action="recover", initial={"recovery_outcome": result})
    for event in ("stale_proposal", "ai_failed", "message_failed", "decision_block"):
        fixture = sample(1)
        preferences = {"bags": {}, "tone": {}, "behavior": {}}
        collection = {"error_event": event, "reaction_preferences": preferences}
        refresh_reaction({}, fixture, [], {"step": "alert"}, collection, "Failed", [])
        print("Error reaction", event, collection["dialogue"]["event"])
        assert collection["dialogue"]["event"] == event
        assert collection["dialogue"]["line"]
        assert not preferences["tone"]["last_line"].startswith("*")
        checked.add(event)
    print("Events checked", len(checked))
    assert checked == set(POOLS), set(POOLS) - checked

    welcome = "Welcome back, Coop. What story would you like to tell?"
    opening = [SimpleNamespace(role="assistant", content=welcome)]
    empty_concept = Concept("welcome", "welcome")
    for session, after_break in (({"concept_coauthor_startup_intro_pending": True}, False),
                                 ({}, False), ({}, True)):
        preferences = {"bags": {}, "tone": {}, "behavior": {"after_break": after_break}}
        collection = {"dialogue_action": "return", "reaction_preferences": preferences}
        refresh_reaction(session, empty_concept, [], {"step": "alert"}, collection, None, opening)
        reply = home_message(welcome, collection)
        print("Single welcome", reply)
        assert reply == welcome
        assert preferences["bags"] == {}

    selection = {"dialogue": {"line": "World approved.", "event": "single"}}
    reply = home_message("Confirmed, Coop. I saved World. How will it end?", selection)
    print("Follow-up", reply)
    assert reply == "World approved. How will it end?"
    linked = home_message("Confirmed, Coop. I updated Genre and your Blueprint for review. What now?", selection)
    print("Linked save", linked)
    assert "Genre and your Blueprint for review." in linked and "What now?" in linked
    selection = {"dialogue": {"line": "Another piece in place, COOP.", "event": "next"}}
    for model_reply, expected in (
        ("The main characters have been detailed and captured. Who trusts Ada?",
         "Who trusts Ada?"),
        ("Great progress, Coop. The main conflict has been defined and added. What does Ada risk?",
         "What does Ada risk?"),
        ("The main conflict has been defined and added to Ada's map.",
         "The main conflict has been defined and added to Ada's map."),
        ("I've noted down the story idea. What stands in Mara's way?", "What stands in Mara's way?"),
        ("The world has been noted as a floating library. What is inside?",
         "The world has been noted as a floating library. What is inside?"),
        ("What happens when the evidence is recorded?", "What happens when the evidence is recorded?"),
        ("I've recorded the world and genre. What should the setting feel like?",
         "What should the setting feel like?"),
    ):
        reply = home_message(model_reply, selection)
        print("Collection follow-up", reply)
        assert reply == selection["dialogue"]["line"] + " " + expected
    for event in ("critical", "dependency", "ready", "resolved"):
        for line in POOLS[event]:
            assert not line.startswith("*"), event
    tone = {}
    bags = {}
    for _ in range(500):
        cooldown = tone.get("cooldown", 0)
        line = speak("new", values, bags, tone, rng)
        if cooldown:
            assert tone["cooldown"] < cooldown
    print("Humor cooldown passed")

    from .coauthor_calibration import line_tone
    from .coauthor_personalities import activate_tars

    for humor in (0, 33, 67, 100):
        for honesty in (0, 33, 67, 100):
            activate_tars(humor, honesty)
            bags = {}
            tone = {}
            previous = ""
            for index in range(120):
                reply = speak("moderate", values, bags, tone, rng)
                assert reply and reply != previous
                previous = reply
                used_humor, _ = line_tone(tone["last_line"])
                if humor == 0:
                    assert used_humor == 0
            critical = speak("critical", values, bags, tone, rng)
            print("Tone and warning", humor, honesty, critical)
            assert critical and line_tone(tone["last_line"])[0] == 0

    variants = []
    for line in POOLS["moderate"]:
        if line_tone(line) in ((0, 0), (0, 3), (3, 0), (3, 3)):
            variants.append(line)
    for humor in (0, 100):
        for honesty in (0, 100):
            activate_tars(humor, honesty)
            best = max(variants, key=tone_weight)
            print("Best match at extremes", humor, honesty, best)
            assert line_tone(best) == (humor * 3 / 100, honesty * 3 / 100)
    activate_tars(TARS.humor, TARS.honesty)
