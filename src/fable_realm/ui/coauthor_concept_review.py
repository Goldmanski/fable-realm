
import re
from base64 import b64encode
from difflib import SequenceMatcher
from html import escape

from ..domain.blueprint_section import BLUEPRINT_SECTIONS, format_value
from ..domain.story_origin import CONCEPT_FIELDS
from ..ai.coauthor_concept_questions import QUESTIONS

# ============================================================
# IMPACT AND PREVIEW
# ============================================================

LEVELS = {"I": "LOW IMPACT", "II": "MODERATE IMPACT", "III": "CRITICAL IMPACT"}
SHIELD_OUTLINE = "M8 1.5 13.5 3.8v3.8c0 3-2 5.4-5.5 6.9-3.5-1.5-5.5-3.9-5.5-6.9V3.8Z"
IMPACT_ICONS = {
    "I": ("#8ed0a4", SHIELD_OUTLINE + " M5.5 8l1.6 1.6 3.4-3.4"),
    "II": ("#efcf76", "M8 2 14.5 13.5h-13Z M8 6.5v3 M8 11.5h.01"),
    "III": ("#ff7474", SHIELD_OUTLINE + " M8 5v4 M8 11h.01"),
}


def icon(level, terminal=False):
    color, path = IMPACT_ICONS[level]
    css = "coop-impact-icon"
    if terminal:
        color = "#59b96d"
        css = "coop-terminal-icon"
    # Streamlit sanitizes inline SVG in st.html. A static image keeps the shapes visible.
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" width="14" height="14" viewBox="0 0 16 16" '
        f'fill="none" stroke="{color}" stroke-width="1.4" '
        f'stroke-linecap="round" stroke-linejoin="round"><path d="{path}"/></svg>'
    )
    image = b64encode(svg.encode("utf-8")).decode("ascii")
    return (
        f'<img class="{css}" alt="" width="14" height="14" '
        f'style="vertical-align:-2px" src="data:image/svg+xml;base64,{image}">'
    )


def preview_changes(previous, proposed, genre=False):
    """Compare complete entries or sentences so context stays with the edit."""
    versions = []
    boundary = r"\n+|(?<=[.!?])\s+"
    if genre:
        boundary += r"|[,;]\s*"
    for text in (previous, proposed):
        entries = []
        for entry in re.split(boundary, text):
            if entry.strip():
                entries.append(entry.strip())
        versions.append(entries)

    old, new = versions
    changes = []
    matcher = SequenceMatcher(None, old, new, autojunk=False)
    for tag, start, end, left, right in matcher.get_opcodes():
        if tag == "equal":
            continue
        before = "\n".join(old[start:end])
        after = "\n".join(new[left:right])
        changes.append((before, after))

    # Keep both versions accessible for a formatting-only change.
    return changes or [(previous, proposed)]


def preview_lines(changes):
    """Group excerpts by version and mark gaps between changed passages."""
    before = []
    after = []
    for previous, proposed in changes:
        if previous:
            before.append(escape(previous).replace("\n", "<br>"))
        if proposed:
            after.append(escape(proposed).replace("\n", "<br>"))
    gap = "<br>…<br>"
    if not before:
        return ["PROPOSED ADDITION", gap.join(after)]
    if not after:
        return ["PROPOSED REMOVAL", gap.join(before)]
    return ["CURRENT", gap.join(before), "", "PROPOSED", gap.join(after)]


def narrative(html, kind="new"):
    """Mark escaped story text separately from terminal labels and controls."""
    return f'<span data-tars-copy="{kind}">{html}</span>'


def comparison_lines(changes):
    lines = preview_lines(changes)
    lines[1] = narrative(lines[1], "new" if lines[0] == "PROPOSED ADDITION" else "saved")
    if len(lines) == 5:
        lines[4] = narrative(lines[4])
    return lines


def review_title(key):
    area, field = key.split(".")
    if area == "blueprint":
        number = list(BLUEPRINT_SECTIONS).index(field) + 1
        return f"{number:02} {BLUEPRINT_SECTIONS[field].upper()} · BLUEPRINT"
    return section_title(field)


def warning_text(state, warning, detailed=True):
    level, key, reason = warning
    label = ""
    for item in state.get("details", []):
        if item.get("section") == key and item.get("level") == level and reason.startswith(item["reason"].strip()):
            label = (item.get("dimension") or "").upper()
            question = (item.get("open_question") or "").strip()
            if question and reason.endswith(question):
                reason = reason[:-len(question)].rstrip() + "\n> " + question
            break
    if level == "III":
        # The fixed heading already supplies the model's standard opening.
        reason = reason.removeprefix(STRUCTURAL_NOTICE).strip()
    text = escape(reason).replace("\n", "<br>")
    text = narrative(text)
    if not detailed:
        return text
    title = f'{icon(level, terminal=True)} [{level}] {escape(label)}'
    return f'<span class="coop-warning"><b>{title}</b> {text}</span>'


def meter(state):
    kept = len(state.get("kept", []))
    total = state["count"] + kept
    done = len(state["done"]) + kept
    blocks = "█" * (20 * done // total)
    return (f'<span class="coop-meter" role="progressbar" aria-label="Resolved elements" '
            f'aria-valuenow="{done}" aria-valuemax="{total}">'
            f'{done:02} / {total:02} RESOLVED <span aria-hidden="true">[{blocks}{"░" * (20 - len(blocks))}]</span></span>')


REQUESTED_CHANGE = "REQUESTED CHANGE"
PROPOSED_ADJUSTMENT = "PROPOSED ADJUSTMENT"
POTENTIAL_IMPACT = "POTENTIAL IMPACT"


def change_groups(rows, warnings):
    groups = {REQUESTED_CHANGE: [], PROPOSED_ADJUSTMENT: [], POTENTIAL_IMPACT: []}
    changed = set()
    for row in rows:
        groups[row.get("role", REQUESTED_CHANGE)].append(row["key"])
        changed.add(row["key"])
    for _, key, _ in warnings:
        if key not in changed:
            groups[POTENTIAL_IMPACT].append(key)
            changed.add(key)
    return groups


def group_heading(role, count):
    unit = "ELEMENT"
    if count != 1:
        unit = "ELEMENTS"
    return f'<span class="coop-entry coop-role"><b>{role}</b><span>{count:02} {unit}</span></span>'


def review_scope(rows, warnings):
    groups = change_groups(rows, warnings)
    labels = {
        REQUESTED_CHANGE: ("requested change", "requested changes"),
        PROPOSED_ADJUSTMENT: ("proposed adjustment", "proposed adjustments"),
        POTENTIAL_IMPACT: ("potential impact", "potential impacts"),
    }
    counts = []
    for role, keys in groups.items():
        if keys:
            singular, plural = labels[role]
            label = plural
            if len(keys) == 1:
                label = singular
            counts.append(f"{len(keys)} {label}")
    return " · ".join(counts)


def affected_lines(rows, state, *, show_comparison=True, show_decisions=True):
    entries = {row["key"]: [] for row in rows}
    statuses = {}
    for warning in state["warnings"]:
        level, key, _ = warning
        entries.setdefault(key, []).append(warning_text(state, warning))
        statuses.setdefault(key, "THREAT LEVEL " + level)

    for i, row in enumerate(rows):
        key = row["key"]
        if show_decisions and i in state["done"]:
            statuses[key] = "RESOLVED"
        elif show_decisions and i in state.get("skipped", []):
            statuses[key] = "SKIPPED"
        if not show_comparison:
            continue
        changes = row["changes"]
        if len(rows) == 1:
            comparison = comparison_lines(changes)
            for index in (0, 3):
                if index < len(comparison) and comparison[index]:
                    comparison[index] = f'<b class="coop-preview">{comparison[index]}</b>'
            entries[key].extend(comparison)
            continue
        before, after = changes[0]
        label = "PROPOSED TEXT"
        if len(changes) > 1:
            label += f" · {len(changes)} PASSAGES"
        elif not before:
            label = "PROPOSED ADDITION"
        elif not after:
            label = "PROPOSED REMOVAL"
        excerpt = " ".join((after or before).split())
        if len(excerpt) > 160:
            excerpt = excerpt[:157].rsplit(" ", 1)[0] + "…"
        entries[key].extend([f'<b class="coop-preview">{label}</b>', narrative(escape(excerpt), "new" if after else "saved")])

    lines = []
    for role, keys in change_groups(rows, state["warnings"]).items():
        if keys:
            lines.append(group_heading(role, len(keys)))
        for key in keys:
            status = statuses.get(key, "")
            title = escape(review_title(key))
            lines.append(f'<span class="coop-entry"><b>{title}</b><span>{status}</span></span>')
            lines.extend(entries[key])
    for key in state.get("kept", []):
        lines.append("ORIGINAL KEPT · " + escape(review_title(key)))
    return lines


def affected(pending):
    rows = {}
    for name in CONCEPT_FIELDS:
        if name in pending:
            change = pending[name]
            rows["concept." + name] = (name.replace("_", " ").title(),
                                       change.get("previous") or "", change["value"])
    plan = pending.get("blueprint", {})
    for name, value in plan.get("changes", {}).items():
        previous = format_value(plan.get("previous", {}).get(name))
        rows["blueprint." + name] = (BLUEPRINT_SECTIONS[name], previous, format_value(value))

    sections = []
    adjustments = pending.get("_adjustments", [])
    for key, (label, old, new) in rows.items():
        area, field = key.split(".")
        fields = CONCEPT_FIELDS
        if area == "blueprint":
            fields = BLUEPRINT_SECTIONS
        role = REQUESTED_CHANGE
        if area == "blueprint" or key in adjustments:
            role = PROPOSED_ADJUSTMENT
        number = list(fields).index(field) + 1
        sections.append({
            "key": key, "label": label, "number": number, "role": role,
            "changes": preview_changes(old, new, genre=key.endswith(".genre")),
            "previous_full": old, "proposed_full": new,
        })
    return sections


# ============================================================
# REVIEW NAVIGATION
# ============================================================

LABELS = {
    "inspect": "Inspect affected elements", "auto": "Resolve automatically",
    "discard": "Keep original version", "review": "Review individually",
    "accept_all": "Accept all suggestions", "remaining": "Accept all remaining suggestions",
    "back": "Back", "apply": "Accept suggestion", "revise": "Provide my own revision",
    "undo": "Undo my decision", "keep": "Keep original for this element",
    "skip": "Skip & review next", "confirm": "Confirm changes", "full": "View full section", "short": "Back to summary",
}


def findings(pending):
    """Keep warnings separate from the replacements the author can apply."""
    result = []
    for item in pending.get("_impact", []):
        area, _, field = item.get("section", "").partition(".")
        reason = item.get("reason", "").strip()
        level = item.get("level")
        if not reason or level not in LEVELS:
            continue
        if not ((area == "concept" and field in CONCEPT_FIELDS) or
                (area == "blueprint" and field in BLUEPRINT_SECTIONS)):
            continue
        question = (item.get("open_question") or "").strip()
        if question and question not in reason:
            reason += " " + question
        result.append((level, item["section"], reason))
    return sorted(result, key=lambda finding: finding[0], reverse=True)


def begin(rows, warnings=()):
    step = "local"
    if len(rows) > 1 or warnings:
        step = "alert"
    return {"step": step, "done": [], "skipped": [], "kept": [], "index": 0, "return": step,
            "count": len(rows), "warnings": warnings}


def breadcrumbs(rows, state, collection, *, has_record=True):
    path = [("TARS HOME", "home")]
    mode = collection.get("mode", "menu")
    field = collection.get("field")
    if rows and not state.get("paused"):
        field = state.get("origin_field")
        if field in CONCEPT_FIELDS:
            if has_record:
                path.append(("STORY RECORD", "record"))
            path.append((section_title(field), "element"))
        path.append(("CHANGE REVIEW", "review"))
        step = state["step"]
        if state.get("question"):
            path.append(("CREATIVE DECISION", None))
        elif step in ("item", "full", "edit") and not (
            step == "edit" and state.get("edit_return") == "alert"
        ):
            row = rows[state["index"]]
            parent = state.get({"full": "full_return", "edit": "edit_return"}.get(step))
            if parent == "full":
                parent = state["full_return"]
            if parent != "local":
                path.append(("AFFECTED ELEMENTS", "affected"))
                if len(rows) > 1:
                    path.append(("REVIEW · " + review_title(row["key"]), "review-item"))
            if step == "full":
                path.append(("FULL SECTION", None))
            elif step == "edit" and state.get("edit_return") == "full":
                path.append(("FULL SECTION", "full"))
            if step == "edit":
                path.append(("REVISE ELEMENT", None))
        else:
            label = {"inspect": "AFFECTED ELEMENTS", "ready": "CONFIRM CHANGES",
                     "edit": "REVISE PROPOSAL"}.get(step)
            if label:
                path.append((label, None))
    elif mode != "menu":
        record_mode = mode
        if mode in ("item", "edit"):
            record_mode = collection.get("record_mode", "list")
        label = "CONFIRMED ELEMENTS" if record_mode == "confirmed" else "STORY RECORD"
        if has_record:
            path.append((label, "record"))
        if mode in ("item", "edit") and field in CONCEPT_FIELDS:
            path.append((section_title(field), "element"))
        if mode == "edit":
            path.append(("REVISE ELEMENT", None))
    elif collection.get("clarification"):
        path.append(("CREATIVE DECISION", None))
    return path


def section_title(field):
    number = list(CONCEPT_FIELDS).index(field) + 1
    return f"{number:02} {field.replace('_', ' ').upper()}"


def single_review(state):
    return state["count"] == 1 and state["step"] == "inspect"


def completes_low_impact_review(state, action):
    if state.get("dependency") or not state["warnings"] or state["warnings"][0][0] != "I":
        return False
    if action in ("accept_all", "remaining"):
        return True
    return action == "apply" and len(state["done"]) + 1 == state["count"]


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
    if state["count"] > 1:
        actions.append("keep")
    actions.append("discard")
    return actions


def footer_options(state):
    # Navigation belongs to the BIOS tabs. Number only the visible decisions.
    actions = [action for action in options(state) if action not in ("back", "short")]
    if state.get("question"):
        return actions
    step = state["step"]
    if state.get("undo") and "undo" not in actions and step in ("inspect", "ready"):
        actions.insert(-1, "undo")
    if "keep" in actions and "remaining" in actions:
        actions.remove("keep")
        actions.insert(actions.index("remaining"), "keep")
    return actions


def action_label(action, state):
    if action == "discard" and (state["count"] > 1 or state.get("kept")):
        return "Discard all changes"
    if action == "accept_all" and state["done"]:
        return LABELS["remaining"]
    short = {"apply": "Accept", "revise": "Revise", "full": "Full section",
             "remaining": "Accept rest", "keep": "Keep original"}
    return short.get(action, LABELS[action])


def command(message, state):
    text = message.strip().casefold()
    for number, action in enumerate(footer_options(state), 1):
        if text in (str(number), f"{number:02}", action_label(action, state).casefold(), LABELS[action].casefold()):
            return action
    return None


def natural_command(message, state):
    """Match complete requests. Quoted and conditional language stays conversational."""
    text = " ".join(message.strip().casefold().replace("’", "'").rstrip(".!").split())
    available = options(state)
    if "keep" in available and text in {
        "keep original", "keep the original", "keep the original version",
        "keep original version", "leave it as it was", "zachowaj oryginał",
        "zachowaj oryginalną wersję",
    }:
        return "clarify_keep"

    requests = {
        "confirm": ("accept all suggestions", "accept all changes", "apply the proposal"),
        "keep": ("keep this element unchanged", "keep original for this element",
                 "leave this element unchanged", "zachowaj ten element"),
        "discard": ("discard all changes", "leave it as it was", "keep the original version",
                    "keep original", "keep the original", "odrzuć wszystkie zmiany",
                    "zachowaj oryginał", "zachowaj oryginalną wersję"),
        "remaining": ("accept everything else", "accept all remaining suggestions"),
        "accept_all": ("accept all suggestions", "accept all changes"),
        "revise": ("i'd rather write my own version", "i want to write my own version"),
        "skip": ("let's deal with this one later", "skip this for now"),
        "inspect": ("show me what would change", "show me the affected elements"),
        "auto": ("resolve this automatically", "fix it automatically"),
    }
    for action, variants in requests.items():
        if action in available and text in variants:
            return action
    return None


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
                state["done"] = []
            current = -1
        elif action == "apply":
            if current not in state["done"]:
                state["done"].append(current)
            if current in skipped:
                skipped.remove(current)
        elif current not in skipped:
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


def restore_choices(state, rows, previous):
    for i, row in enumerate(rows):
        choice = previous["carry"].get(row["key"])
        if choice and choice[:2] == (row["previous_full"], row["proposed_full"]):
            state[choice[2]].append(i)
    keys = {row["key"] for row in rows}
    state["kept"] = [key for key in previous.get("kept", []) if key not in keys]


def context(state, rows):
    step = state["step"]
    # Full text offers the same approval scope as its summary.
    if step == "full":
        step = state.get("full_return", "item")
    if step == "inspect" and len(rows) == 1:
        step = "item"
    focus = ""
    if step in ("item", "edit"):
        focus = " Focused section " + rows[state["index"]]["key"]
    if state.get("question"):
        step = "clarify"
    elif step == "local" or "confirm" in options(state):
        step = "ready"
        focus = ""
    elif step == "item" and completes_low_impact_review(state, "apply"):
        return "ready. Last low-impact suggestion. " + focus
    return step + focus + ". Available actions " + ", ".join(footer_options(state))


# ============================================================
# TERMINAL DISPLAY
# ============================================================

STRUCTURAL_NOTICE = "This structural change has not been saved."


def review_heading(heading, warnings):
    # Keep save state visible while the details scroll or TARS changes its reply.
    for level, _, _ in warnings:
        if level == "III":
            return heading + '<div class="coop-save-state">' + STRUCTURAL_NOTICE + "</div>"
    return heading


def panel(state, rows, *, reaction=""):
    step = state["step"]
    warnings = state.get("warnings", [])
    lines = []
    if step == "inspect" and not state.get("question"):
        lines.extend([f"<b>{review_scope(rows, warnings)}</b>", ""])
    if reaction and step not in ("edit", "ready"):
        lines.extend([narrative(escape(reaction)), ""])
    reply = state.get("review_reply")
    if reply:
        lines.extend([narrative(escape(reply)), ""])
    if state.get("question"):
        heading = "<b>CREATIVE DECISION</b>"
        lines.append(narrative(escape(state["question"])))
    elif state.get("dependency") and step == "alert":
        heading = f'<b>{icon("II", terminal=True)} DEPENDENCY DETECTED</b>'
        lines.append("<b>" + escape(review_title(state["kept"][-1])) + " · ORIGINAL KEPT</b>")
        if not reaction:
            lines.append(narrative("Related elements need revision before approval."))
        lines.extend(["", narrative(escape(state["dependency"]))])
    elif step in ("alert", "local"):
        heading = "<b>PROPOSED CHANGES</b>"
        if warnings:
            level, _, _ = warnings[0]
            heading = f"<b>{icon(level, terminal=True)} THREAT LEVEL {level} · {LEVELS[level]}</b>"
            warning_label = "WARNING" if len(warnings) == 1 else "WARNINGS"
            heading += f"<br>{len(warnings):02} {warning_label} DETECTED"
        if step == "alert":
            lines.extend(affected_lines(rows, state, show_comparison=False))
        else:
            row = rows[0]
            title = escape(review_title(row["key"])).replace(" ", "&nbsp;", 1)
            if not warnings:
                heading = f"<b>{row.get('role', REQUESTED_CHANGE)} · {title}</b>"
            for warning in warnings:
                lines.extend([f"<b>{escape(review_title(warning[1]))}</b>", warning_text(state, warning)])
            lines.extend(comparison_lines(row["changes"]))
    elif step == "inspect":
        heading = "<b>AFFECTED ELEMENTS</b>"
        if state.get("resolution"):
            lines.extend(["<b>REVISED PROPOSAL · AWAITING APPROVAL</b>", ""])
            if not warnings and not (reaction and state["resolution"].startswith("Previous proposal restored.")):
                lines.extend([narrative(escape(state["resolution"])), ""])
        lines.extend(affected_lines(rows, state))
    elif step == "edit" and state.get("edit_return") == "alert":
        heading = "<b>REVISE PROPOSAL</b>"
        lines.extend(affected_lines(rows, state, show_comparison=False))
        lines.append(narrative(escape(reaction) or "COOP, describe what you want to change in this proposal. I’ll recheck the related sections."))
    elif step in ("item", "edit", "full"):
        row = rows[state["index"]]
        mode = {"item": "NOW REVIEWING", "edit": "NOW REVISING", "full": "FULL SECTION"}[step]
        heading = f'<b>{mode} · {escape(review_title(row["key"]))}</b>'
        heading += f"<br>{row.get('role', REQUESTED_CHANGE)}"
        for warning in warnings:
            if warning[1] == row["key"] or len(rows) == 1:
                if warning[1] != row["key"]:
                    lines.append(f"<b>{POTENTIAL_IMPACT} · {escape(review_title(warning[1]))}</b>")
                lines.append(warning_text(state, warning))
        changes = row["changes"]
        if step == "full" or (step == "edit" and state.get("edit_return") == "full"):
            changes = [(row["previous_full"], row["proposed_full"])]
        comparison = comparison_lines(changes)
        if step == "edit":
            comparison[0] = f'<b class="coop-revision-label">{comparison[0]}</b>'
            if len(comparison) == 5:
                # The label margin replaces the empty line between versions.
                comparison[2:4] = ['<b class="coop-revision-label">TARS PROPOSAL</b>']
        lines.extend(comparison)
        if step == "edit":
            lines.append("")
            lines.append(narrative(escape(reaction) or "COOP, describe your revision below. I’ll recheck the related sections."))
    else:
        heading = "<b>CONFIRM CHANGES</b>"
        if warnings and warnings[0][0] == "III":
            heading = f"<b>{icon('III', terminal=True)} LEVEL III · CONFIRM STRUCTURAL CHANGES</b>"
        lines.append("<b>SECTIONS TO SAVE</b>")
        # Impact-only findings stay outside the list of sections that will be written.
        groups = change_groups(rows, warnings)
        for role in (REQUESTED_CHANGE, PROPOSED_ADJUSTMENT):
            keys = groups[role]
            if keys:
                lines.append(group_heading(role, len(keys)))
                for key in keys:
                    lines.append(escape(review_title(key)))
        if warnings:
            lines.extend(["", "<b>IMPACT TO REVIEW</b>"])
            for warning in warnings:
                role = ""
                if warning[1] in groups[POTENTIAL_IMPACT]:
                    role = POTENTIAL_IMPACT + " · "
                lines.extend([role + escape(review_title(warning[1])), warning_text(state, warning), ""])
        for key in state.get("kept", []):
            lines.append("ORIGINAL KEPT · " + escape(review_title(key)))
        prompt = "Nothing saved yet, COOP. Apply this version?"
        if warnings and warnings[0][0] == "III":
            prompt = "COOP, confirm these structural changes to save them."
        lines.append(narrative(escape(reaction) or prompt))

    if state.get("dependency") and step != "alert" and not state.get("question"):
        lines[:0] = ["<b>DEPENDENCY DETECTED · ORIGINAL KEPT</b>", narrative(escape(state["dependency"])), ""]
    if step in ("inspect", "item", "full", "edit", "ready") and (len(rows) > 1 or state.get("kept")):
        heading = f'<div class="coop-summary">{heading}{meter(state)}</div>'
    buttons = []
    for number, action in enumerate(footer_options(state), 1):
        group = ' class="coop-batch"' if action in ("remaining", "discard") and state["count"] > 1 and step in ("item", "full") else ""
        buttons.append(f'<button type="button"{group} data-coop="{number}">[{number:02}] {escape(action_label(action, state))}</button>')
    if state.get("question"):
        for number, label in enumerate(state.get("clarification", []), len(buttons) + 1):
            buttons.append(f'<button type="button" data-coop="{number}">[{number:02}] {escape(label)}</button>')
    heading = review_heading(heading, warnings)
    return _decision_panel(heading, "<br>".join(lines), buttons, "Review actions", step == "edit")


def _decision_panel(header, content, buttons, actions_label, editing=False):
    prompt = "Awaiting decision"
    if editing:
        prompt = "Awaiting revision"
    footer = ""
    if buttons:
        footer = (
            '<div class="coop-decision-footer"><nav aria-label="' + actions_label +
            '">' + "".join(buttons) + '</nav></div>'
        )
    return (
        '<div class="coop-review coop-decision"><div class="fable-tars-status">' +
        header + '</div><div class="coop-decision-content" tabindex="0" '
        'role="region" aria-label="Review details">' + content +
        '<div class="coop-prompt">&gt; ' + prompt + ' '
        '<span class="coop-cursor" aria-hidden="true"></span></div></div>' +
        footer + '</div>'
    )


# ============================================================
# COLLECTED CONCEPT SECTIONS
# ============================================================

def pending_collection_fields(concept):
    pending = []
    for name in CONCEPT_FIELDS:
        section = getattr(concept, name)
        if section.value and section.value.strip() and not section.accepted:
            pending.append(name)
    return pending


def collection_choices(concept, state):
    if state.get("clarification"):
        return [(f"clarify:{index}", choice)
                for index, choice in enumerate(state["clarification"])]
    mode = state.get("mode", "menu")
    choices = []
    paused = state.get("paused")
    if mode == "menu":
        if paused:
            choices.append(("resume", "Resume change review"))
        if state.get("recover"):
            choices.append(("recover", "Recover missing drafts from last message"))
        collected = False
        confirmed = False
        all_collected = True
        for name in CONCEPT_FIELDS:
            section = getattr(concept, name)
            if section.value and section.value.strip():
                collected = True
                if section.accepted:
                    confirmed = True
            else:
                all_collected = False
        if collected:
            choices.append(("list", "Review collected elements"))
        if confirmed and pending_collection_fields(concept):
            choices.append(("confirmed", "Review confirmed elements"))
        if not paused and all_collected and pending_collection_fields(concept):
            choices.append(("confirm_all", "Confirm all pending elements"))
    elif mode in ("list", "confirmed"):
        for name in CONCEPT_FIELDS:
            section = getattr(concept, name)
            if section.value and section.value.strip():
                if mode != "confirmed" or section.accepted:
                    choices.append(("section:" + name, name.replace("_", " ").title()))
        if not paused and mode == "list" and pending_collection_fields(concept):
            choices.append(("confirm_all", "Confirm all pending elements"))
    elif mode == "item":
        section = getattr(concept, state["field"])
        if paused:
            return [("resume", "Resume change review")]
        if not (section.value or "").strip():
            return []
        if not section.accepted:
            choices.append(("confirm_one", "Confirm this element"))
        choices.append(("edit", "Change this element"))
    return choices


def story_record_status(concept):
    collected = sum(
        1 for name in CONCEPT_FIELDS
        if (getattr(concept, name).value or "").strip()
    )
    awaiting = len(pending_collection_fields(concept))
    return f"◈ STORY RECORD · {collected:02} / {len(CONCEPT_FIELDS):02} COLLECTED · {awaiting:02} AWAITING REVIEW"


STORY_RECORD_LABELS = "|".join(name.replace("_", " ") for name in CONCEPT_FIELDS)
STORY_RECORD_ENTRY = re.compile(
    rf"^[ \t]*(\d+)\.[ \t]+(?:\*\*)?({STORY_RECORD_LABELS})(?:\*\*)?[ \t]*:(?:\*\*)?[ \t]*",
    re.IGNORECASE | re.MULTILINE,
)


def story_record_entries(message):
    """Recognize a numbered recap of Concept fields."""
    entries = list(STORY_RECORD_ENTRY.finditer(message))
    if len(entries) < 2:
        return []
    for number, entry in enumerate(entries, start=1):
        if int(entry.group(1)) != number:
            return []
    return entries


def story_record_recap(message, entries):
    intro = message[:entries[0].start()].strip()
    if not intro:
        intro = "Here’s what we’ve gathered so far."
    items = []
    for index, entry in enumerate(entries):
        end = len(message)
        if index + 1 < len(entries):
            end = entries[index + 1].start()
        name = escape(entry.group(2).title())
        text = escape(message[entry.end():end].strip()).replace("\n", "<br>")
        items.append(f"<li><strong>{name}</strong> · {text}</li>")
    return escape(intro).replace("\n", "<br>") + '<ol>' + "".join(items) + "</ol>"


def split_terminal_reply(message):
    # Fold long explanations only at paragraph boundaries. Keep the full text available.
    if len(message) <= 460:
        return message, ""
    paragraphs = message.split("\n\n")
    for index in range(1, len(paragraphs)):
        summary = "\n\n".join(paragraphs[:index]).strip()
        if 35 <= len(summary) <= 310:
            return summary, "\n\n".join(paragraphs[index:]).strip()
    return message, ""


def collection_panel(concept, state, message, *, typing_id=None, show_reaction=True):
    mode = state.get("mode", "menu")
    reaction = ""
    if show_reaction:
        reaction = state.get("dialogue", {}).get("line")
    lines = []
    if mode == "menu":
        if state.get("paused"):
            titles = []
            for row in affected(concept.pending_changes):
                titles.append(review_title(row["key"]))
            message = "Review paused · " + ", ".join(titles)
            message += "\n\n" + (reaction or "Choose Resume change review to continue. Your proposed changes are still pending.")
        heading = story_record_status(concept)
        if state.get("clarification"):
            heading = "<b>CREATIVE DECISION</b>"
            if state.get("clarification_structural") and not state.get("paused"):
                heading = review_heading(heading, (("III", "", ""),))
                message = message.replace(STRUCTURAL_NOTICE, "", 1).strip()
        entries = story_record_entries(message)
        if entries and not state.get("paused") and not state.get("clarification"):
            lines.append(narrative(story_record_recap(message, entries), "saved"))
        else:
            summary, details = split_terminal_reply(message)
            response = escape(summary).replace("\n", "<br>")
            if typing_id and response:
                target_id = escape(typing_id)
                response = (
                    f'<div id="{target_id}" class="coop-collection-response fable-coauthor-animated" '
                    f'data-message-id="{target_id}" data-typewriter="true">{response}</div>'
                )
            if typing_id:
                lines.append(response)
            elif state.get("paused") or state.get("clarification"):
                lines.append(narrative(response, "saved"))
            else:
                lines.append(f'<span data-tars-copy="saved" data-tars-home-reply>{response}</span>')
            if details:
                lines.append('<details><summary>More detail</summary>' +
                             narrative(escape(details).replace("\n", "<br>"), "saved") + '</details>')
    elif mode in ("list", "confirmed"):
        title = "CONFIRMED ELEMENTS" if mode == "confirmed" else "STORY RECORD"
        heading = f"<b>◈ {title}</b>"
        if reaction:
            lines.extend([narrative(escape(reaction)), ""])
        for name in CONCEPT_FIELDS:
            section = getattr(concept, name)
            if section.value and section.value.strip():
                if mode != "confirmed" or section.accepted:
                    status = "AWAITING CONFIRMATION"
                    if section.accepted:
                        status = "CONFIRMED"
                    text = escape(name.replace("_", " ").title() + " · " + status)
                    lines.append(narrative(text, "saved"))
    else:
        name = state["field"]
        section = getattr(concept, name)
        number = list(CONCEPT_FIELDS).index(name) + 1
        label = escape(name.replace("_", " ").upper())
        heading = f"<b>{number:02}&nbsp;{label}</b>"
        if mode == "edit":
            heading = f"<b>REVISE · {number:02}&nbsp;{label}</b>"
        status = "AWAITING CONFIRMATION"
        if not (section.value or "").strip():
            heading += "<br>STATUS · NOT STARTED"
            if state.get("paused"):
                lines.append(narrative("Finish the pending review before adding this element."))
            else:
                question = QUESTIONS[name]["general"][0]
                if state.get("opening_field") == name and state.get("opening_question"):
                    question = state["opening_question"]
                lines.append(narrative(escape(question)))
        elif section.accepted:
            status = "CONFIRMED"
        if (section.value or "").strip():
            heading += f"<br>STATUS · {status}"
            lines.append(narrative(escape(section.value).replace("\n", "<br>"), "saved"))
        if reaction and mode == "item" and (section.value or "").strip():
            lines.append(narrative("<br>" + escape(reaction)))
        if mode == "edit":
            lines.append(narrative("<br>" + escape(reaction or "COOP, describe what you want to change.")))
    buttons = []
    for number, (_, label) in enumerate(collection_choices(concept, state), 1):
        buttons.append(f'<button type="button" data-coop="{number}">[{number:02}] {escape(label)}</button>')
    if state.get("paused"):
        heading = review_heading(heading, findings(concept.pending_changes))
    return _decision_panel(heading, "<br>".join(lines), buttons, "Story record actions", mode == "edit")


# ============================================================
# MANUAL TESTS
# ============================================================

# Check the conversation remains at the top and the choices at the bottom at two window sizes.
# While a new reply is typing, check that only its cursor blinks. After the
# last character, check that the only cursor sits next to Awaiting decision.
# Open a long full comparison and scroll its text. Verify the header and
# numbered actions stay in place and the review tab returns to the summary.

if __name__ == "__main__":
    from ..domain.concept import Concept
    collected = Concept("test", "project")
    collected.world.value = "A quiet city."
    choices = collection_choices(collected, {"mode": "menu"})
    print("Collected menu:", choices)
    assert ("list", "Review collected elements") in choices
    bulk_choice = ("confirm_all", "Confirm all pending elements")
    assert bulk_choice not in choices
    recap = "Here's what we've gathered so far:\n\n1. **Story Idea**: <city>\n\n2. **World**: " + ("Shifting streets. " * 35)
    screen = collection_panel(collected, {"mode": "menu"}, recap, typing_id="recap")
    print("Story Record recap renders inline", screen.count("<li>"))
    assert screen.count("<li>") == 2 and "More detail" not in screen
    assert "<strong>Story Idea</strong>" in screen and "&lt;city&gt;" in screen
    assert "Review collected elements" in screen and "data-typewriter" not in screen
    explanation = "This is the short verdict on the author's question.\n\n" + ("Long explanation. " * 35)
    screen = collection_panel(collected, {"mode": "menu"}, explanation)
    print("Long discussion still expandable", "More detail" in screen)
    assert "More detail" in screen
    collected.genre.value = "Mystery"
    collected.genre.accepted = True
    collected.story_idea.value = "   "
    choices = collection_choices(collected, {"mode": "list"})
    pending = pending_collection_fields(collected)
    record = collection_panel(collected, {"mode": "list"}, "")
    print("Story Record rows use the text reveal", record.count('data-tars-copy="saved"'))
    assert '<span data-tars-copy="saved">Genre · CONFIRMED</span>' in record
    assert '<span data-tars-copy="saved">World · AWAITING CONFIRMATION</span>' in record
    print("Story Record with pending elements:", choices, pending)
    assert choices[-1] == bulk_choice
    assert pending == ["world"]
    preview = collection_panel(collected, {"mode": "item", "field": "world"}, "")
    assert "03&nbsp;WORLD" in preview
    print("Pending section status:", "STATUS · AWAITING CONFIRMATION" in preview)
    assert "STATUS · AWAITING CONFIRMATION" in preview
    collected.world.accepted = True
    preview = collection_panel(collected, {"mode": "item", "field": "world"}, "")
    print("Confirmed section status:", "STATUS · CONFIRMED" in preview)
    assert "STATUS · CONFIRMED" in preview
    edit_preview = collection_panel(collected, {"mode": "edit", "field": "world"}, "")
    print("Edit actions footer visible:", "Story record actions" in edit_preview)
    assert "Story record actions" not in edit_preview
    choices = collection_choices(collected, {"mode": "list"})
    assert bulk_choice not in choices
    choices = collection_choices(collected, {"mode": "confirmed"})
    print("Confirmed menu:", choices)
    assert ("section:world", "World") in choices

    sample = {"world": {"value": "<city>"}, "story_idea": {"value": "A lost city"}}
    rows = affected(sample)
    state = begin(rows)
    print("Linked proposal", state)
    assert state["step"] == "alert"
    for choice in ("02", "2", "3", "1", "1"):
        advance(state, rows, command(choice, state))
        print("Review progress", state)
    assert state["step"] == "ready" and len(state["done"]) == 2
    advance(state, rows, "inspect")
    preview = panel(state, rows)
    print("Escaped preview", preview)
    assert "&lt;city&gt;" in preview and "<city>" not in preview
    assert "AFFECTED ELEMENTS" in preview and "# =====" not in preview
    genre_change = {"genre": {"previous": "Mystery", "value": "Horror"}}
    preview = panel(state, affected(genre_change))
    print("Single Concept change:", preview)
    assert "AFFECTED ELEMENTS" in preview and "02 GENRE" in preview and "Horror" in preview
    assert "Revise →" not in preview
    scoped = {
        **genre_change,
        "atmosphere": {"previous": "Dreamlike", "value": "Ominous"},
        "_adjustments": ["concept.atmosphere"],
    }
    scoped_rows = affected(scoped)
    scoped_state = begin(scoped_rows, [
        ("II", "concept.story_idea", "Review the premise."),
        ("II", "concept.world", "Review the setting."),
        ("I", "concept.world", "Check the setting's boundaries."),
    ])
    advance(scoped_state, scoped_rows, "inspect")
    preview = panel(scoped_state, scoped_rows)
    print("Review roles", review_scope(scoped_rows, scoped_state["warnings"]))
    assert "1 requested change · 1 proposed adjustment · 2 potential impacts" in preview
    assert preview.index(REQUESTED_CHANGE) < preview.index(PROPOSED_ADJUSTMENT) < preview.index(POTENTIAL_IMPACT)
    assert preview.index("02 GENRE") < preview.index("01 STORY IDEA")
    for step in ("item", "full", "edit"):
        focused = dict(scoped_state, step=step, index=1)
        assert PROPOSED_ADJUSTMENT in panel(focused, scoped_rows)
    ready = panel(dict(scoped_state, step="ready"), scoped_rows)
    to_save = ready.split("SECTIONS TO SAVE", 1)[1].split("IMPACT TO REVIEW", 1)[0]
    assert "02 GENRE" in to_save and "05 ATMOSPHERE" in to_save
    assert "01 STORY IDEA" not in to_save and "03 WORLD" not in to_save
    genre_change["blueprint"] = {"changes": {"genre": "Horror"}}
    preview = panel(state, affected(genre_change))
    print("Linked Concept and Blueprint changes:", preview)
    assert "<b>CONCEPT</b>" not in preview and "GENRE · BLUEPRINT" in preview
    assert "# =====" not in preview and preview.count("Awaiting decision") == 1

    original = "The gate closes at dusk."
    addition = "A guard watches the gate."
    for field in CONCEPT_FIELDS:
        rows = affected({field: {"previous": original, "value": original + " " + addition}})
        state = begin(rows)
        advance(state, rows, "inspect")
        advance(state, rows, "review")
        preview = panel(state, rows)
        print("Isolated addition:", field, rows[0]["changes"])
        assert "PROPOSED ADDITION" in preview and addition in preview and original not in preview
        advance(state, rows, "full")
        full = panel(state, rows)
        assert original in full and addition in full
        assert command("01", state) == "confirm" and context(state, rows).startswith("ready.")
        advance(state, rows, command("02", state))
        assert state["step"] == "edit" and original in panel(state, rows)
        advance(state, rows, "back")
        assert state["step"] == "full"

    for field in BLUEPRINT_SECTIONS:
        plan = {"previous": {field: original}, "changes": {field: original + "\n" + addition}}
        rows = affected({"blueprint": plan})
        print("Blueprint addition:", field, rows[0]["changes"])
        assert rows[0]["changes"] == [("", addition)]

    revised = "The gate closes at noon."
    mixed = preview_changes(original + "\nAda waits.", revised + "\nAda waits.\n" + addition)
    print("Edit and addition:", mixed)
    assert mixed == [(original, revised), ("", addition)]
    comparison = preview_lines(mixed)
    print("Combined comparison:", comparison)
    assert comparison == ["CURRENT", original, "", "PROPOSED", revised + "<br>…<br>" + addition]
    removed = preview_changes(original + "\n" + addition, original)
    print("Removed entry:", removed)
    assert preview_lines(removed) == ["PROPOSED REMOVAL", addition]
    rows = affected({"genre": {"previous": "Fantasy, Mystery", "value": "Fantasy, Horror, Mystery"}})
    print("New genre:", rows[0]["changes"])
    assert rows[0]["changes"] == [("", "Horror")]

    pending = {"main_characters": {"previous": "Kai.", "value": "Kai. A visitor arrives."}}
    rows = affected(pending)
    state = begin(rows)
    preview = panel(state, rows)
    print("Ordinary addition:", options(state))
    assert "THREAT" not in preview and "04&nbsp;MAIN CHARACTERS" in preview
    for action in ("revise", "back", "full", "short"):
        advance(state, rows, action)
        if action == "revise":
            print("Local revision choices:", footer_options(state))
            assert footer_options(state) == ["discard"]
            assert command("01", state) == "discard"
            assert breadcrumbs(rows, state, {})[-2] == ("CHANGE REVIEW", "review")
    assert state["step"] == "local"
    pending["_impact"] = [{"section": "concept.world", "level": "I", "dimension": "origin",
                            "reason": "The island is isolated.", "open_question": "How did the visitor arrive?"}]
    state = begin(rows, findings(pending))
    preview = panel(state, rows)
    print("Advisory:", state["warnings"])
    assert "THREAT LEVEL I" in preview and "How did the visitor arrive?" in preview
    assert footer_options(state) == ["auto", "inspect", "discard"]
    advance(state, rows, "inspect")
    assert "03 WORLD" in panel(state, rows) and len(rows) == 1
    assert footer_options(state) == ["apply", "revise", "full", "discard"]
    assert completes_low_impact_review(state, "apply")
    assert "progress" not in panel(state, rows) and "skip" not in options(state) and "auto" not in options(state)
    advance(state, rows, "revise")
    assert "Awaiting revision" in panel(state, rows)
    advance(state, rows, "back")
    print("Returned to:", state["step"])
    assert state["step"] == "inspect"
    pending["_impact"].append({"section": "blueprint.plot_outline", "level": "III",
                               "reason": "The return invalidates the ending."})
    state = begin(rows, findings(pending))
    assert "THREAT LEVEL III" in panel(state, rows)
    for step in ("alert", "inspect", "item", "full", "edit", "ready"):
        preview = dict(state, step=step)
        html = panel(preview, rows, reaction="Please review this proposal.")
        print("Structural notice", step, html.count(STRUCTURAL_NOTICE))
        assert html.count(STRUCTURAL_NOTICE) == 1
        assert html.index(STRUCTURAL_NOTICE) < html.index("coop-decision-content")
    assert STRUCTURAL_NOTICE not in panel(begin(rows), rows)
    advance(state, rows, "auto")
    assert state["step"] == "alert" and not state["done"]
    advance(state, rows, "inspect")
    assert state["step"] == "inspect" and "PLOT OUTLINE · BLUEPRINT" in panel(state, rows)

    icons = [icon(level) for level in LEVELS]
    print("Distinct warning icons:", len(set(icons)))
    assert len(set(icons)) == 3
    assert 'class="coop-impact-icon"' not in panel(state, rows)
    assert "[I]" in panel(state, rows) and "[III]" in panel(state, rows)
    advance(state, rows, "apply")
    assert state["step"] == "ready" and "The return invalidates the ending." in panel(state, rows)

    rows = affected(sample)
    state = begin(rows)
    for action in ("inspect", "review", "full"):
        advance(state, rows, action)
    print("Full review actions:", footer_options(state))
    assert context(state, rows).startswith("item Focused section ")
    assert command("02", state) == "revise"
    advance(state, rows, command("01", state))
    assert state["done"] == [0] and state["index"] == 1 and state["step"] == "full"

    rows = affected({**sample, "genre": {"value": "Drama"}})
    state = begin(rows)
    for action in ("inspect", "review", "full", "skip", "apply"):
        advance(state, rows, action)
    print("Full review queue", state)
    assert state["step"] == "full" and state["index"] == 2
    assert state["done"] == [1] and state["skipped"] == [0]
    assert "01 / 03 RESOLVED" in panel(state, rows)
    assert command("Keep original for this element", state) == "keep"
    assert command("Discard all changes", state) == "discard"
    remember_choices(state, rows)
    rows[1]["proposed_full"] = "Comedy"
    restored = begin(rows)
    restore_choices(restored, rows, state)
    assert not restored["done"] and restored["skipped"] == [0]
    advance(state, rows, "apply")
    assert state["index"] == 0 and "skip" not in options(state)
    advance(state, rows, "apply")
    assert state["step"] == "ready" and not state["skipped"]

    preview = comparison_lines([("Saved scene", "Suggested scene")])
    print("Presentation modes", preview)
    assert 'data-tars-copy="saved"' in preview[1]
    assert 'data-tars-copy="new"' in preview[4]
    assert 'data-tars-copy="saved"' in comparison_lines([("Old scene", "")])[1]
    assert 'data-tars-copy="new"' in comparison_lines([("", "Added scene")])[1]
