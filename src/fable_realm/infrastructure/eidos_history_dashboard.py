"""Read the EIDOS dashboard from one local SQLite snapshot."""

from collections import defaultdict
from dataclasses import dataclass
from datetime import datetime, time, timedelta, timezone

from . import eidos_analytics_reader as reader

try:
    from tools.eidos.analytics.database import DELIVERY_SCHEMA_VERSION, TASK_SCHEMA_VERSION
    from tools.eidos.analytics.reports import delivery_states
    from tools.eidos.history import repository_key
except ImportError:
    # Production builds without the local EIDOS tools use the existing unavailable state.
    pass


@dataclass(frozen=True)
class Dashboard:
    schema_version: int
    records: list
    deliveries: list | None
    delivery_history_available: bool
    estimates: list | None
    tokens: list
    reported: tuple | None
    limits: list
    providers: dict | None = None


def local_day_bounds(start, end, zone=None):
    if start > end:
        raise ValueError("The start date must not be after the end date.")
    if end == end.max:
        raise ValueError("Choose an earlier end date.")
    boundaries = []
    for day in (start, end + timedelta(days=1)):
        boundary = datetime.combine(day, time.min, tzinfo=zone).astimezone(timezone.utc)
        boundaries.append(boundary.strftime("%Y-%m-%dT%H:%M:%S"))
    return tuple(boundaries)


def date_clause(column):
    # Stored analytics timestamps are UTC. Compare integral seconds to avoid
    # rounding across midnight when the source includes fractional seconds.
    return f"substr({column},1,19) >= ? AND substr({column},1,19) < ?"


def inventory(db, schema, project, workspace, bounds, *, include_codex=True):
    tables = [
        ("ai_sessions", "Codex sessions", "", "t.project", project, "t.started_at"),
        ("ai_turns", "Codex turns", "JOIN ai_sessions s USING (session_id)", "s.project", project, "t.started_at"),
        ("token_samples", "Codex token samples", "JOIN ai_sessions s USING (session_id)", "s.project", project, "t.captured_at"),
        ("usage_snapshots", "Codex limit observations", "JOIN ai_sessions s USING (session_id)", "s.project", project, "t.captured_at"),
    ]
    if not include_codex:
        tables.clear()
    if schema >= DELIVERY_SCHEMA_VERSION:
        tables.append(("delivery_metrics", "Delivery measurements", "", "t.repository_id", workspace, "t.applied_at"))
    if schema >= TASK_SCHEMA_VERSION:
        for table, label, date in (
            ("analytics_tasks", "EIDOS tasks", "started_at"),
            ("analytics_invocations", "Model invocations", "started_at"),
            ("analytics_events", "Task events", "occurred_at"),
            ("analytics_token_measurements", "Invocation token observations", "captured_at"),
        ):
            tables.append((table, label, "", "t.workspace_id", workspace, "t." + date))
    if schema >= 4 and include_codex:
        tables.append(("analytics_unclassified_sessions", "Unclassified session markers",
                       "JOIN ai_sessions s USING (session_id)", "s.project", project, "s.started_at"))

    return [
        (label, db.execute(f"SELECT COUNT(*) FROM {table} t {join} WHERE {scope}=?",
                           (identity,)).fetchone()[0],
         db.execute(f"""SELECT COUNT(*) FROM {table} t {join}
                        WHERE {scope}=? AND {date_clause(stamp)}""", (identity, *bounds)).fetchone()[0])
        for table, label, join, scope, identity, stamp in tables
    ]


def codex_tokens(db, project, bounds):
    return db.execute(
        f"""SELECT t.model, COUNT(*), COUNT(t.total_tokens), SUM(t.input_tokens), SUM(t.cached_input_tokens),
                   SUM(t.output_tokens), SUM(t.reasoning_output_tokens), SUM(t.total_tokens),
                   COUNT(CASE WHEN t.quality='coverage_gap' THEN 1 END),
                   COUNT(CASE WHEN t.quality='counter_reset' THEN 1 END), MAX(t.captured_at)
            FROM token_samples t JOIN ai_sessions s USING(session_id)
            WHERE s.project=? AND {date_clause('t.captured_at')} GROUP BY t.model ORDER BY t.model""",
        (project, *bounds),
    ).fetchall()


def delivery_details(db, root, workspace, bounds):
    entries = db.execute(
        f"""SELECT run_id, category, method, baseline_bytes, package_bytes,
                   tokenizer, baseline_tokens, package_tokens
            FROM delivery_metrics WHERE repository_id=? AND {date_clause('applied_at')}
            ORDER BY category, method, run_id""", (workspace, *bounds),
    ).fetchall()
    try:
        states = delivery_states(root) if entries else {}
        history_available = True
    except (OSError, ValueError):
        states = {}
        history_available = False
    deliveries = defaultdict(lambda: [0, 0, 0, 0, 0])
    estimates = defaultdict(lambda: [0, 0, 0])
    for run, category, method, baseline, package, tokenizer, script_tokens, package_tokens in entries:
        totals = deliveries[category, method]
        totals[0] += 1
        totals[1] += baseline
        totals[2] += package
        state = states.get(run)
        totals[3] += state == "rolled_back"
        totals[4] += state is None
        if tokenizer and type(script_tokens) is int and type(package_tokens) is int and min(script_tokens, package_tokens) >= 0:
            tokens = estimates[method, tokenizer]
            tokens[0] += 1
            tokens[1] += script_tokens
            tokens[2] += package_tokens
    return ([(*key, *row) for key, row in deliveries.items()], history_available,
            [(*key, *value) for key, value in sorted(estimates.items())])


def reported_invocation_tokens(db, workspace, bounds, source=None):
    return db.execute(
        f"""WITH scoped AS (
                SELECT source, source_id FROM analytics_invocations
                WHERE workspace_id=? AND {date_clause('started_at')} AND (? IS NULL OR source=?)
            ), ranked AS (
                SELECT m.input_tokens, m.output_tokens, m.total_tokens,
                       ROW_NUMBER() OVER (PARTITION BY i.source,i.source_id
                           ORDER BY m.captured_at DESC,m.source DESC,m.source_id DESC) AS position
                FROM scoped i JOIN analytics_token_measurements m
                  ON m.workspace_id=? AND m.invocation_source=i.source AND m.invocation_id=i.source_id
                WHERE m.provenance='reported' AND {date_clause('m.captured_at')}
            )
            SELECT (SELECT COUNT(*) FROM scoped), COUNT(total_tokens), SUM(input_tokens),
                   SUM(output_tokens), SUM(total_tokens)
            FROM ranked WHERE position=1""", (workspace, *bounds, source, source, workspace, *bounds),
    ).fetchone()


def provider_activity(db, workspace, bounds):
    """Report observed activity and measured tokens for each browser provider."""
    providers = {}
    for provider, source in (("ChatGPT", "chrome-chatgpt"), ("Claude", "chrome-claude")):
        scope = (workspace, source, *bounds)
        tasks = db.execute(
            f"""SELECT COUNT(DISTINCT task_id) FROM analytics_events
                WHERE workspace_id=? AND source=? AND {date_clause('occurred_at')}""", scope,
        ).fetchone()[0]
        events = dict(db.execute(
            f"""SELECT kind, COUNT(*) FROM analytics_events
                WHERE workspace_id=? AND source=? AND {date_clause('occurred_at')}
                GROUP BY kind""", scope,
        ))
        models = db.execute(
            f"""SELECT model, COUNT(*) FROM analytics_invocations
                WHERE workspace_id=? AND source=? AND {date_clause('started_at')}
                GROUP BY model ORDER BY model""", scope,
        ).fetchall()
        providers[provider] = {
            "tasks": tasks, "events": events, "models": models,
            "reported": reported_invocation_tokens(db, workspace, bounds, source),
        }
    return providers


def read_dashboard(root, start, end, *, zone=None, include_codex=True):
    if reader.analytics_reader is None:
        raise ValueError("EIDOS analytics is unavailable.")
    bounds = local_day_bounds(start, end, zone)
    path = reader.database_path(root)
    if not path.is_file():
        return None
    with reader.analytics_reader(path) as (db, schema):
        workspace = repository_key(root)
        records = inventory(db, schema, root.name, workspace, bounds, include_codex=include_codex)
        deliveries, history, estimates = (None, True, None)
        if schema >= DELIVERY_SCHEMA_VERSION:
            deliveries, history, estimates = delivery_details(db, root, workspace, bounds)
        reported = None if schema < TASK_SCHEMA_VERSION else reported_invocation_tokens(db, workspace, bounds)
        providers = None if schema < TASK_SCHEMA_VERSION else provider_activity(db, workspace, bounds)
        tokens = codex_tokens(db, root.name, bounds) if include_codex else []
        limits = reader.latest_limits(db, root.name) if include_codex else []
        return Dashboard(schema, records, deliveries, history, estimates, tokens, reported, limits, providers)
