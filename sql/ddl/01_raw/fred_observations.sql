CREATE TABLE IF NOT EXISTS raw.fred_observations (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    series_id TEXT,
    observation_date TEXT,
    realtime_start TEXT,
    realtime_end TEXT,
    observation_value TEXT,
    request_realtime_start TEXT,
    ingested_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
