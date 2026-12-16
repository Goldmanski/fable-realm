"""Decision rules for a Concept review session. No rendering, model calls or storage."""


def begin(rows, warnings=()):
    step = "local"
    if len(rows) > 1 or warnings:
        step = "alert"
    return {"step": step, "done": [], "skipped": [], "kept": [], "index": 0, "return": step,
            "count": len(rows), "warnings": warnings}



def single_review(state):
    return state["count"] == 1 and state["step"] == "inspect"



def completes_low_impact_review(state, action):
    if state.get("dependency") or not state["warnings"] or state["warnings"][0][0] != "I":
        return False
    if action in ("accept_all", "remaining"):
        return True
    return (action == "apply" and state["index"] not in state["done"]
            and len(state["done"]) + 1 == state["count"])



def options(state):
    step = state["step"]
    if state.get("question"):
        return ["back", "discard"]
    if state.get("dependency"):
        choices = ["auto"]
        if step == "alert":
            choices.append("inspect")
        elif step == "inspect" and state["count"] > 1:
            choices.append("review")
        elif step == "edit":
            choices = ["back"]
        else:
            choices.append("revise")
            if state["count"] - len(state["done"]) > 1:
                choices.append("skip")
            if step != "full":
                choices.append("full")
        if state.get("undo"):
            choices.append("undo")
        return choices + ["discard"]
    if step == "alert":
        if state.get("warnings"):
            return ["auto", "inspect", "discard"]
        return ["accept_all", "inspect", "revise", "discard"]
    if step == "inspect" and not single_review(state):
        return ["accept_all", "review", "discard"]
    if step == "edit":
        return ["back", "discard"]
    if step == "ready":
        return ["confirm", "inspect", "discard"]

    actions = ["apply", "revise"]
    if state["count"] == 1 and not state["warnings"]:
        actions[0] = "confirm"
    remaining = state["count"] - len(state["done"])
    if remaining > 1:
        actions.append("skip")
    if step == "full":
        actions.append("short")
    else:
        actions.append("full")
    if remaining > 1:
        actions.append("remaining")
    if step == "item":
        actions.append("back")
    if len(state["done"]) == state["count"]:
        return ["confirm", *actions[1:]]
    if state["count"] > 1:
        actions.append("keep")
    actions.append("discard")
    return actions



def advance(state, rows, action):
    """Selections only move through the already reviewed, unsaved batch."""
    step = state["step"]
    if action not in options(state):
        return
    if state.pop("question", None):
        state.pop("clarification", None)
        state.pop("clarification_request", None)
        return
    if action == "full":
        state["full_return"] = step
        state["step"] = "full"
    elif action == "short":
        state["step"] = state.get("full_return", "item")
    elif action in ("accept_all", "remaining"):
        state["skipped"] = []
        state["done"] = list(range(len(rows)))
        state["step"] = "ready"
    elif action == "inspect":
        state["return"] = step
        state["step"] = "inspect"
    elif action == "back":
        state["step"] = {"inspect": state["return"], "item": "inspect", "edit": state.get("edit_return", "item")}[step]
    elif action == "revise":
        state["edit_return"] = step
        state["step"] = "edit"
    elif action in ("apply", "skip", "review"):
        skipped = state.setdefault("skipped", [])
        current = state["index"]
        if action == "review":
            if len(state["done"]) == len(rows):
                state.update(step="item", index=0)
                return
            current = -1
        elif action == "apply":
            if current not in state["done"]:
                state["done"].append(current)
            if current in skipped:
                skipped.remove(current)
        elif current not in state["done"] and current not in skipped:
            skipped.append(current)
        if len(state["done"]) == len(rows):
            state["step"] = "ready"
            return
        queue = [(current + offset) % len(rows) for offset in range(1, len(rows) + 1)]
        pending = [i for i in queue if i not in state["done"]]
        index = next((i for i in pending if i not in skipped), pending[0])
        state.update(step="full" if step == "full" else "item", index=index)



def remember_choices(state, rows):
    choices = {}
    for status in ("done", "skipped"):
        for i in state.get(status, []):
            row = rows[i]
            choices[row["key"]] = (row["previous_full"], row["proposed_full"], status)
    state["carry"] = choices
    state["carry_findings"] = state.get("details", []).copy()



def restore_choices(state, rows, previous):
    for i, row in enumerate(rows):
        choice = previous["carry"].get(row["key"])
        if choice:
            key = row["key"]
            before = [finding for finding in previous.get("carry_findings", []) if finding["section"] == key]
            after = [finding for finding in state.get("details", []) if finding["section"] == key]
            same_text = choice[:2] == (row["previous_full"], row["proposed_full"])
            if same_text and (choice[2] == "skipped" or before == after):
                state[choice[2]].append(i)
            elif choice[2] == "done":
                state.setdefault("needs_revision", []).append(key)
    keys = {row["key"] for row in rows}
    pending_revision = state.setdefault("needs_revision", [])
    resolved = {rows[i]["key"] for i in state["done"]}
    for key in previous.get("needs_revision", []):
        if key in keys and key not in resolved and key not in pending_revision:
            pending_revision.append(key)
    state["kept"] = [key for key in previous.get("kept", []) if key not in keys]



def review_progress(state):
    kept = len(state.get("kept", []))
    resolved = len(state["done"])
    if not state.get("dependency"):
        resolved += kept
    return resolved, state["count"] + kept


def review_status(state, key, index):
    if key in state.get("kept", []):
        if state.get("dependency"):
            return "⊘", "Blocked"
        return "↶", "Original kept"
    if index is None:
        return "◇", "Impact only"
    if index in state["done"]:
        return "✓", "Accepted"
    if key in state.get("needs_revision", []):
        return "↻", "Revision required"
    if index in state.get("skipped", []):
        return "↷", "Skipped"
    return "○", "Pending"


# ============================================================
# MANUAL TESTS
# ============================================================

if __name__ == "__main__":
    rows = [{"key": "concept.genre"}, {"key": "concept.world"}]
    state = begin(rows, [("II", "concept.atmosphere", "Related change.")])
    for action in ("inspect", "accept_all", "inspect", "review"):
        advance(state, rows, action)
    print("Decisions after reopening individual review:", state["done"])
    assert state["step"] == "item" and state["done"] == [0, 1]
    assert "confirm" in options(state)
    warning = review_status(state, "concept.atmosphere", None)
    print("Read-only warning and decision progress:", warning, review_progress(state))
    assert warning[1] == "Impact only" and review_progress(state) == (2, 2)

    state.update(done=[0], index=0, warnings=[("I", "concept.world", "Check the setting.")])
    assert not completes_low_impact_review(state, "apply")
    advance(state, rows, "apply")
    assert state["index"] == 1 and state["done"] == [0]
    assert completes_low_impact_review(state, "apply")
