INSERT INTO core.dim_sources (source_code, source_name, has_revisions) VALUES
    ('FRED', 'Federal Reserve Economic Data', TRUE),
    ('NBP', 'Narodowy Bank Polski', FALSE)
ON CONFLICT (source_code) DO UPDATE
    SET
        source_name = excluded.source_name,
        has_revisions = excluded.has_revisions;
