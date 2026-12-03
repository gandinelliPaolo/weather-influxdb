import pandas as pd
from influxdb_client.client.flux_table import FluxRecord

from tabular import Column, Schema

from ..influx import FluxQuery
from .query_definition import QueryDefinition


class SeasonalTemperatureQuery(QueryDefinition):
    """Query 1: average temperature for each city and season.

    Output ``q1_temperature_city_season``: ``city``, ``season``, ``average``.
    """

    query_id = 1
    measurement = "temperature"
    seasonal = False
    """Already split by season: a restricted run would be a subset of it."""
    schemas = {
        "temperature_city_season": Schema(
            Column("city", "category", label="City"),
            QueryDefinition.SEASON,
            Column("average", label="Average temperature", unit="°C"),
        ),
    }

    def flux(self, bucket: str, season: str | None) -> str:
        return str(
            FluxQuery(bucket)
            .dataset_range()
            .measurement_filter(self.measurement)
            .field_filter("value")
            .season_filter(self.season_tag(season))
            .group_by("city", "season")
            .mean()
        )

    def parse(self, records: list[FluxRecord]) -> pd.DataFrame:
        rows = [
            {
                "city": record.values.get("city"),
                "season": record.values.get("season"),
                "average": record.get_value(),
            }
            for record in records
        ]
        return pd.DataFrame(rows, columns=["city", "season", "average"])
