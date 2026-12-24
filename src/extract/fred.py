import datetime as dt
import logging
import time

import requests

from config import FRED_OBSERVATIONS_API_URL, FRED_SERIES_API_URL

logger = logging.getLogger(__name__)


def fetch_fred_series_metadata(
    series_id: str,
    api_key: str,
    timeout: float = 10.0,
) -> dict:
    """Fetch series metadata from the FRED API.

    Parameters
    ----------
    series_id : str
        FRED series identifier (e.g., ``"GDPC1"``, ``"PAYEMS"``),
        case-insensitive.
    api_key : str
        FRED API key.
    timeout : float, default 10.0
        HTTP request timeout in seconds.

    Returns
    -------
    dict
        Flattened series metadata record matching ``raw.fred_series_metadata``
        columns: ``"series_id"``, ``"units"``, ``"units_short"``,
        ``"frequency"``, ``"frequency_short"``, ``"seasonal_adjustment"``,
        ``"seasonal_adjustment_short"``, and ``"title"``.

    Raises
    ------
    requests.HTTPError
        If the API responds with a non-200 status code.
    requests.RequestException
        If a network or timeout error occurs during the request.
    """
    normalized_series_id = series_id.upper()
    url = FRED_SERIES_API_URL
    params = {
        "api_key": api_key,
        "series_id": normalized_series_id,
        "file_type": "json",
    }

    response = requests.get(url=url, params=params, timeout=timeout)

    if response.status_code != 200:
        logger.error(
            "FRED fetch failed series=%s status=%s body=%s",
            normalized_series_id,
            response.status_code,
            response.text[:500],
        )
        raise requests.HTTPError(
            f"FRED series metadata API returned status {response.status_code} for series={normalized_series_id}",
            response=response,
        )

    payload = response.json()
    series_metadata = payload["seriess"][0]

    logger.info(
        "FRED series metadata fetched series=%s",
        normalized_series_id,
    )

    return {
        "series_id": normalized_series_id,
        "units": series_metadata["units"],
        "units_short": series_metadata["units_short"],
        "frequency": series_metadata["frequency"],
        "frequency_short": series_metadata["frequency_short"],
        "seasonal_adjustment": series_metadata["seasonal_adjustment"],
        "seasonal_adjustment_short": series_metadata["seasonal_adjustment_short"],
        "title": series_metadata["title"],
    }


def fetch_fred_observations(
    series_id: str,
    api_key: str,
    observation_start: dt.date,
    realtime_start: dt.date = dt.date(1776, 7, 4),
    realtime_end: dt.date = dt.date(9999, 12, 31),
    timeout: float = 10.0,
) -> list[dict]:
    """Fetch FRED observations with Point-in-Time revision history.

    Queries ``FRED_OBSERVATIONS_API_URL`` for observations starting from
    ``observation_start`` within the requested real-time vintage window.

    Parameters
    ----------
    series_id : str
        FRED series identifier (e.g., ``"GDPC1"``, ``"CPIAUCSL"``),
        case-insensitive.
    api_key : str
        FRED API key.
    observation_start : datetime.date
        Earliest observation date to fetch (inclusive).
    realtime_start : datetime.date, default 1776-07-04
        Start of the real-time vintage window (inclusive). Defaults to the
        earliest FRED vintage date to avoid clamping historical releases.
    realtime_end : datetime.date, default 9999-12-31
        End of the real-time vintage window (inclusive).
    timeout : float, default 10.0
        HTTP request timeout in seconds.

    Returns
    -------
    list[dict]
        Flattened list of observation records matching
        ``raw.fred_observations`` columns: ``"series_id"``,
        ``"observation_date"``, ``"realtime_start"``, ``"realtime_end"``,
        ``"observation_value"``, and ``"request_realtime_start"``.

    Raises
    ------
    requests.HTTPError
        If the API responds with a non-200 status code.
    requests.RequestException
        If a network or timeout error occurs during the request.
    """
    normalized_series_id = series_id.upper()
    url = FRED_OBSERVATIONS_API_URL
    params = {
        "api_key": api_key,
        "series_id": normalized_series_id,
        "file_type": "json",
        "observation_start": observation_start.isoformat(),
        "realtime_start": realtime_start.isoformat(),
        "realtime_end": realtime_end.isoformat(),
    }
    t_start = time.perf_counter()

    response = requests.get(url=url, params=params, timeout=timeout)

    elapsed_ms = (time.perf_counter() - t_start) * 1000

    if response.status_code != 200:
        logger.error(
            "FRED fetch failed series=%s range=%s..%s status=%s elapsed_ms=%.0f body=%s",
            normalized_series_id,
            realtime_start.isoformat(),
            realtime_end.isoformat(),
            response.status_code,
            elapsed_ms,
            response.text[:500],
        )
        raise requests.HTTPError(
            f"FRED observations API returned status {response.status_code} for series={normalized_series_id}",
            response=response,
        )

    payload = response.json()
    observations = payload["observations"]

    logger.info(
        "FRED observations fetched series=%s range=%s..%s rows=%s elapsed_ms=%.0f",
        normalized_series_id,
        realtime_start.isoformat(),
        realtime_end.isoformat(),
        len(payload["observations"]),
        elapsed_ms,
    )

    rows = [
        {
            "series_id": normalized_series_id,
            "observation_date": o["date"],
            "realtime_start": o["realtime_start"],
            "realtime_end": o["realtime_end"],
            "observation_value": o["value"],
            "request_realtime_start": realtime_start.isoformat(),
        }
        for o in observations
    ]
    return rows
