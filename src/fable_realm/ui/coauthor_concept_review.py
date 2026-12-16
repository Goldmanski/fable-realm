"""Guide a temporary review. Only the Concept service can commit a proposal."""

import re
from base64 import b64encode
from difflib import SequenceMatcher
from html import escape

from ..domain.blueprint_section import BLUEPRINT_SECTIONS, format_value
from ..domain.story_origin import CONCEPT_FIELDS
from ..ai.coauthor_concept_questions import QUESTIONS
from ..application.coauthor_concept_review_state import (
    advance, begin, completes_low_impact_review, options, remember_choices,
    restore_choices, review_progress, review_status, single_review,
)
from .coauthor_terminal import TERMINAL_CURSOR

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
    lines[1] = narrative(lines[1], "saved")
    if len(lines) == 5:
        lines[4] = narrative(lines[4], "saved")
    return lines


def review_section(label, content):
    return (
        '<section class="coop-affected-group" aria-label="' + label + '">'
        '<span class="coop-entry coop-role"><b>' + label + '</b></span>'
        '<div class="coop-affected-entry">' + content + '</div></section>'
    )


def version_sections(changes):
    comparison = comparison_lines(changes)
    if len(comparison) == 5:
        return [review_section("CURRENT VERSION", comparison[1]),
                review_section("PROPOSED VERSION", comparison[4])]
    return [review_section(comparison[0], comparison[1])]


def review_title(key):
    area, field = key.split(".")
    if area == "blueprint":
        number = list(BLUEPRINT_SECTIONS).index(field) + 1
        return f"{number:02} {BLUEPRINT_SECTIONS[field].upper()} · BLUEPRINT"
    return section_title(field)


def warning_text(state, warning, detailed=True, *, compact=False):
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
        # The system notice already supplies the model's standard opening.
        reason = reason.removeprefix(STRUCTURAL_NOTICE).strip()
    text = escape(reason).replace("\n", "<br>")
    if compact:
        category = ""
        if label:
            category = f'<b>{icon(level, terminal=True)} {escape(label)}</b><br>'
        return '<span class="coop-warning">' + category + narrative(text, "saved") + "</span>"
    text = narrative(text)
    if not detailed:
        return text
    title = f'{icon(level, terminal=True)} [{level}] {escape(label)}'
    return f'<span class="coop-warning"><b>{title}</b> {text}</span>'


def meter(state):
    done, total = review_progress(state)
    blocks = "█" * (20 * done // max(total, 1))
    return (f'<span class="coop-meter" role="progressbar" aria-label="Resolved elements" '
            f'aria-valuenow="{done}" aria-valuemax="{total}">'
            f'{done:02} / {total:02} RESOLVED <span aria-hidden="true">[{blocks}{"░" * (20 - len(blocks))}]</span></span>')


REQUESTED_CHANGE = "REQUESTED CHANGE"
PROPOSED_ADJUSTMENT = "PROPOSED ADJUSTMENT"
POTENTIAL_IMPACT = "POTENTIAL IMPACT"


def change_groups(rows, warnings, *, combine_impacts=False):
    groups = {REQUESTED_CHANGE: [], PROPOSED_ADJUSTMENT: [], POTENTIAL_IMPACT: []}
    changed = set()
    for row in rows:
        role = row.get("role", REQUESTED_CHANGE)
        if combine_impacts and role == PROPOSED_ADJUSTMENT:
            role = POTENTIAL_IMPACT
        groups[role].append(row["key"])
        changed.add(row["key"])
    for _, key, _ in warnings:
        if key not in changed:
            groups[POTENTIAL_IMPACT].append(key)
            changed.add(key)
    return groups


def group_heading(role, count, unit="ELEMENT"):
    if count != 1:
        unit += "S"
    label = role
    if count != 1 and role in (REQUESTED_CHANGE, PROPOSED_ADJUSTMENT, POTENTIAL_IMPACT):
        label += "S"
    return f'<span class="coop-entry coop-role"><b>{label}</b><span>{count:02} {unit}</span></span>'


def affected_lines(rows, state, *, show_comparison=True, show_decisions=True, overview=False, warning_details=True):
    entries = {row["key"]: [] for row in rows}
    statuses = {}
    for warning in state["warnings"]:
        level, key, _ = warning
        entries.setdefault(key, [])
        if warning_details:
            entries[key].append(warning_text(state, warning, compact=overview))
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
        if not overview and len(rows) == 1 and warning_details:
            comparison = comparison_lines(changes)
            for index in (0, 3):
                if index < len(comparison) and comparison[index]:
                    comparison[index] = f'<b class="coop-preview">{comparison[index]}</b>'
            entries[key].extend(comparison)
            continue
        before, after = changes[0]
        excerpt = " ".join((after or before).split())
        if len(excerpt) > 160:
            excerpt = excerpt[:157].rsplit(" ", 1)[0] + "…"
        if before and after and not warning_details:
            previous = " ".join(before.split())
            if len(previous) > 80:
                previous = previous[:77].rsplit(" ", 1)[0] + "…"
            entries[key].append(narrative(f'<span class="coop-before">{escape(previous)}</span>', "saved"))
        if not after:
            entries[key].append(narrative("REMOVE · " + escape(excerpt), "saved"))
        else:
            proposal = escape(excerpt)
            if len(changes) > 1:
                proposal += f" · {len(changes)} PASSAGES"
            entries[key].append(
                '<span class="coop-proposal"><b>&gt;&gt;&gt;</b>'
                + narrative(proposal, "saved") + '</span>'
            )

    lines = []
    groups = change_groups(rows, state["warnings"], combine_impacts=overview and show_comparison)
    kept = state.get("kept", [])
    if overview and kept:
        groups[POTENTIAL_IMPACT] = [key for key in groups[POTENTIAL_IMPACT] if key not in kept]
        groups["ORIGINAL KEPT"] = kept
        for key in kept:
            entries.setdefault(key, [])
    for role, keys in groups.items():
        if not keys:
            continue
        heading = group_heading(role, len(keys))
        if overview:
            group_lines = []
        else:
            lines.append(heading)
        for key in keys:
            status = statuses.get(key, "")
            number, _, name = review_title(key).partition(" ")
            title = f'<span class="coop-entry-number">{escape(number)}</span> {escape(name)}'
            if overview and warning_details:
                title = impact_link(key, current=state.get("impact_focus") == key)
            status_style = ""
            if status.startswith("THREAT LEVEL "):
                level = status.rsplit(" ", 1)[-1]
                status_style = f' class="coop-threat-{level}"'
                status = icon(level, terminal=True) + " " + status
            entry_heading = (f'<span class="coop-entry"><b>{title}</b>'
                             f'<span{status_style}>{status}</span></span>')
            if overview:
                details = "<br>".join(entries[key])
                group_lines.append(f'<div class="coop-affected-entry">{entry_heading}{details}</div>')
            else:
                lines.append(entry_heading)
                lines.extend(entries[key])
        if overview:
            lines.append('<section class="coop-affected-group" aria-label="' + role + '">' +
                         heading + "".join(group_lines) + '</section>')
    if not overview:
        for key in kept:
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
        path.append(("CHANGES", "review"))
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
                path.append(("IMPACTS", "affected"))
                if rows:
                    path.append((review_title(row["key"]), "review-item"))
            if step == "full":
                path.append(("COMPARE", None))
            elif step == "edit" and state.get("edit_return") == "full":
                path.append(("COMPARE", "full"))
            if step == "edit":
                path.append(("REVISE", None))
        else:
            label = {"inspect": "IMPACTS", "ready": "CONFIRM",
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
            path.append(("REVISE", None))
    elif collection.get("clarification"):
        path.append(("CREATIVE DECISION", None))
    return path


def section_title(field):
    number = list(CONCEPT_FIELDS).index(field) + 1
    return f"{number:02} {field.replace('_', ' ').upper()}"


def footer_options(state):
    # Navigation belongs to the BIOS tabs. Number only the visible decisions.
    actions = options(state).copy()
    hidden = {"item": {"back", "remaining", "discard"}, "full": {"skip", "remaining", "discard"},
              "edit": {"discard"}}.get(state["step"], {"back", "short"})
    if not state.get("dependency") and not state.get("question"):
        actions = [action for action in actions if action not in hidden]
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
    if action == "accept_all" and (state["done"] or state.get("kept")):
        return "Accept remaining"
    short = {"apply": "Accept", "revise": "Revise", "full": "Compare", "short": "Back to review", "back": "Back to review", "skip": "Skip & next",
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


def structural_notice(level=None):
    badge = '<span class="coop-notice-icon" aria-hidden="true">ⓘ</span>'
    if level in LEVELS:
        badge = f'{icon(level, terminal=True)} <span class="coop-threat-{level}">[{level}]</span>'
    return '<div class="coop-save-state" data-tars-copy="saved">' + badge + " " + STRUCTURAL_NOTICE + "</div>"


def review_heading(heading, warnings):
    # The paused home view keeps its existing layout.
    for level, _, _ in warnings:
        if level == "III":
            return heading + '<div class="coop-save-state">' + STRUCTURAL_NOTICE + "</div>"
    return heading


REVIEW_ICON_PATHS = {
    "changes": "M2 5h11l-3-3m3 3-3 3M14 11H3l3-3m-3 3 3 3",
    "impacts": "M3 2v12m0-7h6m-6 7h6m0-9h4v4H9zm0 7h4v3H9z",
    "item": "M8 1v3m0 8v3M1 8h3m8 0h3M3 8a5 5 0 1 0 10 0A5 5 0 1 0 3 8z",
    "full": "M2 2h5v12H2zm7 0h5v12H9zM3.5 6h2m5 0h2m-9 3h2m5 0h2",
    "edit": "m2 14 1-4L11 2l3 3-8 8zm7-10 3 3",
    "ready": "M2 2h12v12H2zm3 6 2 2 4-5",
}


def review_icon(mode):
    path = REVIEW_ICON_PATHS[mode]
    svg = ('<svg xmlns="http://www.w3.org/2000/svg" width="14" height="14" viewBox="0 0 16 16" '
           f'fill="none" stroke="#59b96d" stroke-width="1.3"><path d="{path}"/></svg>')
    encoded = b64encode(svg.encode()).decode("ascii")
    return f'<img class="coop-terminal-icon" width="14" height="14" alt="" src="data:image/svg+xml;base64,{encoded}"> '


def impact_link(key, label=None, *, current=False, tooltip=""):
    active = ' aria-current="true"' if current else ""
    return (f'<button type="button" class="coop-impact-link" data-tars-key="concept" '
            f'data-tars-target="impact-{escape(key)}" title="{escape(tooltip)}"{active}>'
            f'{escape(label or review_title(key))}</button>')


def focused_versions(row, step):
    before = row["previous_full"]
    after = row["proposed_full"]

    def saved(text):
        return narrative(escape(text).replace("\n", "<br>"), "saved")

    if step == "full":
        original = before.splitlines()
        proposed = after.splitlines()
        columns = [[], []]
        for tag, start, end, left, right in SequenceMatcher(None, original, proposed, autojunk=False).get_opcodes():
            old = original[start:end]
            new = proposed[left:right]
            for index in range(max(len(old), len(new))):
                for lane, paragraphs in enumerate((old, new)):
                    if index < len(paragraphs):
                        text = escape(paragraphs[index]) or "&nbsp;"
                        if lane == 1 and tag != "equal":
                            text = f"<strong>{text}</strong>"
                        columns[lane].append('<div>' + narrative(text, "saved") + '</div>')
                    else:
                        columns[lane].append('<div class="coop-compare-gap" aria-hidden="true"></div>')
        sections = []
        for label, paragraphs in zip(("CURRENT VERSION", "PROPOSED VERSION"), columns):
            sections.append(f'<section class="coop-compare-column" aria-label="{label}">'
                            f'<b class="coop-entry coop-role">{label}</b>' + "".join(paragraphs) + '</section>')
        return [f'<div class="coop-compare" style="--coop-compare-rows:{len(columns[0]) + 1}">' + "".join(sections) + "</div>"]
    if step == "edit":
        return [review_section("PROPOSED VERSION", saved(after)),
                review_section("ORIGINAL VERSION", saved(before))]
    lines = [group_heading("CHANGES", len(row["changes"]), "PASSAGE")]
    for index, (old, new) in enumerate(row["changes"], 1):
        content = f'<b>{index:02}</b> '
        if old:
            marker = "− " if not new else ""
            content += f'<span class="coop-before">{marker}{saved(old)}</span>'
        if new:
            marker = "+" if not old else "&gt;&gt;&gt;"
            revised = saved(new)
            if old:
                old_words = re.findall(r"\S+|\s+", old)
                new_words = re.findall(r"\S+|\s+", new)
                parts = []
                for tag, _, _, start, end in SequenceMatcher(None, old_words, new_words, autojunk=False).get_opcodes():
                    text = escape("".join(new_words[start:end])).replace("\n", "<br>")
                    parts.append(f"<strong>{text}</strong>" if text and tag != "equal" else text)
                revised = narrative("".join(parts), "saved")
            content += f'<div class="coop-proposal"><b>{marker}</b>{revised}</div>' 
        lines.append(f'<div class="coop-affected-entry">{content}</div>')
    return lines


def render_impact_map(rows, state):
    if not rows or state.get("question"):
        return ""
    keys = list(dict.fromkeys([row["key"] for row in rows] +
                             [item[1] for item in state["warnings"]] + state.get("kept", [])))
    levels = {}
    for level, key, _ in state["warnings"]:
        levels.setdefault(key, level)
    sources = {row["key"] for row in rows if row["role"] == REQUESTED_CHANGE}
    indices = {row["key"]: i for i, row in enumerate(rows)}
    children = {key: [] for key in keys}
    incoming = set()
    for item in state.get("details", []):
        child = item["section"]
        if child not in children or child in sources:
            continue
        for parent in item.get("depends_on") or []:
            if parent in children and parent != child and child not in children[parent]:
                children[parent].append(child)
                incoming.add(child)

    active = state.get("impact_focus") if state["step"] == "inspect" else None
    if state["step"] in ("item", "full", "edit"):
        active = rows[state["index"]]["key"]
    statuses = {}
    visited = set()

    def branch(key, trail):
        if key in trail:
            return ""
        visited.add(key)
        index = indices.get(key)
        marker, status = review_status(state, key, index)
        statuses[key] = status
        source = "◆ " if key in sources else ""
        level = levels.get(key)
        threat = f'<span title="Threat level {level}">{icon(level, terminal=True)} {level}</span>' if level else ""
        name = source + marker + " " + review_title(key)
        label = impact_link(key, name, current=key == active, tooltip=status)
        if key in state.get("kept", []):
            label = f'<span title="{status}">{escape(name)}</span>'
        descendants = "".join(branch(child, (*trail, key)) for child in children[key])
        nested = "<ul>" + descendants + "</ul>" if descendants else ""
        return f'<li><div class="coop-map-row">{label}{threat}</div>{nested}</li>'

    tree = "".join(branch(key, ()) for key in keys if key not in incoming)
    for key in keys:
        if key not in visited:
            tree += branch(key, ())
    legend = []
    for status in dict.fromkeys(statuses.values()):
        matching = [key for key in keys if statuses[key] == status]
        label = f"{len(matching):02} {status}"
        if status in ("Original kept", "Blocked", "Impact only"):
            legend.append(escape(label))
        else:
            next_index = (matching.index(active) + 1) % len(matching) if active in matching else 0
            legend.append(impact_link(matching[next_index], label))
    return ('<details class="coop-impact-map"><summary>' + review_icon('impacts') + 'IMPACT MAP</summary>'
            '<div class="coop-map-content"><ul>' + tree + '</ul>' + meter(state) +
            '<div class="coop-map-legend">' + "".join(f'<span>{entry}</span>' for entry in legend) +
            '</div></div></details>')


def panel(state, rows, *, reaction=""):
    step = state["step"]
    warnings = state.get("warnings", [])
    lines = []
    speech = []
    if reaction and step not in ("edit", "ready"):
        speech.append(escape(reaction))
    reply = state.get("review_reply")
    if reply:
        speech.append(escape(reply))
    question = state.get("question")
    if question:
        heading = '<b>CREATIVE DECISION</b><div class="coop-heading-meta">STATUS · AWAITING AUTHOR INPUT</div>'
        speech.append(escape(question))
    elif state.get("dependency") and step == "alert":
        heading = f'<b>{icon("II", terminal=True)} DEPENDENCY DETECTED</b>'
        lines.append("<b>" + escape(review_title(state["kept"][-1])) + " · ORIGINAL KEPT</b>")
        if not reaction:
            speech.append("Related elements need revision before approval.")
        speech.append(escape(state["dependency"]))
    elif step in ("alert", "local"):
        heading = f"<b>{review_icon('changes')}CHANGES</b>"
        if warnings:
            level, _, _ = warnings[0]
            heading = f"<b>{review_icon('changes')}CHANGES</b><div>{icon(level, terminal=True)} THREAT LEVEL {level} · {LEVELS[level]}</div>"
            warning_label = "WARNING" if len(warnings) == 1 else "WARNINGS"
            heading += f'<div class="coop-heading-meta">{len(warnings):02} {warning_label} DETECTED</div>'
        if step == "alert":
            lines.extend(affected_lines(rows, state, overview=True, warning_details=False))
        else:
            row = rows[0]
            title = escape(review_title(row["key"])).replace(" ", "&nbsp;", 1)
            if not warnings:
                heading = f"<b>{row.get('role', REQUESTED_CHANGE)} · {title}</b>"
            if warnings:
                lines.extend(affected_lines(rows, state, overview=True, warning_details=False))
            else:
                lines.extend(comparison_lines(row["changes"]))
    elif step == "inspect":
        heading = f"<b>{review_icon('impacts')}IMPACTS</b>"
        if state.get("resolution"):
            lines.extend(["<b>REVISED PROPOSAL · AWAITING APPROVAL</b>", ""])
            if not warnings and not (reaction and state["resolution"].startswith("Previous proposal restored.")):
                speech.append(escape(state["resolution"]))
        lines.extend(affected_lines(rows, state, overview=True))
    elif step == "edit" and state.get("edit_return") == "alert":
        heading = "<b>REVISE PROPOSAL</b>"
        speech.append(escape(reaction) or "COOP, describe what you want to change in this proposal. I’ll recheck the related sections.")
        lines.extend(affected_lines(rows, state, overview=True, warning_details=False))
    elif step in ("item", "edit", "full"):
        row = rows[state["index"]]
        prefix = {"item": "", "edit": "REVISE · ", "full": "COMPARE · "}[step]
        heading = f'<b>{review_icon(step)}{prefix}{escape(review_title(row["key"]))}</b>'
        role = row.get("role", REQUESTED_CHANGE)
        if step == "edit":
            heading += f'<div class="coop-heading-meta">CHANGE PENDING · {role}</div>'
        else:
            heading += f'<div class="coop-heading-meta">{role}</div>'
        lines.extend(focused_versions(row, step))
        if warnings:
            impacts = []
            seen = set()
            for level, key, _ in warnings:
                if key not in seen:
                    seen.add(key)
                    impacts.append(f'<div class="coop-related-impact">{impact_link(key)}'
                                   f'{icon(level, terminal=True)} THREAT LEVEL {escape(level)}</div>')
            lines.append('<section class="coop-related-impacts"><b>RELATED IMPACTS</b>' +
                         "".join(impacts) + "</section>")
        if step == "edit":
            speech.append(escape(reaction) or "COOP, describe your revision below. I’ll recheck the related sections.")
        elif not speech:
            speech.append("Review this proposal, COOP. How should we proceed?")
    else:
        heading = f"<b>{review_icon('ready')}CONFIRM</b>"
        if warnings and warnings[0][0] == "III":
            heading += f'<div class="coop-heading-meta">{icon("III", terminal=True)} THREAT LEVEL III · STRUCTURAL CHANGES</div>'
        accepted = [row for i, row in enumerate(rows) if i in state["done"]]
        for label, entries in (
            ("READY TO SAVE", [("✓", row["key"], row["role"]) for row in accepted]),
            ("ORIGINAL KEPT", [("↶", key, "UNCHANGED") for key in state.get("kept", [])]),
        ):
            if entries:
                items = [group_heading(label, len(entries))]
                for marker, key, role in entries:
                    items.append(f'<div class="coop-check-row">{marker} {escape(review_title(key))}'
                                 f'<span>{escape(role)}</span></div>')
                lines.append('<section class="coop-affected-group">' + "".join(items) + '</section>')
        prompt = "Nothing saved yet, COOP. Apply this version?"
        if warnings and warnings[0][0] == "III":
            prompt = "COOP, confirm these structural changes to save them."
        speech.append(escape(reaction) or prompt)

    if state.get("dependency") and step != "alert" and not state.get("question"):
        lines[:0] = ["<b>DEPENDENCY DETECTED · ORIGINAL KEPT</b>"]
        speech.append(escape(state["dependency"]))
    if step in ("inspect", "item", "full", "edit", "ready") and (len(rows) > 1 or state.get("kept")):
        heading = f'<div class="coop-summary"><div>{heading}</div>{meter(state)}</div>'
    buttons = []
    for number, action in enumerate(footer_options(state), 1):
        buttons.append(f'<button type="button" data-coop="{number}">[{number:02}] {escape(action_label(action, state))}</button>')
    if state.get("question"):
        for number, label in enumerate(state.get("clarification", []), len(buttons) + 1):
            buttons.append(f'<button type="button" data-coop="{number}">[{number:02}] {escape(label)}</button>')
    notice = ""
    if any(level == "III" for level, _, _ in warnings) or (question and STRUCTURAL_NOTICE in question):
        level = max((level for level, _, _ in warnings), default=None)
        notice = structural_notice(level)
        if question:
            speech[-1] = speech[-1].replace(STRUCTURAL_NOTICE, "", 1).strip()
    if question:
        speech[-1] += TERMINAL_CURSOR
    speech_html = "<br>".join(narrative(line) for line in speech)
    return _decision_panel(heading, "<br>".join(lines), buttons, "Review actions", step == "edit",
                           awaiting=not question, review_layout=True, speech=speech_html, notice=notice, impact_map=render_impact_map(rows, state))


def _decision_panel(header, content, buttons, actions_label, editing=False, *, story_record=False, awaiting=True, review_layout=False, speech="", notice="", impact_map=""):
    prompt_html = ""
    if awaiting:
        prompt = "Awaiting decision"
        if editing:
            prompt = "Awaiting revision"
        prompt_text = f"&gt; {prompt}"
        if review_layout:
            prompt_text = '<span data-tars-copy="new" data-tars-review-prompt data-tars-prompt-pending>' + prompt_text + '</span>'
        prompt_html = f'<div class="coop-prompt">{prompt_text} {TERMINAL_CURSOR}</div>'
    footer = ""
    if buttons:
        footer = (
            '<div class="coop-decision-footer"><nav aria-label="' + actions_label +
            '">' + "".join(buttons) + '</nav></div>'
        )
    view_attr = ""
    if story_record:
        view_attr = " data-tars-story-record"
    speech_html = ""
    if review_layout:
        view_attr += " data-coop-review-layout"
        if speech or prompt_html:
            speech_html = '<div class="coop-review-speech">' + speech + prompt_html + '</div>'
        prompt_html = ""
        content = notice + speech_html + content
    content_html = ('<div class="coop-decision-content" tabindex="0" role="region" aria-label="Review details">' +
                    content + prompt_html + '</div>')
    if impact_map:
        content_html = '<div class="coop-review-body">' + content_html + impact_map + '</div>'
    return (
        '<div class="coop-review coop-decision"' + view_attr + '><div class="fable-tars-status">' +
        header + '</div>' + content_html +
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
        if state.get("personality_pending"):
            choices.extend([("personality_apply", "Apply settings"), ("personality_cancel", "Cancel settings")])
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


def story_record_recap(message, entries, cursor=""):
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
    intro_html = '<span data-tars-copy="saved" data-tars-home-reply>'
    intro_html += escape(intro).replace("\n", "<br>") + cursor + "</span>"
    return intro_html + '<ol data-tars-copy="saved">' + "".join(items) + "</ol>"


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


def collection_panel(concept, state, message, *, typing_id=None, show_reaction=True, personality_reply=""):
    mode = state.get("mode", "menu")
    reaction = ""
    if show_reaction:
        reaction = state.get("dialogue", {}).get("line")
    lines = []
    review_layout = mode in ("item", "edit") or bool(state.get("clarification"))
    speech = ""
    notice = ""
    choices = collection_choices(concept, state)
    awaiting = mode == "edit"
    if mode == "menu":
        awaiting = bool(state.get("clarification")) or any(
            action in ("confirm_all", "resume", "recover", "personality_apply") for action, _ in choices
        )
        cursor = ""
        if state.get("clarification"):
            awaiting = False
        if not awaiting:
            cursor = TERMINAL_CURSOR
        if state.get("paused"):
            titles = []
            for row in affected(concept.pending_changes):
                titles.append(review_title(row["key"]))
            pause_svg = ('<svg xmlns="http://www.w3.org/2000/svg" width="14" height="14" '
                         'viewBox="0 0 16 16" fill="#59b96d"><rect x="4" y="3" width="2.5" '
                         'height="10"/><rect x="9.5" y="3" width="2.5" height="10"/></svg>')
            pause_icon = b64encode(pause_svg.encode("utf-8")).decode("ascii")
            lines.append('<div><b><img class="coop-terminal-icon" alt="" width="14" height="14" '
                         f'src="data:image/svg+xml;base64,{pause_icon}"> REVIEW PAUSED</b><br>'
                         '<span style="display:inline-block;padding-left:18px;opacity:.72">' +
                         escape(" · ".join(titles)) + '</span></div>')
            message = reaction or "Choose Resume change review to continue. Your proposed changes are still pending."
        heading = story_record_status(concept)
        if personality_reply:
            reply = escape(personality_reply).replace("\n", "<br>")
            lines.append('<div class="coop-notice">' + narrative(reply) + '</div>')
        if state.get("clarification"):
            heading = '<b>CREATIVE DECISION</b><div class="coop-heading-meta">STATUS · AWAITING AUTHOR INPUT</div>'
            level = state.get("clarification_threat_level")
            if state.get("clarification_structural") and level is None:
                level = "III"
            if level == "III" or STRUCTURAL_NOTICE in message:
                notice = structural_notice(level)
                message = message.replace(STRUCTURAL_NOTICE, "", 1).strip()
        entries = story_record_entries(message)
        if entries and not state.get("paused") and not state.get("clarification"):
            lines.append(story_record_recap(message, entries, cursor))
        else:
            summary, details = split_terminal_reply(message)
            response = escape(summary).replace("\n", "<br>")
            if response:
                response += cursor
            if typing_id and response:
                target_id = escape(typing_id)
                response = (
                    f'<div id="{target_id}" class="coop-collection-response fable-coauthor-animated" '
                    f'data-message-id="{target_id}" data-typewriter="true">{response}</div>'
                )
            if state.get("clarification"):
                speech = response if typing_id else narrative(response)
            elif typing_id:
                lines.append(response)
            elif state.get("paused"):
                lines.append(narrative(response))
            else:
                lines.append(f'<span data-tars-copy="saved" data-tars-home-reply>{response}</span>')
            if details:
                lines.append('<details><summary>More detail</summary>' +
                             narrative(escape(details).replace("\n", "<br>"), "saved") + '</details>')
    elif mode in ("list", "confirmed"):
        title = "CONFIRMED ELEMENTS" if mode == "confirmed" else "STORY RECORD"
        heading = f"<b>◈ {title}</b>"
        if reaction:
            lines.append(narrative(escape(reaction) + TERMINAL_CURSOR))
        entries = []
        for name in CONCEPT_FIELDS:
            section = getattr(concept, name)
            if section.value and section.value.strip():
                if mode != "confirmed" or section.accepted:
                    status = "AWAITING CONFIRMATION"
                    if section.accepted:
                        status = "CONFIRMED"
                    text = escape(name.replace("_", " ").title() + " · " + status)
                    entries.append("<li>" + narrative(text, "saved") + "</li>")
        if entries:
            lines.append('<ul class="coop-record-list" role="list">' + "".join(entries) + "</ul>")
    else:
        name = state["field"]
        awaiting = awaiting or any(action in ("confirm_one", "resume") for action, _ in choices)
        section = getattr(concept, name)
        number = list(CONCEPT_FIELDS).index(name) + 1
        label = escape(name.replace("_", " ").upper())
        heading = f"<b>{number:02}&nbsp;{label}</b>"
        if mode == "edit":
            heading = f"<b>REVISE · {number:02}&nbsp;{label}</b>"
        status = "AWAITING CONFIRMATION"
        if not (section.value or "").strip():
            heading += '<div class="coop-heading-meta">STATUS · NOT STARTED</div>'
            if state.get("paused"):
                lines.append(narrative("Finish the pending review before adding this element."))
            else:
                question = QUESTIONS[name]["general"][0]
                if state.get("opening_field") == name and state.get("opening_question"):
                    question = state["opening_question"]
                speech = narrative(escape(question) + TERMINAL_CURSOR)
        elif section.accepted:
            status = "CONFIRMED"
        if (section.value or "").strip():
            heading += f'<div class="coop-heading-meta">STATUS · {status}</div>'
            saved_text = narrative(escape(section.value).replace("\n", "<br>"), "saved")
            if mode == "edit":
                saved_text = review_section("CURRENT VERSION", saved_text)
            lines.append(saved_text)
        if reaction and mode == "item" and (section.value or "").strip():
            cursor = ""
            if not awaiting:
                cursor = TERMINAL_CURSOR
            speech = narrative(escape(reaction) + cursor)
        if mode == "edit":
            speech = narrative(escape(reaction or "COOP, describe what you want to change."))
    buttons = []
    for number, (_, label) in enumerate(choices, 1):
        buttons.append(f'<button type="button" data-coop="{number}">[{number:02}] {escape(label)}</button>')
    if state.get("paused"):
        warnings = findings(concept.pending_changes)
        if review_layout:
            if not notice and any(level == "III" for level, _, _ in warnings):
                notice = structural_notice("III")
        else:
            heading = review_heading(heading, warnings)
    return _decision_panel(
        heading, "<br>".join(lines), buttons, "Story record actions", mode == "edit",
        story_record=mode in ("list", "confirmed"), awaiting=awaiting, review_layout=review_layout, speech=speech, notice=notice,
    )


# ============================================================
# MANUAL TESTS
# ============================================================

# Check the conversation remains at the top and the choices at the bottom at two window sizes.
# While a new reply is typing, check that only its cursor blinks. After the
# last character, check that the cursor follows the reply or the decision prompt.
# Open a long full comparison. Scroll down and check that speech and cursor
# scroll together while the header and numbered actions stay in place.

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
    assert "coop-record-list" in record
    assert '<div class="fable-tars-status"><b>◈ STORY RECORD</b></div>' in record
    assert "coop-cursor" not in record
    record_with_reply = collection_panel(
        collected, {"mode": "list", "dialogue": {"line": "Two useful drafts."}}, ""
    )
    print("Story Record cursor follows its reply before the list.")
    assert record_with_reply.count("coop-cursor") == 1
    assert record_with_reply.index("coop-cursor") < record_with_reply.index("coop-record-list")
    assert "Awaiting decision" not in record_with_reply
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
    assert "IMPACTS" in preview and "# =====" not in preview
    genre_change = {"genre": {"previous": "Mystery", "value": "Horror"}}
    preview = panel(state, affected(genre_change))
    print("Single Concept change:", preview)
    assert "IMPACTS" in preview and "02 GENRE" in preview and "Horror" in preview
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
    print("Review roles", preview.count("coop-affected-group"))
    assert preview.count("coop-affected-group") == 2
    assert preview.count("coop-affected-entry") == 4
    assert preview.index(REQUESTED_CHANGE) < preview.index(POTENTIAL_IMPACT) < preview.index("05 ATMOSPHERE")
    assert preview.count("coop-proposal") == 2
    assert preview.index("02 GENRE") < preview.index("01 STORY IDEA")
    for step in ("item", "full", "edit"):
        focused = dict(scoped_state, step=step, index=1)
        assert PROPOSED_ADJUSTMENT in panel(focused, scoped_rows)
    ready = panel(dict(scoped_state, step="ready"), scoped_rows)
    assert "READY TO SAVE" not in ready and "Review the setting." not in ready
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
            assert footer_options(state) == ["back"]
            assert command("01", state) == "back"
            assert breadcrumbs(rows, state, {})[-2] == ("CHANGES", "review")
    assert state["step"] == "local"
    pending["_impact"] = [{"section": "concept.world", "level": "I", "dimension": "origin",
                            "reason": "The island is isolated.", "open_question": "How did the visitor arrive?"}]
    state = begin(rows, findings(pending))
    preview = panel(state, rows)
    print("Advisory:", state["warnings"])
    assert "THREAT LEVEL I" in preview and "How did the visitor arrive?" not in preview
    assert footer_options(state) == ["auto", "inspect", "discard"]
    advance(state, rows, "inspect")
    preview = panel(state, rows)
    assert "03 WORLD" in preview and len(rows) == 1
    assert "How did the visitor arrive?" in preview
    assert footer_options(state) == ["apply", "revise", "full", "discard"]
    assert completes_low_impact_review(state, "apply")
    assert "skip" not in options(state) and "auto" not in options(state)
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
        assert html.index("coop-decision-content") < html.index(STRUCTURAL_NOTICE) < html.index("coop-review-speech")
    assert STRUCTURAL_NOTICE not in panel(begin(rows), rows)
    advance(state, rows, "auto")
    assert state["step"] == "alert" and not state["done"]
    advance(state, rows, "inspect")
    assert state["step"] == "inspect" and "PLOT OUTLINE · BLUEPRINT" in panel(state, rows)

    icons = [icon(level) for level in LEVELS]
    print("Distinct warning icons:", len(set(icons)))
    assert len(set(icons)) == 3
    assert 'class="coop-impact-icon"' not in panel(state, rows)
    assert "THREAT LEVEL I" in panel(state, rows) and "THREAT LEVEL III" in panel(state, rows)
    advance(state, rows, "apply")
    assert state["step"] == "ready" and "THREAT LEVEL III" in panel(state, rows)
    assert "The return invalidates the ending." not in panel(state, rows)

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
    assert natural_command("discard all changes", state) == "discard"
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
    assert 'data-tars-copy="saved"' in preview[4]
    assert 'data-tars-copy="saved"' in comparison_lines([("Old scene", "")])[1]
    assert 'data-tars-copy="saved"' in comparison_lines([("", "Added scene")])[1]
