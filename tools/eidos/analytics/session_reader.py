"""Import selected Codex rollout metadata using byte checkpoints."""
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import re
from uuid import UUID

from ..history import repository_key
from .database import analytics_connection

MAX_LINE = 16 * 1024 * 1024
COUNTERS = (
    "input_tokens", "cached_input_tokens", "cache_write_input_tokens",
    "output_tokens", "reasoning_output_tokens", "total_tokens",
)
LABEL = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.:+-]{0,95}")


def mapping(value):
    return value if isinstance(value, dict) else {}


def label(value):
    return value if isinstance(value, str) and LABEL.fullmatch(value) else None


def number(value):
    return value if type(value) is int and 0 <= value < 2**53 else None


def identifier(value):
    if not isinstance(value, str):
        raise ValueError("Missing or invalid session or turn identifier.")
    try:
        return str(UUID(value))
    except ValueError:
        raise ValueError("Invalid session or turn identifier.") from None


def observed_at(value):
    if not isinstance(value, str):
        raise ValueError("Missing event timestamp.")
    try:
        moment = datetime.fromisoformat(value)
        if moment.tzinfo is None:
            raise ValueError
        return moment.astimezone(timezone.utc).isoformat(timespec="microseconds")
    except (ValueError, OverflowError):
        raise ValueError("Invalid event timestamp.") from None


def reset_time(value):
    seconds = number(value)
    if seconds is None:
        return None
    try:
        return datetime.fromtimestamp(seconds, timezone.utc).isoformat(timespec="microseconds")
    except (ValueError, OSError, OverflowError):
        return None


def read_line(stream):
    raw = stream.readline(MAX_LINE + 1)
    if len(raw) > MAX_LINE:
        raise ValueError("Codex event exceeds the line limit.")
    return raw


def decode(raw, offset):
    try:
        value = json.loads(raw.decode("utf-8-sig" if offset == 0 else "utf-8"))
    except (ValueError, RecursionError):
        raise ValueError(f"Invalid complete JSONL event at byte {offset}.") from None
    if not isinstance(value, dict):
        raise ValueError(f"Expected a JSONL object at byte {offset}.")
    return value


def verify_anchor(stream, start, end, expected):
    stream.seek(start)
    raw = read_line(stream)
    if stream.tell() != end or sha256(raw).hexdigest() != expected:
        raise ValueError("Session changed or was truncated at the import checkpoint.")


def record_limits(connection, session, offset, timestamp, payload):
    limits = mapping(payload.get("rate_limits"))
    for slot in ("primary", "secondary"):
        reading = mapping(limits.get(slot))
        if not reading:
            continue
        percent = reading.get("used_percent")
        if type(percent) not in (int, float) or not 0 <= percent <= 100:
            percent = None
        connection.execute(
            "INSERT INTO usage_snapshots VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (session, offset, slot, timestamp, label(limits.get("plan_type")),
             label(limits.get("limit_id")), number(reading.get("window_minutes")),
             percent, reset_time(reading.get("resets_at"))),
        )


def record_tokens(connection, session, offset, timestamp, payload, active, tier, previous):
    info = mapping(payload.get("info"))
    total_usage = info.get("total_token_usage")
    if not isinstance(total_usage, dict):
        return previous
    current = {key: number(total_usage.get(key)) for key in COUNTERS}
    if all(value is None for value in current.values()) or current == previous:
        return previous
    last = mapping(info.get("last_token_usage"))
    last_total = number(last.get("total_tokens"))
    quality = "observed"
    deltas = []
    for key in COUNTERS:
        value = current[key]
        old = previous.get(key)
        if previous and value is not None and old is not None and value < old:
            quality = "counter_reset"
        if not previous:
            # The first available cumulative sample can contain earlier turns.
            delta = number(last.get(key))
            if value is not None and delta is not None and delta > value:
                delta = None
        elif value is not None and old is not None and value >= old:
            delta = value - old
        else:
            delta = None
        deltas.append(delta)
    if quality == "counter_reset":
        deltas = [None] * len(COUNTERS)
    elif last_total is None or current["total_tokens"] is None or (
        not previous and current["total_tokens"] != last_total
    ) or deltas[-1] != last_total:
        quality = "coverage_gap"
    if quality != "observed":
        active = None
    settings = None
    if active:
        settings = connection.execute(
            "SELECT model, effort FROM ai_turns WHERE session_id=? AND turn_id=?",
            (session, active),
        ).fetchone()
    model, effort = settings if settings else (None, None)
    reasoning = info.get("last_usage_includes_reasoning")
    connection.execute(
        """INSERT INTO token_samples VALUES
        (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (session, offset, active, timestamp, model, effort, tier, quality, *deltas,
         number(info.get("model_context_window")), number(last.get("input_tokens")),
         reasoning if type(reasoning) is bool else None),
    )
    return current


def record_turn(connection, session, active, event_type, payload, timestamp):
    raw_id = payload.get("turn_id")
    try:
        turn = identifier(raw_id)
    except ValueError:
        # Some Codex contexts use opaque, session-scoped identifiers instead of UUIDs.
        turn = label(raw_id)
        if turn is None:
            raise
    if event_type == "task_started":
        connection.execute(
            """INSERT INTO ai_turns(session_id, turn_id, started_at, status)
               VALUES (?, ?, ?, 'active') ON CONFLICT DO NOTHING""",
            (session, turn, timestamp),
        )
        return turn
    if event_type == "turn_context":
        connection.execute(
            """UPDATE ai_turns SET model=?, effort=? WHERE session_id=? AND turn_id=?""",
            (label(payload.get("model")), label(payload.get("effort")), session, turn),
        )
        return active
    status = "completed" if event_type == "task_complete" else "aborted"
    connection.execute(
        """UPDATE ai_turns SET finished_at=?, status=?, duration_ms=?, time_to_first_token_ms=?
           WHERE session_id=? AND turn_id=?""",
        (timestamp, status, number(payload.get("duration_ms")),
         number(payload.get("time_to_first_token_ms")), session, turn),
    )
    return None if turn == active else active


def collect(connection, stream, session, meta, header, workflow, project):
    state = connection.execute("SELECT * FROM ai_sessions WHERE session_id=?", (session,)).fetchone()
    if state is None:
        end = len(header)
        anchor_start = 0
        anchor = sha256(header).hexdigest()
        active, tier, previous = None, None, {}
        connection.execute(
            """INSERT INTO ai_sessions VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (session, project, label(meta.get("cli_version")), observed_at(meta.get("timestamp")),
             workflow, end, anchor_start, anchor, active, tier, "{}"),
        )
    else:
        if state["workflow"] != workflow or state["project"] != project:
            raise ValueError("Session already belongs to a different project or workflow.")
        end = state["byte_offset"]
        anchor_start = state["anchor_start"]
        anchor = state["anchor_sha256"]
        verify_anchor(stream, anchor_start, end, anchor)
        active = state["active_turn"]
        tier = state["service_tier"]
        previous = json.loads(state["counters"])

    count = 0
    partial = False
    while raw := read_line(stream):
        if not raw.endswith(b"\n"):
            partial = True
            break
        event = decode(raw, end)
        payload = mapping(event.get("payload"))
        kind = event.get("type")
        if kind == "event_msg":
            kind = payload.get("type")
        if kind in ("task_started", "task_complete", "turn_aborted", "turn_context"):
            active = record_turn(connection, session, active, kind, payload, observed_at(event.get("timestamp")))
        elif kind == "thread_settings_applied":
            tier = label(mapping(payload.get("thread_settings")).get("service_tier"))
        elif kind == "token_count":
            timestamp = observed_at(event.get("timestamp"))
            previous = record_tokens(connection, session, end, timestamp, payload, active, tier, previous)
            record_limits(connection, session, end, timestamp, payload)
        anchor_start, end = end, stream.tell()
        anchor = sha256(raw).hexdigest()
        count += 1
    verify_anchor(stream, anchor_start, end, anchor)
    connection.execute(
        """UPDATE ai_sessions SET byte_offset=?, anchor_start=?, anchor_sha256=?,
           active_turn=?, service_tier=?, counters=? WHERE session_id=?""",
        (end, anchor_start, anchor, active, tier, json.dumps(previous), session),
    )
    return count, partial


def session_header(stream):
    header = read_line(stream)
    if not header.endswith(b"\n"):
        raise ValueError("Expected complete Codex session metadata on the first line.")
    event = decode(header, 0)
    if event.get("type") != "session_meta":
        raise ValueError("Expected Codex session metadata on the first line.")
    meta = mapping(event.get("payload"))
    session = identifier(meta.get("id"))
    timestamp = observed_at(meta.get("timestamp") or event.get("timestamp"))
    cwd = meta.get("cwd")
    if not isinstance(cwd, str) or not Path(cwd).is_absolute():
        raise ValueError("Invalid Codex workspace path.")
    return header, session, {**meta, "timestamp": timestamp}, Path(cwd).resolve()


def import_session(root, source, workflow):
    """Import one session. Workflow None preserves known labels or records an unknown label."""
    if source.suffix.lower() != ".jsonl" or not source.is_file():
        raise ValueError("Select one regular Codex session JSONL file.")
    with source.open("rb") as stream:
        header, session, meta, cwd = session_header(stream)
        if cwd != root:
            raise ValueError("The selected session belongs to a different workspace.")
        with analytics_connection(root) as (db_path, connection):
            workspace = repository_key(root)
            linked = connection.execute(
                "SELECT workspace_id FROM analytics_codex_workspaces WHERE session_id=?", (session,),
            ).fetchone()
            if linked is not None and linked[0] != workspace:
                raise ValueError("Session already belongs to a different verified workspace.")
            saved = connection.execute(
                "SELECT project, workflow FROM ai_sessions WHERE session_id=?", (session,)
            ).fetchone()
            if saved is not None and saved["project"] != root.name:
                raise ValueError("Session already belongs to a different project.")
            unknown = connection.execute(
                "SELECT 1 FROM analytics_unclassified_sessions WHERE session_id=?", (session,)
            ).fetchone() is not None
            if workflow is None:
                # The original schema only accepts legacy/eidos. The marker overrides this
                # storage label for historical sessions with no verified classification.
                storage_workflow = saved["workflow"] if saved is not None else "legacy"
            else:
                storage_workflow = workflow
                if unknown:
                    connection.execute("UPDATE ai_sessions SET workflow=? WHERE session_id=?", (workflow, session))
                    connection.execute("DELETE FROM analytics_unclassified_sessions WHERE session_id=?", (session,))
            count, partial = collect(connection, stream, session, meta, header, storage_workflow, root.name)
            # The original JSONL header was checked against root and collect verified
            # the saved resume anchor. Only an explicit import can link a legacy row.
            if linked is None:
                connection.execute("INSERT INTO analytics_codex_workspaces VALUES (?, ?)", (session, workspace))
            if workflow is None and saved is None:
                connection.execute("INSERT INTO analytics_unclassified_sessions VALUES (?)", (session,))
            summary = connection.execute(
                """SELECT COUNT(*), SUM(total_tokens), COUNT(total_tokens)
                   FROM token_samples WHERE session_id=?""", (session,),
            ).fetchone()
            turns = connection.execute(
                "SELECT COUNT(*) FROM ai_turns WHERE session_id=? AND status='completed'", (session,),
            ).fetchone()[0]
    return db_path, count, partial, tuple(summary), turns
