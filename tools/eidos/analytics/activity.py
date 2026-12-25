"""Record bounded event metadata from the authenticated EIDOS extension."""
import argparse
import re
import sqlite3
from datetime import datetime, timezone

from .database import analytics_connection, analytics_reader, database_path
from .task_store import AnalyticsConflict, record_event, record_invocation, record_task
from ..history import repository_key
from ..package import exact_fields

SOURCE = "chrome-chatgpt"
CLAUDE_SOURCE = "chrome-claude"
CLAUDE_MODEL = re.compile(r"claude-(?:sonnet|opus|haiku)(?:-[a-z0-9.]{1,24})?")
REPLY_KINDS = {"reply_draft", "reply_context_request"}
KINDS = REPLY_KINDS | {
    "context_prepared", "supplement_prepared", "supplement_attached",
    "zip_retry_requested", "repair_draft_inserted", "validation_input_invalid",
    "preview_passed", "preview_rejected", "preview_unavailable",
    "build_passed", "build_rejected", "build_unavailable",
}
KEY = re.compile(r"[A-Za-z0-9_-]{20,128}")
EVENT_ID = re.compile(r"[a-z0-9_-]{1,24}:[A-Za-z0-9_-]{20,128}")
MODEL = re.compile(r"(?:instant|thinking|pro|auto|gpt-[a-z0-9_.-]{1,48}|o[134](?:-[a-z0-9_.-]{1,40})?)")
REPLY_ID = re.compile(r"[a-f0-9]{64}")


def matches(pattern, value):
    return isinstance(value, str) and pattern.fullmatch(value) is not None


def complete_model(db, workspace, task, reply, model, model_source, at, source=SOURCE):
    """Fill a missing attribution and retain the original invocation and reply."""
    changed = db.execute(
        """UPDATE analytics_invocations SET model=?
           WHERE workspace_id=? AND task_id=? AND source=? AND source_id=? AND model IS NULL""",
        (model, workspace, task, source, reply),
    )
    if changed.rowcount != 1:
        return False
    record_event(db, workspace_id=workspace, task_id=task, source=source,
                 source_id="label:" + reply, kind="model_label_" + model_source,
                 occurred_at=at, invocation_source=source, invocation_id=reply)
    return True


def task_replies(db, workspace, prefix):
    if not isinstance(prefix, str) or not re.fullmatch(r"[A-Za-z0-9_-]{8,128}", prefix):
        raise ValueError("Provide at least eight characters of the task ID.")
    candidates = db.execute(
        """SELECT task_id FROM analytics_tasks
           WHERE workspace_id=? AND substr(task_id,1,length(?))=? LIMIT 2""",
        (workspace, prefix, prefix),
    ).fetchall()
    if len(candidates) != 1:
        raise ValueError("Task ID was not found or is ambiguous in this workspace.")
    task = candidates[0][0]
    replies = db.execute(
        """SELECT i.source_id, i.model, e.kind, i.started_at
           FROM analytics_invocations i JOIN analytics_events e
             ON e.workspace_id=i.workspace_id AND e.source=i.source AND e.source_id='reply:' || i.source_id
           WHERE i.workspace_id=? AND i.task_id=? AND i.source=?
             AND e.kind IN ('reply_context_request', 'reply_draft')
           ORDER BY i.started_at, i.source_id""",
        (workspace, task, SOURCE),
    ).fetchall()
    return task, replies


def label_task(root, prefix, labels):
    workspace = repository_key(root)
    if not database_path(root).is_file():
        raise ValueError("No analytics database.")
    with analytics_connection(root) as (_, db):
        task, replies = task_replies(db, workspace, prefix)
        if len({position for position, _ in labels}) != len(labels):
            raise ValueError("Specify each reply number once.")
        changed = 0
        for position, model in labels:
            if not 1 <= position <= len(replies) or not matches(MODEL, model):
                raise ValueError("Invalid reply number or model label.")
            reply, existing, _, _ = replies[position - 1]
            if existing is not None and existing != model:
                raise AnalyticsConflict(f"Reply {position} already has a different model label.")
            changed += complete_model(db, workspace, task, reply, model, "manual", datetime.now(timezone.utc))
    return changed


def show_task(root, prefix):
    path = database_path(root)
    if not path.is_file():
        raise ValueError("No analytics database.")
    with analytics_reader(path) as (db, version):
        if version < 3:
            raise ValueError("Task analytics requires schema 3 or newer.")
        task, replies = task_replies(db, repository_key(root), prefix)
    print(f"Task {task}")
    print("Reply | Model | Type | First observed (UTC)")
    for position, (_, model, kind, started_at) in enumerate(replies, 1):
        print(f"{position} | {model or 'unknown'} | {kind} | {started_at}")

def record_activity(root, request):
    fields = {"task_id", "event_id", "kind", "at", "reply_id", "model", "model_source"}
    if "source" in request:
        fields.add("source")
    exact_fields(request, fields)
    source = request.get("source", SOURCE)
    if source not in (SOURCE, CLAUDE_SOURCE):
        raise ValueError("Invalid analytics source.")
    provider = "claude" if source == CLAUDE_SOURCE else "chatgpt"
    model_pattern = CLAUDE_MODEL if source == CLAUDE_SOURCE else MODEL
    task, event_id, kind = (request[key] for key in ("task_id", "event_id", "kind"))
    reply, model, model_source = (request[key] for key in ("reply_id", "model", "model_source"))
    if not matches(KEY, task) or not matches(EVENT_ID, event_id) or not isinstance(kind, str) or kind not in KINDS:
        raise ValueError("Invalid analytics event identifier or kind.")
    is_reply = kind in REPLY_KINDS
    if reply is not None and not matches(REPLY_ID, reply):
        raise ValueError("Invalid analytics reply identifier.")
    if is_reply and (reply is None or event_id != "reply:" + reply):
        raise ValueError("Expected a stable reply identifier.")
    if model is not None and (not is_reply or not matches(model_pattern, model) or model_source not in ("manual", "response")):
        raise ValueError("Invalid analytics model label.")
    if model is None and model_source is not None:
        raise ValueError("Model observation source requires a model label.")
    raw_time = request["at"]
    if not isinstance(raw_time, str) or not re.fullmatch(r"20\d\d-\d\d-\d\dT\d\d:\d\d:\d\d\.\d{3}Z", raw_time):
        raise ValueError("Expected a UTC observation timestamp.")
    try:
        occurred_at = datetime.fromisoformat(raw_time).astimezone(timezone.utc)
    except ValueError:
        raise ValueError("Invalid analytics timestamp.") from None

    workspace = repository_key(root)
    with analytics_connection(root) as (_, db):
        saved_task = db.execute(
            "SELECT 1 FROM analytics_tasks WHERE workspace_id=? AND task_id=?", (workspace, task),
        ).fetchone()
        # Another provider may participate only after an explicitly accepted handoff.
        other = db.execute(
            "SELECT 1 FROM analytics_events WHERE workspace_id=? AND task_id=? AND source!=? LIMIT 1",
            (workspace, task, source),
        ).fetchone()
        own = db.execute(
            "SELECT 1 FROM analytics_events WHERE workspace_id=? AND task_id=? AND source=? LIMIT 1",
            (workspace, task, source),
        ).fetchone()
        if other is not None and own is None:
            raise AnalyticsConflict("Task identifier already belongs to a different source.")
        if saved_task is None:
            record_task(db, workspace_id=workspace, task_id=task, started_at=occurred_at)
        if is_reply:
            previous = db.execute(
                """SELECT task_id FROM analytics_invocations WHERE workspace_id=? AND source=? AND source_id=?""",
                (workspace, source, reply),
            ).fetchone()
            if previous is not None and previous["task_id"] != task:
                raise AnalyticsConflict("Reply identifier already belongs to a different task.")
            if previous is None:
                earlier = db.execute(
                    "SELECT 1 FROM analytics_invocations WHERE workspace_id=? AND task_id=? LIMIT 1",
                    (workspace, task),
                ).fetchone()
                record_invocation(db, workspace_id=workspace, task_id=task, source=source, source_id=reply,
                                  started_at=occurred_at, provider=provider, model=model)
                if earlier is not None:
                    record_event(db, workspace_id=workspace, task_id=task, source=source,
                                 source_id="followup:" + reply, kind="followup_reply_observed",
                                 occurred_at=occurred_at, invocation_source=source, invocation_id=reply)
                if model is not None:
                    record_event(db, workspace_id=workspace, task_id=task, source=source,
                                 source_id="label:" + reply, kind="model_label_" + model_source,
                                 occurred_at=occurred_at, invocation_source=source, invocation_id=reply)
        recorded = db.execute(
            """SELECT task_id, kind, invocation_id FROM analytics_events
               WHERE workspace_id=? AND source=? AND source_id=?""", (workspace, source, event_id),
        ).fetchone()
        if recorded is not None:
            if tuple(recorded) != (task, kind, reply):
                raise AnalyticsConflict("Conflicting analytics event replay.")
            if is_reply and model is not None:
                complete_model(db, workspace, task, reply, model, model_source, occurred_at, source)
            return {"recorded": False}
        recorded = record_event(db, workspace_id=workspace, task_id=task, source=source, source_id=event_id,
                                kind=kind, occurred_at=occurred_at, invocation_source=source if reply else None,
                                invocation_id=reply)
    return {"recorded": recorded}


def authorize_handoff(root, task, context_id, source, target, accept=False):
    """Only a recorded task/snapshot association can authorize another provider."""
    if not matches(KEY, task) or not matches(KEY, context_id) or {source, target} != {SOURCE, CLAUDE_SOURCE}:
        raise ValueError("Invalid handoff identity.")
    workspace = repository_key(root)
    with analytics_connection(root) as (_, db):
        evidence = db.execute(
            """SELECT 1 FROM analytics_events WHERE workspace_id=? AND task_id=? AND source=?
               AND ((source_id=? AND kind='context_prepared') OR
                    (source_id=? AND kind='supplement_attached') OR
                    (source_id=? AND kind='handoff_accepted')) LIMIT 1""",
            (workspace, task, source, "context:" + context_id, "attached:" + context_id, "handoff:" + context_id),
        ).fetchone()
        if evidence is None:
            raise ValueError("Task and context are not linked to the sending provider.")
        if accept:
            event_id = "handoff:" + context_id
            existing = db.execute(
                "SELECT task_id, kind FROM analytics_events WHERE workspace_id=? AND source=? AND source_id=?",
                (workspace, target, event_id),
            ).fetchone()
            if existing is not None:
                if tuple(existing) != (task, "handoff_accepted"):
                    raise ValueError("Conflicting handoff identity.")
            else:
                record_event(db, workspace_id=workspace, task_id=task, source=target, source_id=event_id,
                             kind="handoff_accepted", occurred_at=datetime.now(timezone.utc))


def show_activity(root):
    """Read aggregate activity for the current workspace."""
    path = database_path(root)
    if not path.exists():
        print("No analytics database.")
        return
    workspace = repository_key(root)
    with analytics_reader(path) as (db, version):
        if version < 3:
            print("Task analytics requires schema 3 or newer.")
            return
        print("Tasks:", db.execute("SELECT COUNT(*) FROM analytics_tasks WHERE workspace_id=?", (workspace,)).fetchone()[0])
        print("Observed model replies")
        for provider, model, total in db.execute(
            """SELECT provider, model, COUNT(*) FROM analytics_invocations
               WHERE workspace_id=? GROUP BY provider, model ORDER BY provider, model""", (workspace,),
        ):
            print(f"{provider or 'unknown'} | {model or 'unknown'} | {total}")
        print("Events")
        for kind, total in db.execute(
            """SELECT kind, COUNT(*) FROM analytics_events
               WHERE workspace_id=? GROUP BY kind ORDER BY kind""", (workspace,),
        ):
            print(f"{kind} | {total}")


if __name__ == "__main__":
    from ..repository import workspace_root

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--task", help="List recorded replies for this task ID or unique prefix.")
    parser.add_argument("--label", nargs=2, action="append", metavar=("REPLY", "MODEL"),
                        help="Fill a missing model for the numbered reply. Repeat to label multiple replies.")
    args = parser.parse_args()
    if args.label and not args.task:
        parser.error("--label requires --task.")
    try:
        root = workspace_root()
        if args.label:
            labels = [(int(position), model) for position, model in args.label]
            print(f"Filled model labels: {label_task(root, args.task, labels)}")
        if args.task:
            show_task(root, args.task)
        else:
            show_activity(root)
    except (OSError, sqlite3.Error, ValueError) as error:
        parser.exit(2, f"{error}\n")
