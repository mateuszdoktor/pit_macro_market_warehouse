CREATE TABLE IF NOT EXISTS core.dim_calendar (
    calendar_date DATE PRIMARY KEY,
    day_of_week INT NOT NULL,
    is_weekend BOOLEAN NOT NULL,
    is_month_end BOOLEAN NOT NULL,
    is_quarter_end BOOLEAN NOT NULL
);
