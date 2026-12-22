from dataclasses import dataclass


@dataclass(frozen=True)
class SeriesConfig:
    source_code: str
    source_series_code: str
    country: str
    category: str
    frequency: str | None = None
    units: str | None = None
    seasonal_adjustment: str | None = None
    title: str | None = None
    currency: str | None = None
    is_active: bool = True
    table_type: str | None = None


SERIES_CATALOG: tuple[SeriesConfig, ...] = (
    SeriesConfig(
        source_code="FRED",
        source_series_code="GDPC1",
        country="US",
        currency="USD",
        category="macro",
    ),
    SeriesConfig(
        source_code="FRED",
        source_series_code="PAYEMS",
        country="US",
        category="macro",
    ),
    SeriesConfig(
        source_code="FRED",
        source_series_code="CPIAUCSL",
        country="US",
        category="macro",
    ),
    SeriesConfig(
        source_code="FRED",
        source_series_code="DGS10",
        country="US",
        category="rates",
    ),
    SeriesConfig(
        source_code="NBP",
        source_series_code="EUR",
        country="PL",
        currency="PLN",
        category="fx",
        frequency="D",
        units="PLN",
        seasonal_adjustment="NSA",
        title="EUR/PLN Foreign Exchange Rate",
        table_type="A",
    ),
    SeriesConfig(
        source_code="NBP",
        source_series_code="USD",
        country="PL",
        currency="PLN",
        category="fx",
        frequency="D",
        units="PLN",
        seasonal_adjustment="NSA",
        title="USD/PLN Foreign Exchange Rate",
        table_type="A",
    ),
)


def get_active_series(source_code: str | None = None) -> list[SeriesConfig]:
    items = [s for s in SERIES_CATALOG if s.is_active]
    if source_code is not None:
        return [i for i in items if i.source_code == source_code]
    return items
