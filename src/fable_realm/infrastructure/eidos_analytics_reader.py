"""Read aggregate developer analytics without making live Codex requests."""

from dataclasses import dataclass
import sqlite3

try:
    from tools.eidos.analytics.database import DELIVERY_SCHEMA_VERSION, analytics_reader, database_path, codex_scope
    from tools.eidos.history import repository_key
    from tools.eidos.analytics.reports import delivery_summary, token_rows
except ImportError:
    analytics_reader = None


READ_ERRORS = (OSError, ValueError, sqlite3.Error)


@dataclass(frozen=True)
class AnalyticsSnapshot:
    schema_version: int
    deliveries: list | None
    delivery_history_available: bool
    tokens: list
    limits: list


def latest_limits(connection, workspace):
    """Return one observed row per limit and slot within the imported project."""
    return connection.execute(
        f"""WITH observations AS (
               SELECT u.limit_id, u.slot, u.plan, u.window_minutes, u.used_percent,
                      u.captured_at, u.resets_at,
                      ROW_NUMBER() OVER (
                          PARTITION BY u.limit_id, u.slot
                          ORDER BY u.captured_at DESC, u.session_id DESC, u.source_offset DESC
                      ) AS rank
               FROM usage_snapshots u JOIN ai_sessions s ON s.session_id = u.session_id
               WHERE {codex_scope(connection)} = ?
           )
           SELECT limit_id, slot, plan, window_minutes, used_percent, captured_at, resets_at
           FROM observations WHERE rank = 1
           ORDER BY limit_id, slot""",
        (workspace,),
    ).fetchall()


def read_limit_observations(root):
    path = database_path(root)
    if not path.exists():
        return []
    with analytics_reader(path) as (connection, _):
        return latest_limits(connection, repository_key(root))


def read_analytics(root, lower, upper):
    path = database_path(root)
    if not path.exists():
        return None

    with analytics_reader(path) as (connection, version):
        tokens = token_rows(connection, repository_key(root), "model", lower, upper, include_latest=True)
        limits = latest_limits(connection, repository_key(root))
        deliveries = None
        history_available = True
        if version >= DELIVERY_SCHEMA_VERSION:
            deliveries, history_available = delivery_summary(connection, root, "category", lower, upper)
    return AnalyticsSnapshot(version, deliveries, history_available, tokens, limits)
