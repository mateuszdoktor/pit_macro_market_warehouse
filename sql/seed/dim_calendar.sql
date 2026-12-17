INSERT INTO
    core.dim_calendar (
        calendar_date,
        day_of_week,
        is_weekend,
        is_month_end,
        is_quarter_end
    )
SELECT
    dt::date AS calendar_date,
    EXTRACT(ISODOW FROM dt)::int AS day_of_week,
    EXTRACT(ISODOW FROM dt) IN (6, 7) AS is_weekend,
    EXTRACT(DAY FROM dt + interval '1 day') = 1 AS is_month_end,
    EXTRACT(QUARTER FROM dt)
    != EXTRACT(QUARTER FROM dt + interval '1 day') AS is_quarter_end
FROM
    GENERATE_SERIES(
        '1945-01-01'::timestamp,
        '2045-01-01'::timestamp,
        interval '1 day'
    ) AS s (dt)
ON CONFLICT (calendar_date) DO NOTHING;
