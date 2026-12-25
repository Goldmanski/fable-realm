"""Show local analytics for the current EIDOS workspace."""
from collections import defaultdict, deque
from datetime import date
import re

from .database import DELIVERY_SCHEMA_VERSION, analytics_reader, database_path, codex_scope, unverified_codex_sessions
from ..history import local_storage, previous_runs, repository_key

GROUPS = ("total", "day", "week", "month", "category", "model")
TOKEN_COLUMNS = (
    "input_tokens", "cached_input_tokens", "output_tokens",
    "reasoning_output_tokens", "total_tokens",
)
TIME_BUCKETS = {
    "day": "substr({ts}, 1, 10)",
    "week": "date(substr({ts}, 1, 10), '-' || ((strftime('%w', substr({ts}, 1, 10)) + 6) % 7) || ' days')",
    "month": "substr({ts}, 1, 7)",
}


def period_date(value):
    if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value):
        raise ValueError("Use YYYY-MM-DD for report dates.")
    return date.fromisoformat(value).isoformat()


def delivery_states(root):
    records = dict(
        (directory.name, manifest) for directory, manifest in previous_runs(local_storage(root), repository_key(root))
        if manifest.get("repository_root") == str(root)
    )
    parents = {}
    children = defaultdict(int)
    completed = {run for run, entry in records.items() if entry["state"] == "APPLIED"}
    for run in sorted(completed):
        entry = records[run]
        parent = entry.get("reverts_run_id")
        if entry.get("kind") == "rollback" and isinstance(parent, str) and parent in completed:
            parents[run] = parent
            children[parent] += 1
    # Resolve leaves first. An active rollback disables its parent, including an earlier rollback.
    ready = deque(run for run in sorted(completed) if not children[run])
    reversed_runs = set()
    states = {}
    while ready:
        run = ready.popleft()
        states[run] = "rolled_back" if run in reversed_runs else "active"
        parent = parents.get(run)
        if parent is not None:
            if states[run] == "active":
                reversed_runs.add(parent)
            children[parent] -= 1
            if children[parent] == 0:
                ready.append(parent)
    for entry in records.values():
        if entry.get("kind") == "rollback" and entry["state"] in {"APPLYING", "RECOVERY_REQUIRED"}:
            parent = entry.get("reverts_run_id")
            visited = set()
            while isinstance(parent, str) and parent in completed and parent not in visited:
                visited.add(parent)
                states.pop(parent, None)
                parent = parents.get(parent)
    return states


def conditions(timestamp, lower, upper, scope, identity):
    clauses = [f"{scope} = ?"]
    values = [identity]
    if lower is not None:
        clauses.append(f"substr({timestamp}, 1, 10) >= ?")
        values.append(lower)
    if upper is not None:
        clauses.append(f"substr({timestamp}, 1, 10) < ?")
        values.append(upper)
    return " AND ".join(clauses), values


def group_sql(group, timestamp, dimension, expression):
    if group == dimension:
        return expression, "GROUP BY 1"
    if group in TIME_BUCKETS:
        return TIME_BUCKETS[group].format(ts=timestamp), "GROUP BY 1"
    return "'TOTAL'", ""


def token_rows(connection, workspace, group, lower, upper, *, include_latest=False):
    bucket, grouping = group_sql(group, "t.captured_at", "model", "t.model")
    where, arguments = conditions("t.captured_at", lower, upper, codex_scope(connection), workspace)
    fields = ", ".join(f"SUM(t.{field})" for field in TOKEN_COLUMNS)
    latest = ", MAX(t.captured_at)" if include_latest else ""
    return connection.execute(
        f"""SELECT {bucket}, COUNT(*), COUNT(t.total_tokens), {fields},
                   SUM(CASE WHEN t.quality = 'coverage_gap' THEN 1 ELSE 0 END),
                   SUM(CASE WHEN t.quality = 'counter_reset' THEN 1 ELSE 0 END){latest}
            FROM token_samples t JOIN ai_sessions s ON s.session_id=t.session_id
            WHERE {where}
            {grouping}
            ORDER BY 1""", arguments,
    ).fetchall()


def delivery_rows(connection, repository_id, group, lower, upper):
    bucket, _ = group_sql(group, "d.applied_at", "category", "d.category")
    where, arguments = conditions("d.applied_at", lower, upper, "d.repository_id", repository_id)
    return connection.execute(
        f"""SELECT {bucket}, d.method, COUNT(*), SUM(d.baseline_bytes), SUM(d.package_bytes),
                   SUM(delivery_state(d.run_id) = 'rolled_back'),
                   SUM(delivery_state(d.run_id) = 'unknown')
            FROM delivery_metrics d
            WHERE {where}
            GROUP BY 1, d.method
            ORDER BY 1, d.method""", arguments,
    ).fetchall()


def delivery_summary(connection, root, group, lower, upper):
    try:
        states = delivery_states(root)
        history_available = True
    except (OSError, ValueError):
        states = {}
        history_available = False
    connection.create_function("delivery_state", 1, lambda run_id: states.get(run_id, "unknown"))
    return delivery_rows(connection, repository_key(root), group, lower, upper), history_available


def count(value):
    return "N/A" if value is None else f"{value:,}"


def safe_label(value):
    if value is None:
        return "(unknown)"
    return "".join(char if char.isprintable() else ascii(char)[1:-1] for char in str(value)).replace("|", r"\x7c")


def print_tokens(rows, group):
    print("\nCodex tokens")
    if group == "category":
        print("Token samples have no category. Showing totals.")
    if not rows or rows[0][1] == 0:
        print("No token samples in this period.")
        return
    print("Group | Samples | With total | Input | Cached input | Output | Reasoning output | Total | Gaps | Resets")
    for bucket, *values in rows:
        print(" | ".join([safe_label(bucket), *(count(value) for value in values)]))


def print_deliveries(rows, group):
    print("\nDelivery sizes")
    if group == "model":
        print("Delivery records have no model. Showing totals by method.")
    if not rows:
        print("No delivery measurements in this period.")
        return
    print("Group | Method | Runs | Script bytes | JSON bytes | Saved bytes | Reduction | Rolled back | Unknown state")
    for bucket, method, runs, baseline, packed, rolled_back, unknown in rows:
        saved = baseline - packed
        reduction = f"{100 * saved / baseline:.2f}%" if baseline else "N/A"
        print(
            " | ".join([safe_label(bucket), safe_label(method), count(runs), count(baseline), count(packed),
                        count(saved), reduction, count(rolled_back), count(unknown)])
        )


def show_report(root, group, lower, upper):
    lower = period_date(lower) if lower is not None else None
    upper = period_date(upper) if upper is not None else None
    if lower is not None and upper is not None and lower >= upper:
        raise ValueError("The start date must precede the end date.")
    path = database_path(root)
    if not path.exists():
        print(f"No analytics database: {path}")
        return 0
    deliveries = []
    with analytics_reader(path) as (connection, version):
        tokens = token_rows(connection, repository_key(root), group, lower, upper)
        print(f"Same-name legacy Codex sessions excluded (unverified workspace): {unverified_codex_sessions(connection, root.name)}")
        if version >= DELIVERY_SCHEMA_VERSION:
            deliveries, history_available = delivery_summary(connection, root, group, lower, upper)
            if not history_available:
                print("Local delivery history is unavailable. Rollback states are unknown.")
    print(f"Period UTC: {lower or 'unbounded'} <= day < {upper or 'unbounded'}")
    print(f"Grouping: {group}")
    print_tokens(tokens, group)
    print_deliveries(deliveries, group)
    return 0
