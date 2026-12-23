# EIDOS 13B · Task analytics data

Schema 3 adds four tables to the existing SQLite database.

| Table | Meaning |
|---|---|
| `analytics_tasks` | One task in a workspace |
| `analytics_invocations` | One model call or observed attempt, optionally with a known provider and model |
| `analytics_events` | An observed action within a task, optionally linked to one of its invocations |
| `analytics_token_measurements` | One token observation attached to an invocation, with its source and method |

Existing session, turn, token, limit and delivery records remain in their original tables. Read-only reports support schemas 1, 2 and 3. The next analytics write migrates the database inside its transaction. To migrate explicitly from the repository root, run:

    python -m tools.eidos.analytics.database

Adapters use `repository_key(root)` as the workspace identifier and assign a stable task ID. Use `analytics_connection(root)` for a write transaction and `task_store.py` to record observations. Each adapter supplies a stable source namespace and observation ID. Replaying the same data is a no-op. A reused ID carrying different data raises `AnalyticsConflict`. Each type of observation has its own ID namespace. Supply timestamps with a time zone. Multiple adapters can contribute separate invocations to the same task.

Choose stable IDs at the producer or derive them from durable source identities. An import cursor and source rows should commit together. Measurements with different methods or provenance can describe the same invocation, so reports must select a measurement rule before summing them. Missing counters remain NULL. A reported measurement comes from the source, an estimate applies a counting method, and a simulation describes a comparison scenario. Use only technical metadata. Keep prompts, replies, code and credentials out of these tables.
