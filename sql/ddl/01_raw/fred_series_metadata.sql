CREATE TABLE IF NOT EXISTS raw.fred_series_metadata (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    series_id TEXT,
    units TEXT,
    units_short TEXT,
    frequency TEXT,
    frequency_short TEXT,
    seasonal_adjustment TEXT,
    seasonal_adjustment_short TEXT,
    title TEXT,
    ingested_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
