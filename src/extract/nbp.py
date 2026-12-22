import datetime as dt
import logging
import time

import requests

from config import NBP_API_URL

logger = logging.getLogger(__name__)


def chunk_date_range(
    start_date: dt.date,
    end_date: dt.date,
    max_days: int = 90,
) -> list[tuple[dt.date, dt.date]]:
    """Split a closed date range into non-overlapping chunks.

    Parameters
    ----------
    start_date : datetime.date
        Start date of the full range (inclusive).
    end_date : datetime.date
        End date of the full range (inclusive).
    max_days : int, default 90
        Maximum number of calendar days in a single chunk (inclusive).

    Returns
    -------
    list[tuple[datetime.date, datetime.date]]
        List of ``(chunk_start_date, chunk_end_date)`` tuples covering
        the full range without gaps or overlaps.

    Raises
    ------
    ValueError
        If ``start_date`` is after ``end_date`` or ``max_days`` is not positive.
    """
    if start_date > end_date:
        raise ValueError("start_date must not be after end_date.")
    if max_days <= 0:
        raise ValueError("max_days must be a positive integer.")

    chunks: list[tuple[dt.date, dt.date]] = []
    current_start = start_date
    step = dt.timedelta(days=max_days - 1)

    while current_start <= end_date:
        current_end = min(current_start + step, end_date)
        chunks.append((current_start, current_end))
        current_start = current_end + dt.timedelta(days=1)

    return chunks


def fetch_nbp_rates(
    code: str,
    start_date: dt.date,
    end_date: dt.date,
    table_type: str = "A",
    timeout: float = 10.0,
) -> list[dict]:
    """Fetch NBP exchange rates for a closed date range in chunks.

    Splits the requested interval via ``chunk_date_range`` (using its
    default 90-day limit) and queries ``NBP_API_URL`` for JSON responses.
    Chunks returning HTTP 404 are logged as warnings and skipped.

    Parameters
    ----------
    code : str
        currency code (e.g., ``"USD"``, ``"EUR"``), case-insensitive.
    start_date : datetime.date
        Start date of the requested range (inclusive).
    end_date : datetime.date
        End date of the requested range (inclusive).
    table_type : str, default "A"
        NBP exchange rate table type (``"A"`` or ``"B"``), case-insensitive.
    timeout : float, default 10.0
        Per-request HTTP timeout in seconds.

    Returns
    -------
    list[dict]
        Flattened list of rate records, or an empty list if all chunks
        return HTTP 404. Each dictionary contains:

        - ``"table_no"`` : str — NBP table identifier.
        - ``"effective_date"`` : str — effective date in ISO format
          (``YYYY-MM-DD``).
        - ``"mid"`` : float - average (mid) exchange rate.
        - ``"code"`` : str — currency code returned by the API.
        - ``"table_type"`` : str — NBP table type returned by the API.
        - ``"currency"`` : str — currency name returned by the API.

    Raises
    ------
    ValueError
        If ``start_date`` is after ``end_date``.
    requests.HTTPError
        If the API responds with a non-200 status code other than 404.
    requests.RequestException
        If a network or timeout error occurs during the request.
    """

    normalized_code = code.upper()
    normalized_table = table_type.upper()
    chunks = chunk_date_range(start_date=start_date, end_date=end_date)
    total_chunks = len(chunks)
    base_url = NBP_API_URL
    responses: list[dict] = []

    with requests.Session() as session:
        for idx, (chunk_start, chunk_end) in enumerate(chunks, start=1):
            url = (
                f"{base_url}/{normalized_table}/{normalized_code}"
                f"/{chunk_start.isoformat()}/{chunk_end.isoformat()}"
            )
            t_chunk = time.perf_counter()
            response = session.get(
                url=url,
                params={"format": "json"},
                timeout=timeout,
            )
            elapsed_ms = (time.perf_counter() - t_chunk) * 1000

            if response.status_code == 404:
                logger.info(
                    "NBP chunk empty (404) chunk=%d/%d table=%s code=%s range=%s..%s elapsed_ms=%.0f",
                    idx,
                    total_chunks,
                    normalized_table,
                    normalized_code,
                    chunk_start.isoformat(),
                    chunk_end.isoformat(),
                    elapsed_ms,
                )
                continue

            if response.status_code != 200:
                logger.error(
                    "NBP chunk failed chunk=%d/%d table=%s code=%s range=%s..%s "
                    "status=%d elapsed_ms=%.0f",
                    idx,
                    total_chunks,
                    normalized_table,
                    normalized_code,
                    chunk_start.isoformat(),
                    chunk_end.isoformat(),
                    response.status_code,
                    elapsed_ms,
                )
                response.raise_for_status()

            payload = response.json()
            responses.append(payload)
            logger.info(
                "NBP chunk fetched chunk=%d/%d table=%s code=%s range=%s..%s rows=%d elapsed_ms=%.0f",
                idx,
                total_chunks,
                payload["table"],
                payload["code"],
                chunk_start.isoformat(),
                chunk_end.isoformat(),
                len(payload["rates"]),
                elapsed_ms,
            )

    rows = [
        {
            "table_no": rate["no"],
            "effective_date": rate["effectiveDate"],
            "mid": rate["mid"],
            "code": payload["code"],
            "table_type": payload["table"],
            "currency": payload["currency"],
        }
        for payload in responses
        for rate in payload["rates"]
    ]
    return rows
