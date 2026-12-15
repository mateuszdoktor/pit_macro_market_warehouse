CREATE TABLE IF NOT EXISTS core.dim_series (
    series_id INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    source_code TEXT NOT NULL,
    source_series_code TEXT NOT NULL,
    frequency TEXT NOT NULL,
    units TEXT NOT NULL,
    seasonal_adjustment TEXT,
    title TEXT NOT NULL,
    country TEXT NOT NULL,
    currency TEXT,
    category TEXT,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,

    CONSTRAINT fk_dim_series_source_code
        FOREIGN KEY (source_code) REFERENCES core.dim_sources (source_code),
    CONSTRAINT uq_dim_series_source_series
        UNIQUE (source_code, source_series_code)
);
