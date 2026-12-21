CREATE TABLE ai_sessions (
    session_id TEXT PRIMARY KEY,
    project TEXT NOT NULL,
    cli_version TEXT,
    started_at TEXT NOT NULL,
    workflow TEXT NOT NULL CHECK (workflow IN ('legacy', 'eidos')),
    byte_offset INTEGER NOT NULL,
    anchor_start INTEGER NOT NULL,
    anchor_sha256 TEXT NOT NULL,
    active_turn TEXT,
    service_tier TEXT,
    counters TEXT NOT NULL
);
CREATE TABLE ai_turns (
    session_id TEXT NOT NULL REFERENCES ai_sessions(session_id),
    turn_id TEXT NOT NULL,
    started_at TEXT,
    finished_at TEXT,
    status TEXT NOT NULL,
    model TEXT,
    effort TEXT,
    duration_ms INTEGER,
    time_to_first_token_ms INTEGER,
    PRIMARY KEY (session_id, turn_id)
);
CREATE TABLE token_samples (
    session_id TEXT NOT NULL REFERENCES ai_sessions(session_id),
    source_offset INTEGER NOT NULL,
    turn_id TEXT,
    captured_at TEXT NOT NULL,
    model TEXT,
    effort TEXT,
    service_tier TEXT,
    quality TEXT NOT NULL,
    input_tokens INTEGER,
    cached_input_tokens INTEGER,
    cache_write_input_tokens INTEGER,
    output_tokens INTEGER,
    reasoning_output_tokens INTEGER,
    total_tokens INTEGER,
    model_context_window INTEGER,
    last_input_tokens INTEGER,
    includes_reasoning INTEGER,
    PRIMARY KEY (session_id, source_offset),
    FOREIGN KEY (session_id, turn_id) REFERENCES ai_turns(session_id, turn_id)
);
CREATE TABLE usage_snapshots (
    session_id TEXT NOT NULL REFERENCES ai_sessions(session_id),
    source_offset INTEGER NOT NULL,
    slot TEXT NOT NULL CHECK (slot IN ('primary', 'secondary')),
    captured_at TEXT NOT NULL,
    plan TEXT,
    limit_id TEXT,
    window_minutes INTEGER,
    used_percent REAL,
    resets_at TEXT,
    PRIMARY KEY (session_id, source_offset, slot)
);
PRAGMA application_id = 1162437715;
PRAGMA user_version = 1;
