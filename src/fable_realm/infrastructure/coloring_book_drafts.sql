CREATE TABLE IF NOT EXISTS coloring_book_drafts (
    project_id TEXT PRIMARY KEY REFERENCES story_projects(id) ON DELETE CASCADE,
    revision BIGINT NOT NULL,
    state JSONB NOT NULL
);
