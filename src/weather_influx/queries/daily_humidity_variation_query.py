import pandas as pd
from influxdb_client.client.flux_table import FluxRecord

from tabular import Column, Schema

from ..influx import FluxQuery, InfluxDatabase
from .query_definition import QueryDefinition


class DailyHumidityVariationQuery(QueryDefinition):
    """Query 2: daily humidity variation (maximum - minimum) of each city in one month.

    Output ``q2_humidity_daily_variation``: ``day``, ``city``, ``minimum``,
    ``maximum``, ``variation``.

    Args:
        database: where the query runs.
        year: year of the month to analyse.
        month: month to analyse (1-12).
    """

    query_id = 2
    measurement = "humidity"
    seasonal = False
    """One month belongs to a single season: a restricted run would be the same or empty."""
    schemas = {
        "humidity_daily_variation": Schema(
            Column("day", "date", label="Day"),
            Column("city", "category", label="City"),
            Column("minimum", label="Minimum humidity", unit="%"),
            Column("maximum", label="Maximum humidity", unit="%"),
            Column("variation", label="Daily variation", unit="%"),
        ),
    }

    def __init__(self, database: InfluxDatabase, year: int, month: int) -> None:
        super().__init__(database)
        self.year = year
        self.month = month

    def flux(self, bucket: str, season: str | None) -> str:
        daily = (
            FluxQuery(bucket)
            .month_range(self.year, self.month)
            .measurement_filter(self.measurement)
            .field_filter("value")
            .season_filter(self.season_tag(season))
            .group_by("city")
        )
        minimum = daily.daily_aggregation("min").rename(_value="min_humidity")
        maximum = daily.daily_aggregation("max").rename(_value="max_humidity")
        # The join of the two daily tables has no builder method: it is written by hand.
        return f"""min_data = {minimum}

max_data = {maximum}

join(tables: {{min: min_data, max: max_data}}, on: ["_time", "city"])
  |> map(fn: (r) => ({{
      day: r._time,
      city: r.city,
      minimum: r.min_humidity,
      maximum: r.max_humidity,
      variation: r.max_humidity - r.min_humidity
    }}))"""

    def parse(self, records: list[FluxRecord]) -> pd.DataFrame:
        columns = ["day", "city", "minimum", "maximum", "variation"]
        rows = [{c: record.values.get(c) for c in columns} for record in records]
        return pd.DataFrame(rows, columns=columns)
