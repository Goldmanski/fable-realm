"""Read the EIDOS dashboard from one local SQLite snapshot."""

from collections import defaultdict
from dataclasses import dataclass
from datetime import datetime, time, timedelta, timezone

from . import eidos_analytics_reader as reader

try:
    from tools.eidos.analytics.database import (DELIVERY_SCHEMA_VERSION, TASK_SCHEMA_VERSION, codex_scope,
                                                unverified_codex_sessions)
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
    comparisons: list | None = None
    unverified_codex: int = 0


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


def inventory(db, schema, workspace, bounds, *, include_codex=True):
    tables = [
        ("ai_sessions", "Codex sessions", "", codex_scope(db, "t"), workspace, "t.started_at"),
        ("ai_turns", "Codex turns", "JOIN ai_sessions s USING (session_id)", codex_scope(db), workspace, "t.started_at"),
        ("token_samples", "Codex token samples", "JOIN ai_sessions s USING (session_id)", codex_scope(db), workspace, "t.captured_at"),
        ("usage_snapshots", "Codex limit observations", "JOIN ai_sessions s USING (session_id)", codex_scope(db), workspace, "t.captured_at"),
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
                       "JOIN ai_sessions s USING (session_id)", codex_scope(db), workspace, "s.started_at"))

    return [
        (label, db.execute(f"SELECT COUNT(*) FROM {table} t {join} WHERE {scope}=?",
                           (identity,)).fetchone()[0],
         db.execute(f"""SELECT COUNT(*) FROM {table} t {join}
                        WHERE {scope}=? AND {date_clause(stamp)}""", (identity, *bounds)).fetchone()[0])
        for table, label, join, scope, identity, stamp in tables
    ]


def codex_tokens(db, workspace, bounds):
    return db.execute(
        f"""SELECT t.model, COUNT(*), COUNT(t.total_tokens), SUM(t.input_tokens), SUM(t.cached_input_tokens),
                   SUM(t.output_tokens), SUM(t.reasoning_output_tokens), SUM(t.total_tokens),
                   COUNT(CASE WHEN t.quality='coverage_gap' THEN 1 END),
                   COUNT(CASE WHEN t.quality='counter_reset' THEN 1 END), MAX(t.captured_at)
            FROM token_samples t JOIN ai_sessions s USING(session_id)
            WHERE {codex_scope(db)}=? AND {date_clause('t.captured_at')} GROUP BY t.model ORDER BY t.model""",
        (workspace, *bounds),
    ).fetchall()


def delivery_details(db, root, workspace, bounds):
    entries = db.execute(
        f"""SELECT run_id, category, method, baseline_bytes, package_bytes,
                   tokenizer, baseline_tokens, package_tokens, update_id, applied_at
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
    comparisons = []
    for run, category, method, baseline, package, tokenizer, script_tokens, package_tokens, update, applied_at in entries:
        totals = deliveries[category, method]
        totals[0] += 1
        totals[1] += baseline
        totals[2] += package
        state = states.get(run)
        totals[3] += state == "rolled_back"
        totals[4] += state is None
        comparable = (bool(tokenizer) and type(script_tokens) is int and type(package_tokens) is int
                      and min(script_tokens, package_tokens) >= 0)
        comparisons.append((update, applied_at, method, tokenizer if comparable else None,
                            script_tokens if comparable else None, package_tokens if comparable else None))
        if comparable:
            tokens = estimates[method, tokenizer]
            tokens[0] += 1
            tokens[1] += script_tokens
            tokens[2] += package_tokens
    return ([(*key, *row) for key, row in deliveries.items()], history_available,
            [(*key, *value) for key, value in sorted(estimates.items())], comparisons)


def reported_invocation_tokens(db, workspace, bounds, source=None, *, by_model=False):
    """Use one latest reported observation per invocation for totals or model rows."""
    columns = ("s.model, COUNT(*), COUNT(r.total_tokens), SUM(r.input_tokens), "
               "SUM(r.output_tokens), SUM(r.total_tokens)" if by_model else
               "COUNT(*), COUNT(r.total_tokens), SUM(r.input_tokens), SUM(r.output_tokens), SUM(r.total_tokens)")
    grouping = "GROUP BY s.model ORDER BY s.model" if by_model else ""
    rows = db.execute(
        f"""WITH scoped AS (
                SELECT source, source_id, model FROM analytics_invocations
                WHERE workspace_id=? AND {date_clause('started_at')} AND (? IS NULL OR source=?)
            ), ranked AS (
                SELECT i.source, i.source_id, m.input_tokens, m.output_tokens, m.total_tokens,
                       ROW_NUMBER() OVER (PARTITION BY i.source,i.source_id
                           ORDER BY m.captured_at DESC,m.source DESC,m.source_id DESC) AS position
                FROM scoped i JOIN analytics_token_measurements m
                  ON m.workspace_id=? AND m.invocation_source=i.source AND m.invocation_id=i.source_id
                WHERE m.provenance='reported' AND {date_clause('m.captured_at')}
            )
            SELECT {columns} FROM scoped s
            LEFT JOIN ranked r ON r.source=s.source AND r.source_id=s.source_id AND r.position=1
            {grouping}""", (workspace, *bounds, source, source, workspace, *bounds),
    )
    return rows.fetchall() if by_model else rows.fetchone()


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
        validation = db.execute(
            f"""SELECT COUNT(DISTINCT CASE WHEN kind IN
                        ('preview_passed','preview_rejected','preview_unavailable') THEN task_id END),
                       COUNT(DISTINCT CASE WHEN kind IN
                        ('build_passed','build_rejected','build_unavailable') THEN task_id END)
                FROM analytics_events WHERE workspace_id=? AND source=? AND {date_clause('occurred_at')}""",
            scope,
        ).fetchone()
        providers[provider] = {
            "tasks": tasks, "events": events, "models": models,
            "reported": reported_invocation_tokens(db, workspace, bounds, source),
            "usage": reported_invocation_tokens(db, workspace, bounds, source, by_model=True),
            "validation": validation,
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
        records = inventory(db, schema, workspace, bounds, include_codex=include_codex)
        deliveries, history, estimates, comparisons = (None, True, None, None)
        if schema >= DELIVERY_SCHEMA_VERSION:
            deliveries, history, estimates, comparisons = delivery_details(db, root, workspace, bounds)
        reported = None if schema < TASK_SCHEMA_VERSION else reported_invocation_tokens(db, workspace, bounds)
        providers = None if schema < TASK_SCHEMA_VERSION else provider_activity(db, workspace, bounds)
        tokens = codex_tokens(db, workspace, bounds) if include_codex else []
        limits = reader.latest_limits(db, workspace) if include_codex else []
        unverified = unverified_codex_sessions(db, root.name) if include_codex else 0
        return Dashboard(schema, records, deliveries, history, estimates, tokens, reported, limits, providers, comparisons, unverified)
