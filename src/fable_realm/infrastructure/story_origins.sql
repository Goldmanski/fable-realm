CREATE TABLE IF NOT EXISTS story_origins (
    project_id TEXT PRIMARY KEY REFERENCES story_projects(id) ON DELETE CASCADE,
    concept JSONB NOT NULL,
    blueprint JSONB NOT NULL,
    created_at TIMESTAMPTZ NOT NULL
);
