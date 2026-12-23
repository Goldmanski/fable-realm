"""Read-only, evidence-limited model advice for EIDOS tasks."""
from collections import defaultdict
from datetime import date, timedelta

from tools.eidos.analytics.database import TASK_SCHEMA_VERSION, analytics_reader, database_path
from tools.eidos.history import repository_key
from .eidos_history_dashboard import local_day_bounds


SCOPES = (
    "Small / clearly defined change",
    "Complex / risky change",
    "Not sure",
)
MIN_BUILD_TASKS = 10
MIN_RATE_GAP = 0.25


def summarize(db, workspace, bounds):
    """Count complete single-model labels only, once per task, not per event."""
    tasks = db.execute(
        """WITH scoped AS (
               SELECT t.task_id FROM analytics_tasks t
               WHERE t.workspace_id=? AND substr(t.started_at,1,19)>=? AND substr(t.started_at,1,19)<?
                 AND (EXISTS (SELECT 1 FROM analytics_events e
                              WHERE e.workspace_id=t.workspace_id AND e.task_id=t.task_id
                                AND e.source='chrome-chatgpt')
                      OR EXISTS (SELECT 1 FROM analytics_invocations i
                                 WHERE i.workspace_id=t.workspace_id AND i.task_id=t.task_id
                                   AND i.provider='chatgpt' AND i.source='chrome-chatgpt'))
           ), models AS (
               SELECT i.task_id, MIN(model) AS model, COUNT(*) AS replies,
                      COUNT(DISTINCT model) AS variants, COUNT(model) AS labeled
               FROM analytics_invocations i JOIN scoped s ON s.task_id=i.task_id
               WHERE i.workspace_id=? AND i.provider='chatgpt' AND i.source='chrome-chatgpt'
               GROUP BY i.task_id
           ), events AS (
               SELECT e.task_id,
                      SUM(CASE WHEN kind='build_passed' THEN 1 ELSE 0 END) AS passed,
                      SUM(CASE WHEN kind IN ('build_passed','build_rejected') THEN 1 ELSE 0 END) AS builds,
                      SUM(CASE WHEN kind IN ('preview_rejected','build_rejected','validation_input_invalid')
                               THEN 1 ELSE 0 END) AS rejected,
                      SUM(CASE WHEN kind='supplement_prepared' THEN 1 ELSE 0 END) AS supplements
               FROM analytics_events e JOIN scoped s ON s.task_id=e.task_id
               WHERE e.workspace_id=? AND e.source='chrome-chatgpt'
               GROUP BY e.task_id
           )
           SELECT m.model, m.replies, m.variants, m.labeled,
                  COALESCE(e.passed,0), COALESCE(e.builds,0),
                  COALESCE(e.rejected,0), COALESCE(e.supplements,0)
           FROM scoped s LEFT JOIN models m USING(task_id)
                         LEFT JOIN events e USING(task_id)""",
        (workspace, *bounds, workspace, workspace),
    ).fetchall()
    results = defaultdict(lambda: {"tasks": 0, "build_tasks": 0, "passed": 0,
                                  "clean": 0, "replies": 0, "supplements": 0,
                                  "rejections": 0})
    excluded = 0
    for model, replies, variants, labeled, passed, builds, rejected, supplements in tasks:
        if variants != 1 or replies != labeled or model in (None, "auto"):
            excluded += 1
            continue
        row = results[model]
        row["tasks"] += 1
        row["build_tasks"] += bool(builds)
        row["passed"] += bool(passed)
        row["clean"] += bool(passed and not rejected)
        row["replies"] += replies
        row["supplements"] += supplements
        row["rejections"] += rejected
    return dict(results), excluded


def recommend(scope, results):
    if scope not in SCOPES:
        raise ValueError("Choose a task scope.")
    if scope != SCOPES[0]:
        return "Thinking", "Scope-based advice: uncertainty or higher risk calls for deeper reasoning."
    instant, thinking = results.get("instant"), results.get("thinking")
    if not instant or not thinking or min(instant["build_tasks"], thinking["build_tasks"]) < MIN_BUILD_TASKS:
        return "Instant", "Scope-based starting point. Not enough comparable model-label history for a historical recommendation."
    instant_rate = instant["clean"] / instant["build_tasks"]
    thinking_rate = thinking["clean"] / thinking["build_tasks"]
    if thinking_rate - instant_rate >= MIN_RATE_GAP:
        return "Thinking", "Historical signal: Thinking has a substantially higher clean-build rate in recorded tasks."
    return "Instant", "Historical signal does not justify moving a small task to Thinking."


def read_history(root, today=None):
    today = today or date.today()
    first = today - timedelta(days=29)
    path = database_path(root)
    if not path.is_file():
        return {}, 0, False
    with analytics_reader(path) as (db, version):
        if version < TASK_SCHEMA_VERSION:
            return {}, 0, False
        results, excluded = summarize(db, repository_key(root), local_day_bounds(first, today))
    return results, excluded, True


def report(scope, results, excluded, available):
    model, reason = recommend(scope, results)
    sections = [(f"Suggested model: {model}", [reason,
                 "Advisory only. You choose the model in ChatGPT."]),
                ("ChatGPT history · last 30 local days", [
                    f"Excluded tasks with missing, mixed or automatic model labels: {excluded}.",
                    f"Historical rule: at least {MIN_BUILD_TASKS} tasks with a build result per mode; "
                    f"{MIN_RATE_GAP:.0%} clean-build rate advantage for Thinking.",
                    "Only ChatGPT tasks in the active workspace are considered. Claude activity is in Analytics.",
                    "Task types are not recorded; this is observational, not a controlled comparison.",
                    "A passed build is package validation, not a functional test."
                ])]
    if not available:
        sections.append(("History unavailable", ["No task analytics database or supported schema."]))
    elif not results:
        sections.append(("No eligible tasks", ["Use EIDOS normally to collect observations."]))
    for label, item in sorted(results.items()):
        total, builds = item["tasks"], item["build_tasks"]
        clean = f'{item["clean"]}/{builds} ({item["clean"]/builds:.0%})' if builds else "N/A"
        sections.append((label, [
            f"Tasks: {total}  |  With build outcome: {builds}",
            f'Any build passed: {item["passed"]}/{builds}' if builds else "Any build passed: N/A",
            f"Clean build (no recorded rejection): {clean}",
            f'Replies: {item["replies"]}  |  Extra ZIPs prepared: {item["supplements"]}  |  Rejections: {item["rejections"]}',
        ]))
    return sections
