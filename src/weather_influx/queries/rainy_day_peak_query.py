import pandas as pd
from influxdb_client.client.flux_table import FluxRecord

from tabular import Column, Schema

from ..influx import FluxQuery, InfluxDatabase
from .query_definition import QueryDefinition


class RainyDayPeakQuery(QueryDefinition):
    """Query 3: the day with the most rain observations, for each city.

    The ``weather_description`` measurement stores 1 for an hour with rain and
    0 otherwise, so the daily sum counts rainy hours.
    Days without rain are left out, so a city where it never rains in the
    period (Eilat in summer) has no row instead of a meaningless peak.

    Output ``q3_rain_peak``: ``city``, ``day``, ``month``, ``rain``, ``season``.

    Args:
        database: where the query runs.
        year: year to analyse.
    """

    query_id = 3
    measurement = "weather_description"
    schemas = {
        "rain_peak": Schema(
            Column("city", "category", label="City"),
            Column("day", "date", label="Day"),
            Column("month", "integer", label="Month"),
            Column("rain", "integer", label="Rainy hours"),
        ),
    }

    def __init__(self, database: InfluxDatabase, year: int) -> None:
        super().__init__(database)
        self.year = year

    def flux(self, bucket: str, season: str | None) -> str:
        return str(
            FluxQuery(bucket)
            .year_range(self.year)
            .measurement_filter(self.measurement)
            .field_filter("value")
            .season_filter(self.season_tag(season))
            .daily_aggregation("sum")
            .pipe("filter(fn: (r) => r._value > 0)")  # only days with some rain
            .group_by("city")
            .max()
        )

    def parse(self, records: list[FluxRecord]) -> pd.DataFrame:
        rows = []
        for record in records:
            time = record.get_time()
            rows.append({
                "city": record.values.get("city"),
                "day": time.date() if time is not None else None,
                "month": time.month if time is not None else None,
                "rain": record.get_value(),
            })
        return pd.DataFrame(rows, columns=["city", "day", "month", "rain"])
