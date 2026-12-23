CREATE TABLE analytics_unclassified_sessions (
    session_id TEXT NOT NULL PRIMARY KEY REFERENCES ai_sessions (session_id)
) STRICT;
