"""Store task analytics observed by local adapters.

Writers use analytics_connection for migration, foreign keys and transactions.
Sources supply stable identifiers. A replay must carry the same data.
"""
from datetime import datetime, timezone


class AnalyticsConflict(ValueError):
    """The source reused an identifier with different data."""


def identifier(value, *, optional=False):
    if value is None and optional:
        return None
    if not isinstance(value, str) or not value or len(value) > 200 or value != value.strip():
        raise ValueError("Expected a non-empty analytics identifier of at most 200 characters.")
    if any(not char.isprintable() for char in value):
        raise ValueError("Analytics identifiers cannot contain control characters.")
    return value


def utc_timestamp(value):
    if not isinstance(value, datetime) or value.utcoffset() is None:
        raise ValueError("Analytics timestamps must include a time zone.")
    return value.astimezone(timezone.utc).isoformat(timespec="microseconds")


def token_count(value):
    if value is not None and (type(value) is not int or not 0 <= value < 2**63):
        raise ValueError("A token count must be a non-negative SQLite integer or None.")
    return value


def insert_observation(db, table, keys, values):
    """Return True for a new observation, False for an identical replay."""
    fields = (*keys, *values)
    params = (*keys.values(), *values.values())
    columns = ", ".join(fields)
    primary = ", ".join(keys)
    placeholders = ", ".join("?" for _ in fields)
    # Identifiers here come only from the fixed dictionaries in this module.
    cursor = db.execute(
        f"INSERT INTO {table} ({columns}) VALUES ({placeholders}) ON CONFLICT ({primary}) DO NOTHING",
        params,
    )
    if cursor.rowcount == 1:
        return True
    predicate = " AND ".join(f"{key} = ?" for key in keys)
    saved = db.execute(f"SELECT {columns} FROM {table} WHERE {predicate}", tuple(keys.values())).fetchone()
    if tuple(saved) != params:
        raise AnalyticsConflict(f"Conflicting replay in {table}.")
    return False


def source_key(workspace_id, source, source_id):
    return {"workspace_id": identifier(workspace_id), "source": identifier(source), "source_id": identifier(source_id)}


def record_task(db, *, workspace_id, task_id, started_at):
    return insert_observation(
        db, "analytics_tasks", {"workspace_id": identifier(workspace_id), "task_id": identifier(task_id)},
        {"started_at": utc_timestamp(started_at)},
    )


def record_invocation(db, *, workspace_id, task_id, source, source_id, started_at, provider=None, model=None):
    return insert_observation(
        db, "analytics_invocations", source_key(workspace_id, source, source_id),
        {"task_id": identifier(task_id), "provider": identifier(provider, optional=True),
         "model": identifier(model, optional=True), "started_at": utc_timestamp(started_at)},
    )


def record_event(db, *, workspace_id, task_id, source, source_id, kind, occurred_at,
                 invocation_source=None, invocation_id=None):
    return insert_observation(
        db, "analytics_events", source_key(workspace_id, source, source_id),
        {"task_id": identifier(task_id), "invocation_source": identifier(invocation_source, optional=True),
         "invocation_id": identifier(invocation_id, optional=True), "kind": identifier(kind),
         "occurred_at": utc_timestamp(occurred_at)},
    )


def record_token_measurement(db, *, workspace_id, source, source_id, invocation_source, invocation_id,
                             captured_at, provenance, method, input_tokens=None, output_tokens=None,
                             total_tokens=None):
    return insert_observation(
        db, "analytics_token_measurements", source_key(workspace_id, source, source_id),
        {"invocation_source": identifier(invocation_source), "invocation_id": identifier(invocation_id),
         "captured_at": utc_timestamp(captured_at), "provenance": identifier(provenance),
         "method": identifier(method), "input_tokens": token_count(input_tokens),
         "output_tokens": token_count(output_tokens), "total_tokens": token_count(total_tokens)},
    )
