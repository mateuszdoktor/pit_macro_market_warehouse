CREATE TABLE IF NOT EXISTS core.dim_sources (
    source_code TEXT PRIMARY KEY,
    source_name TEXT NOT NULL,
    has_revisions BOOLEAN NOT NULL
);
