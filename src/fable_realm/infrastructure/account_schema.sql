BEGIN;

CREATE TABLE IF NOT EXISTS user_accounts (
    id TEXT PRIMARY KEY,
    google_subject TEXT NOT NULL UNIQUE,
    email TEXT,
    display_name TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    last_login_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS project_activity (
    user_id TEXT NOT NULL REFERENCES user_accounts(id) ON DELETE CASCADE,
    project_id TEXT NOT NULL REFERENCES story_projects(id) ON DELETE CASCADE,
    last_page TEXT NOT NULL,
    chapter_id TEXT,
    scene_id TEXT,
    last_opened_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (user_id, project_id)
);

CREATE INDEX IF NOT EXISTS project_activity_recent
ON project_activity (user_id, last_opened_at DESC);

-- Refresh the constraint on installations created before Final Story.
ALTER TABLE project_activity DROP CONSTRAINT IF EXISTS project_activity_last_page_check;
ALTER TABLE project_activity ADD CONSTRAINT project_activity_last_page_check
    CHECK (last_page IN ('concept', 'blueprint', 'studio', 'final_story'));

COMMIT;
