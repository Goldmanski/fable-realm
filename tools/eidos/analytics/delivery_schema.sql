CREATE TABLE delivery_metrics (
    run_id TEXT NOT NULL,
    method TEXT NOT NULL,
    update_id TEXT NOT NULL,
    repository_id TEXT NOT NULL,
    package_sha256 TEXT NOT NULL,
    applied_at TEXT NOT NULL,
    recorded_at TEXT NOT NULL,
    category TEXT NOT NULL,
    engine_version TEXT NOT NULL,
    baseline_template_sha256 TEXT NOT NULL,
    baseline_bytes INTEGER NOT NULL CHECK (baseline_bytes > 0),
    package_bytes INTEGER NOT NULL CHECK (package_bytes > 0),
    baseline_tokens INTEGER,
    package_tokens INTEGER,
    tokenizer TEXT,
    PRIMARY KEY (run_id, method)
);
