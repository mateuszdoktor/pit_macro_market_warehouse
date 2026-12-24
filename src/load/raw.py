import logging
import time

import psycopg
from psycopg.errors import Error

logger = logging.getLogger(__name__)


def load_nbp_exchange_rates(rows: list[dict], db_url: str) -> int:
    """Load fetched NBP rates into raw table.

    Parameters
    ----------
    rows : list[dict]
        Fetched NBP rates.
    db_url : str
        URL of database to connect with.

    Returns
    -------
    int
        Number of inserted rows.

    Raises
    ------
    psycopg.errors.Error
        If Psycopg raises any error.
    """
    if not rows:
        logger.info("No rows to load into raw.nbp_exchange_rates table")
        return 0

    with psycopg.connect(db_url) as conn, conn.cursor() as cur:
        try:
            t_start = time.perf_counter()
            cur.executemany(
                """
                INSERT INTO raw.nbp_exchange_rates(table_no, effective_date, mid, code, table_type, currency) 
                VALUES (%(table_no)s, %(effective_date)s, %(mid)s, %(code)s, %(table_type)s, %(currency)s)
                """,
                rows,
            )
            elapsed_ms = (time.perf_counter() - t_start) * 1000
        except Error:
            logger.exception(
                "Failed to insert %d rows into raw.nbp_exchange_rates table",
                len(rows),
            )
            raise

    logger.info(
        "Inserted values into raw.nbp_exchange_rates table, rows=%d, elapsed_ms=%.0f",
        len(rows),
        elapsed_ms,
    )
    return len(rows)


def load_fred_series_metadata(rows: list[dict], db_url: str) -> int:
    """Load fetched FRED series metadata into the raw table.

    Parameters
    ----------
    rows : list[dict]
        Fetched FRED series metadata records.
    db_url : str
        PostgreSQL connection URL.

    Returns
    -------
    int
        Number of inserted rows.

    Raises
    ------
    psycopg.errors.Error
        If Psycopg raises any database or connection error.
    """
    if not rows:
        logger.info("No rows to load into raw.fred_series_metadata")
        return 0

    with psycopg.connect(db_url) as conn, conn.cursor() as cur:
        try:
            t_start = time.perf_counter()
            cur.executemany(
                """
                INSERT INTO raw.fred_series_metadata(series_id, units, units_short, frequency, frequency_short, seasonal_adjustment, seasonal_adjustment_short, title)
                VALUES (%(series_id)s, %(units)s, %(units_short)s, %(frequency)s, %(frequency_short)s, %(seasonal_adjustment)s, %(seasonal_adjustment_short)s, %(title)s)
                """,
                rows,
            )
            elapsed_ms = (time.perf_counter() - t_start) * 1000
        except Error:
            logger.exception(
                "Failed to insert %d rows into raw.fred_series_metadata table",
                len(rows),
            )
            raise

    logger.info(
        "Inserted values into raw.fred_series_metadata table, rows=%d, elapsed_ms=%.0f",
        len(rows),
        elapsed_ms,
    )
    return len(rows)


def load_fred_observations(rows: list[dict], db_url: str) -> int:
    """Load fetched FRED observations into the raw table.

    Parameters
    ----------
    rows : list[dict]
        Fetched FRED observation records.
    db_url : str
        PostgreSQL connection URL.

    Returns
    -------
    int
        Number of inserted rows.

    Raises
    ------
    psycopg.errors.Error
        If Psycopg raises any database or connection error.
    """
    if not rows:
        logger.info("No rows to load into raw.fred_observations")
        return 0

    with psycopg.connect(db_url) as conn, conn.cursor() as cur:
        try:
            t_start = time.perf_counter()
            cur.executemany(
                """
                INSERT INTO raw.fred_observations(series_id, observation_date, realtime_start, realtime_end, observation_value, request_realtime_start)
                VALUES (%(series_id)s, %(observation_date)s, %(realtime_start)s, %(realtime_end)s, %(observation_value)s, %(request_realtime_start)s)
                """,
                rows,
            )
            elapsed_ms = (time.perf_counter() - t_start) * 1000
        except Error:
            logger.exception(
                "Failed to insert %d rows into raw.fred_observations table",
                len(rows),
            )
            raise

    logger.info(
        "Inserted values into raw.fred_observations table, rows=%d, elapsed_ms=%.0f",
        len(rows),
        elapsed_ms,
    )
    return len(rows)
