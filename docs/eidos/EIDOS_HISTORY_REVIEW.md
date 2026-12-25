# EIDOS 13C — historical analytics

Run the inventory and report from the repository root.

    python -m tools.eidos.analytics.history_review --verify-deliveries

The report scopes Codex logs to the current workspace using the absolute path
in the session header. By default it checks the Codex sessions and archived
sessions directories. Pass an alternate Codex directory with --codex-home.
Copies with the same session ID are combined only if every shorter copy
matches the same prefix of the longest. Divergent copies are reported and skipped.

Start or resume import explicitly.

    python -m tools.eidos.analytics.history_review --import-codex --verify-deliveries

Each successful session import commits separately and continues from its byte
checkpoint on later runs. Incomplete final lines wait for the next run. Reports
use local calendar day boundaries. Existing CLI reports still group days in UTC.

Schema 5 records the verified workspace ID for each imported session. Previous
sessions remain intact, but are excluded from project totals until the original
JSONL is reimported with a matching workspace header and resume anchor. No
workspace is inferred merely from a directory name. A normal authorized write
adds the new empty mapping table; a read or source update never writes the database.

History import does not infer a workflow for newly discovered Codex sessions.
Their analytics_unclassified_sessions marker takes precedence over the stored
legacy compatibility label. A known session keeps its classification. If the
workflow is later verified, the individual import-codex command can assign it.
When comparing workflows, exclude sessions with the marker.

Delivery savings in this report are bytes relative to the simulated
legacy-template-v1 script. Archive verification compares the package digest
and both byte counts, and uses the original backup to recreate the script.
A successful verification does not imply that either representation was sent
to a model. Use [Delivery token estimates](EIDOS_DELIVERY_TOKENS.md) for the separate 13E report.
Codex usage deltas are independent observations. A period without measurements
shows N/A for the relevant sum.
