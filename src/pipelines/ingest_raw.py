import datetime as dt
import logging
import os

from dotenv import load_dotenv

from config import BASE_DIR
from src.catalog import get_active_series
from src.extract.fred import (
    fetch_fred_observations,
    fetch_fred_series_metadata,
)
from src.extract.nbp import fetch_nbp_rates
from src.load.raw import (
    load_fred_observations,
    load_fred_series_metadata,
    load_nbp_exchange_rates,
)


def ingest_nbp_raw(start_date: dt.date, end_date: dt.date, db_url: str) -> None:
    nbp_series = get_active_series("NBP")
    for s in nbp_series:
        rows = fetch_nbp_rates(
            code=s.source_series_code,
            start_date=start_date,
            end_date=end_date,
            table_type=s.table_type or "A",
        )
        load_nbp_exchange_rates(rows=rows, db_url=db_url)


def ingest_fred_raw(
    observation_start: dt.date,
    api_key: str,
    db_url: str,
    realtime_start: dt.date = dt.date(1776, 7, 4),
    realtime_end: dt.date = dt.date(9999, 12, 31),
) -> None:
    fred_series = get_active_series("FRED")
    metadata_rows = [
        fetch_fred_series_metadata(series_id=s.source_series_code, api_key=api_key)
        for s in fred_series
    ]
    load_fred_series_metadata(rows=metadata_rows, db_url=db_url)

    for s in fred_series:
        rows = fetch_fred_observations(
            series_id=s.source_series_code,
            api_key=api_key,
            observation_start=observation_start,
            realtime_start=realtime_start,
            realtime_end=realtime_end,
        )
        load_fred_observations(rows=rows, db_url=db_url)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)

    load_dotenv(BASE_DIR / ".env")
    db_url = os.environ["DB_PSYCOPG_URL"]
    api_key = os.environ["FRED_API_KEY"]

    start_date = dt.date(2021, 1, 1)
    end_date = dt.date.today()

    ingest_nbp_raw(start_date=start_date, end_date=end_date, db_url=db_url)
    ingest_fred_raw(
        observation_start=start_date,
        realtime_start=start_date,
        api_key=api_key,
        db_url=db_url,
    )
