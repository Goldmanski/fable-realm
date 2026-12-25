CREATE TABLE analytics_codex_workspaces (
    session_id TEXT NOT NULL PRIMARY KEY REFERENCES ai_sessions(session_id),
    workspace_id TEXT NOT NULL
) STRICT;
CREATE INDEX analytics_codex_workspaces_workspace
    ON analytics_codex_workspaces(workspace_id);
