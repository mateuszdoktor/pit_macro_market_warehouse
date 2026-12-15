CREATE TABLE IF NOT EXISTS core.fact_observations (
    observation_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    series_id INT NOT NULL,
    observation_date DATE NOT NULL,
    valid_from DATE NOT NULL,
    valid_to DATE NOT NULL DEFAULT DATE '9999-12-31',
    observation_value NUMERIC(19, 9) NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),

    CONSTRAINT fk_fact_observations_series_id
        FOREIGN KEY (series_id) REFERENCES core.dim_series (series_id),
    CONSTRAINT fk_fact_observations_observation_date
        FOREIGN KEY (observation_date) REFERENCES core.dim_calendar (calendar_date),
    CONSTRAINT fk_fact_observations_valid_from
        FOREIGN KEY (valid_from) REFERENCES core.dim_calendar (calendar_date),
    CONSTRAINT uq_fact_observations_series_date_valid_from
        UNIQUE (series_id, observation_date, valid_from),
    CONSTRAINT chk_fact_observations_valid_date_range
        CHECK (valid_to >= valid_from)
);

CREATE UNIQUE INDEX IF NOT EXISTS uq_fact_observations_current
    ON core.fact_observations (series_id, observation_date)
    WHERE valid_to = DATE '9999-12-31';
