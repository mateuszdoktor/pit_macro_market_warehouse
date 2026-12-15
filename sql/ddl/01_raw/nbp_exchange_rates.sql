CREATE TABLE IF NOT EXISTS raw.nbp_exchange_rates (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    table_no TEXT,
    effective_date TEXT,
    mid NUMERIC(19, 9),
    code TEXT,
    table_type TEXT,
    currency TEXT,
    ingested_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
