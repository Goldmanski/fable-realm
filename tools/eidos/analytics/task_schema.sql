CREATE TABLE analytics_tasks (
    workspace_id TEXT NOT NULL,
    task_id TEXT NOT NULL,
    started_at TEXT NOT NULL,
    PRIMARY KEY (workspace_id, task_id)
) STRICT;

CREATE TABLE analytics_invocations (
    workspace_id TEXT NOT NULL,
    source TEXT NOT NULL,
    source_id TEXT NOT NULL,
    task_id TEXT NOT NULL,
    provider TEXT,
    model TEXT,
    started_at TEXT NOT NULL,
    PRIMARY KEY (workspace_id, source, source_id),
    UNIQUE (workspace_id, task_id, source, source_id),
    FOREIGN KEY (workspace_id, task_id) REFERENCES analytics_tasks (workspace_id, task_id)
) STRICT;

CREATE TABLE analytics_events (
    workspace_id TEXT NOT NULL,
    source TEXT NOT NULL,
    source_id TEXT NOT NULL,
    task_id TEXT NOT NULL,
    invocation_source TEXT,
    invocation_id TEXT,
    kind TEXT NOT NULL,
    occurred_at TEXT NOT NULL,
    PRIMARY KEY (workspace_id, source, source_id),
    CHECK ((invocation_source IS NULL) = (invocation_id IS NULL)),
    FOREIGN KEY (workspace_id, task_id) REFERENCES analytics_tasks (workspace_id, task_id),
    FOREIGN KEY (workspace_id, task_id, invocation_source, invocation_id)
        REFERENCES analytics_invocations (workspace_id, task_id, source, source_id)
) STRICT;

CREATE INDEX analytics_events_task_time ON analytics_events (workspace_id, task_id, occurred_at);

CREATE TABLE analytics_token_measurements (
    workspace_id TEXT NOT NULL,
    source TEXT NOT NULL,
    source_id TEXT NOT NULL,
    invocation_source TEXT NOT NULL,
    invocation_id TEXT NOT NULL,
    captured_at TEXT NOT NULL,
    provenance TEXT NOT NULL CHECK (provenance IN ('reported', 'estimated', 'simulated')),
    method TEXT NOT NULL,
    input_tokens INTEGER CHECK (input_tokens >= 0),
    output_tokens INTEGER CHECK (output_tokens >= 0),
    total_tokens INTEGER CHECK (total_tokens >= 0),
    PRIMARY KEY (workspace_id, source, source_id),
    FOREIGN KEY (workspace_id, invocation_source, invocation_id)
        REFERENCES analytics_invocations (workspace_id, source, source_id)
) STRICT;

CREATE INDEX analytics_measurements_invocation
    ON analytics_token_measurements (workspace_id, invocation_source, invocation_id);
