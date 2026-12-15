# Core Data Model (ERD)

Relational Point-in-Time star schema for the `core` layer in PostgreSQL.

```mermaid
erDiagram
    dim_sources ||--o{ dim_series : "source_code"
    dim_series ||--o{ fact_observations : "series_id"
    dim_calendar ||--o{ fact_observations : "observation_date"
    dim_calendar ||--o{ fact_observations : "valid_from"

    dim_sources {
        text source_code PK
        text source_name
        boolean has_revisions
    }

    dim_series {
        int series_id PK
        text source_code FK,UK
        text source_series_code UK
        text frequency
        text units
        text seasonal_adjustment
        text title
        text country
        text currency
        text category
        boolean is_active
    }

    dim_calendar {
        date calendar_date PK
        int day_of_week
        boolean is_weekend
        boolean is_month_end
        boolean is_quarter_end
    }

    fact_observations {
        bigint observation_id PK
        int series_id FK,UK
        date observation_date FK,UK
        date valid_from FK,UK
        date valid_to "DEFAULT 9999-12-31, CHECK >= valid_from"
        numeric observation_value
        timestamptz created_at
        timestamptz updated_at
    }
```

## Key Point-in-Time Integrity Rules

- **Version uniqueness:** `UNIQUE (series_id, observation_date, valid_from)` prevents duplicate versions for the same observation starting on the same publication date.
- **Single active version:** Partial unique index on `(series_id, observation_date) WHERE valid_to = DATE '9999-12-31'` enforces at most one currently active version per observation.
- **Valid range:** `CHECK (valid_to >= valid_from)` prevents inverted validity intervals.


## Key Point-in-Time Integrity Rules

- **Version uniqueness:** `UNIQUE (series_id, observation_date, valid_from)` prevents duplicate versions for the same observation starting on the same publication date.
- **Single active version:** Partial unique index on `(series_id, observation_date) WHERE valid_to = DATE '9999-12-31'` enforces at most one currently active version per observation.
- **Valid range:** `CHECK (valid_to >= valid_from)` prevents inverted validity intervals.