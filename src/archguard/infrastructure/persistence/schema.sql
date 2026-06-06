PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS issues (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    title           TEXT NOT NULL,
    description     TEXT NOT NULL,
    severity        TEXT NOT NULL CHECK (severity IN ('info', 'warning', 'critical')),
    category        TEXT NOT NULL,
    detected_at     TEXT NOT NULL,
    resolved_at     TEXT,
    status          TEXT NOT NULL DEFAULT 'open'
                    CHECK (status IN ('open', 'acknowledged', 'resolved', 'ignored')),
    source          TEXT NOT NULL,
    snapshot_json   TEXT
);

CREATE INDEX IF NOT EXISTS idx_issues_status ON issues(status);
CREATE INDEX IF NOT EXISTS idx_issues_detected_at ON issues(detected_at DESC);

CREATE TABLE IF NOT EXISTS solutions (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    issue_id        INTEGER NOT NULL REFERENCES issues(id) ON DELETE CASCADE,
    summary         TEXT NOT NULL,
    steps_json      TEXT NOT NULL,
    effectiveness   INTEGER,
    created_at      TEXT NOT NULL,
    created_by      TEXT NOT NULL DEFAULT 'ai'
);

CREATE TABLE IF NOT EXISTS action_history (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    action_type     TEXT NOT NULL,
    target          TEXT NOT NULL,
    command_text    TEXT,
    status          TEXT NOT NULL CHECK (status IN ('pending', 'approved', 'rejected', 'success', 'failed')),
    user_approved   INTEGER NOT NULL DEFAULT 0,
    output_stdout   TEXT,
    output_stderr   TEXT,
    error_message   TEXT,
    requested_at    TEXT NOT NULL,
    executed_at     TEXT,
    duration_ms     INTEGER
);

CREATE INDEX IF NOT EXISTS idx_action_history_requested_at ON action_history(requested_at DESC);

CREATE TABLE IF NOT EXISTS ai_recommendations (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    issue_id        INTEGER REFERENCES issues(id) ON DELETE SET NULL,
    title           TEXT NOT NULL,
    explanation     TEXT NOT NULL,
    proposed_action TEXT,
    action_payload  TEXT,
    risk_level      TEXT NOT NULL CHECK (risk_level IN ('low', 'medium', 'high')),
    status          TEXT NOT NULL DEFAULT 'pending'
                    CHECK (status IN ('pending', 'approved', 'dismissed', 'executed')),
    model_name      TEXT NOT NULL,
    prompt_hash     TEXT,
    created_at      TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_ai_recommendations_status ON ai_recommendations(status);

CREATE TABLE IF NOT EXISTS analysis_sessions (
    id               INTEGER PRIMARY KEY AUTOINCREMENT,
    user_query       TEXT,
    model_name       TEXT NOT NULL,
    metrics_json     TEXT,
    logs_excerpt     TEXT,
    raw_response     TEXT NOT NULL,
    parsed_json      TEXT,
    tokens_estimated INTEGER,
    duration_ms      INTEGER,
    created_at       TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS app_settings (
    key         TEXT PRIMARY KEY,
    value       TEXT NOT NULL,
    updated_at  TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS schema_migrations (
    version     INTEGER PRIMARY KEY,
    applied_at  TEXT NOT NULL
);

INSERT OR IGNORE INTO schema_migrations (version, applied_at)
VALUES (1, datetime('now'));
