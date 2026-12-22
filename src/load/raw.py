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
