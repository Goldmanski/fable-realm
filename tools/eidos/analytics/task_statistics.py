"""Read a workspace-scoped view of a single analytics task."""
from .activity import KEY, matches
from .database import TASK_SCHEMA_VERSION, analytics_reader, database_path
from ..history import repository_key
from ..package import exact_fields


def task_statistics(root, request):
    exact_fields(request, {"task_id"})
    task = request["task_id"]
    if not matches(KEY, task):
        raise ValueError("Invalid analytics task ID.")
    path = database_path(root)
    if not path.is_file():
        return {"task_id": task, "found": False}
    scope = repository_key(root), task
    with analytics_reader(path) as (db, version):
        if version < TASK_SCHEMA_VERSION:
            raise ValueError("Task analytics requires schema 3 or newer.")
        if db.execute("SELECT 1 FROM analytics_tasks WHERE workspace_id=? AND task_id=?", scope).fetchone() is None:
            return {"task_id": task, "found": False}

        models = db.execute(
            """SELECT provider, model, COUNT(*) FROM analytics_invocations
               WHERE workspace_id=? AND task_id=? GROUP BY provider, model ORDER BY provider, model""", scope,
        ).fetchall()
        events = dict(db.execute(
            """SELECT kind, COUNT(*) FROM analytics_events
               WHERE workspace_id=? AND task_id=? GROUP BY kind""", scope,
        ))
        # A later report may replace a previous snapshot for the same invocation.
        # Keep one latest reported observation. Never mix in estimates or simulation.
        reported = db.execute(
            """WITH latest AS (
                   SELECT m.input_tokens, m.output_tokens, m.total_tokens,
                          ROW_NUMBER() OVER (
                              PARTITION BY i.source, i.source_id
                              ORDER BY m.captured_at DESC, m.source DESC, m.source_id DESC
                          ) AS rank
                   FROM analytics_invocations i JOIN analytics_token_measurements m
                     ON m.workspace_id=i.workspace_id AND m.invocation_source=i.source
                    AND m.invocation_id=i.source_id
                   WHERE i.workspace_id=? AND i.task_id=? AND m.provenance='reported'
               )
               SELECT COUNT(*), SUM(input_tokens), COUNT(input_tokens),
                      SUM(output_tokens), COUNT(output_tokens), SUM(total_tokens), COUNT(total_tokens)
               FROM latest WHERE rank=1""", scope,
        ).fetchone()
    observations, input_tokens, input_count, output_tokens, output_count, total_tokens, total_count = reported
    return {
        "task_id": task, "found": True,
        "responses": events.get("reply_draft", 0) + events.get("reply_context_request", 0),
        "invocations": sum(row[2] for row in models),
        "models": [{"provider": provider, "model": model, "count": count} for provider, model, count in models],
        "events": events,
        "reported": {
            "observations": observations,
            "input": {"tokens": input_tokens, "count": input_count},
            "output": {"tokens": output_tokens, "count": output_count},
            "total": {"tokens": total_tokens, "count": total_count},
        },
    }
