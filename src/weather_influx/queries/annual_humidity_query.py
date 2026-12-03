import pandas as pd
from influxdb_client.client.flux_table import FluxRecord

from tabular import Column, Schema

from ..influx import FluxQuery
from .query_definition import QueryDefinition


class AnnualHumidityQuery(QueryDefinition):
    """Query 5: annual average humidity of each city, and the extreme cities of each year.

    Outputs:

    - ``q5_humidity_annual``: ``year``, ``city``, ``average``; from InfluxDB.
    - ``q5_humidity_highest``, ``q5_humidity_lowest``: the city with the
      highest or lowest average of each year, one row per year.
    """

    query_id = 5
    measurement = "humidity"
    ANNUAL = Schema(
        Column("year", "integer", label="Year"),
        Column("city", "category", label="City"),
        Column("average", label="Average humidity", unit="%"),
    )
    schemas = {
        "humidity_annual": ANNUAL,
        "humidity_highest": ANNUAL,
        "humidity_lowest": ANNUAL,
    }

    def flux(self, bucket: str, season: str | None) -> str:
        return str(
            FluxQuery(bucket)
            .import_package("date")
            .dataset_range()
            .measurement_filter(self.measurement)
            .field_filter("value")
            .season_filter(self.season_tag(season))
            .pipe("map(fn: (r) => ({r with year: string(v: date.year(t: r._time))}))")
            .group_by("city", "year")
            .mean()
        )

    def parse(self, records: list[FluxRecord]) -> pd.DataFrame:
        rows = []
        for record in records:
            year = record.values.get("year")
            rows.append({
                "year": int(year) if year is not None else None,
                "city": record.values.get("city"),
                "average": record.get_value(),
            })
        return pd.DataFrame(rows, columns=["year", "city", "average"])

    def derive(self, main: pd.DataFrame) -> dict[str, pd.DataFrame]:
        return {
            "humidity_highest": self._extreme(main, highest=True),
            "humidity_lowest": self._extreme(main, highest=False),
        }

    @staticmethod
    def _extreme(annual: pd.DataFrame, highest: bool) -> pd.DataFrame:
        numeric = annual.copy()
        numeric["average"] = pd.to_numeric(numeric["average"], errors="coerce")
        grouped = numeric.groupby("year")["average"]
        index = grouped.idxmax() if highest else grouped.idxmin()
        return numeric.loc[index].sort_values(["year", "city"]).reset_index(drop=True)
