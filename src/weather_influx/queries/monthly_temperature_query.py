import numpy as np
import pandas as pd
from influxdb_client.client.flux_table import FluxRecord

from tabular import Column, Schema

from ..influx import FluxQuery, InfluxDatabase
from .query_definition import QueryDefinition


class MonthlyTemperatureQuery(QueryDefinition):
    """Query 4: monthly average temperature of each city, its trend, and the most marked cities.

    Outputs:

    - ``q4_temperature_monthly``: ``year``, ``month``, ``city``, ``average``;
      from InfluxDB.
    - ``q4_temperature_trends``: for each city and month, a line fitted
      through the yearly averages. A slope above ``slope_threshold`` degrees
      per year is *growing*, below its negative *declining*, otherwise
      *stable*.
    - ``q4_growing_cities``, ``q4_declining_cities``: the cities ranked by how
      many months have that trend, the most marked first.

    Args:
        database: where the query runs.
        slope_threshold: degrees per year above which a trend is marked.
    """

    query_id = 4
    measurement = "temperature"
    seasonal = False
    """The analysis is by month, and a season is only a group of months: a
    restricted run would repeat the rows of those months."""
    TRENDS = ("growing", "stable", "declining")
    schemas = {
        "temperature_monthly": Schema(
            Column("year", "integer", label="Year"),
            Column("month", "integer", label="Month"),
            Column("city", "category", label="City"),
            Column("average", label="Average temperature", unit="°C"),
        ),
        "temperature_trends": Schema(
            Column("city", "category", label="City"),
            Column("month", "integer", label="Month"),
            Column("first_average", unit="°C"),
            Column("last_average", unit="°C"),
            Column("slope", unit="°C/year"),
            Column("change", unit="°C"),
            Column("trend", "category", order=TRENDS),
        ),
        "growing_cities": Schema(
            Column("city", "category", label="City"),
            Column("growing_months", "integer", label="Growing months"),
        ),
        "declining_cities": Schema(
            Column("city", "category", label="City"),
            Column("declining_months", "integer", label="Declining months"),
        ),
    }

    def __init__(self, database: InfluxDatabase, slope_threshold: float = 0.1) -> None:
        super().__init__(database)
        self.slope_threshold = slope_threshold

    def flux(self, bucket: str, season: str | None) -> str:
        return str(
            FluxQuery(bucket)
            .import_package("date")
            .dataset_range()
            .measurement_filter(self.measurement)
            .field_filter("value")
            .season_filter(self.season_tag(season))
            .pipe("map(fn: (r) => ({r with year: date.year(t: r._time), month: date.month(t: r._time)}))")
            .group_by("city", "year", "month")
            .mean()
            .pipe("map(fn: (r) => ({city: r.city, year: r.year, month: r.month, average: r._value}))")
        )

    def parse(self, records: list[FluxRecord]) -> pd.DataFrame:
        rows = []
        for record in records:
            year = record.values.get("year")
            month = record.values.get("month")
            rows.append({
                "year": int(year) if year is not None else None,
                "month": int(month) if month is not None else None,
                "city": record.values.get("city"),
                "average": record.values.get("average"),
            })
        return pd.DataFrame(rows, columns=["year", "month", "city", "average"])

    def derive(self, main: pd.DataFrame) -> dict[str, pd.DataFrame]:
        trends = self._trends(main)
        return {
            "temperature_trends": trends,
            "growing_cities": self._cities_with(trends, "growing"),
            "declining_cities": self._cities_with(trends, "declining"),
        }

    def _trends(self, monthly: pd.DataFrame) -> pd.DataFrame:
        rows = []
        for (city, month), values in monthly.groupby(["city", "month"], sort=True):
            yearly = values.groupby("year")["average"].mean().sort_index()
            years = yearly.index.to_numpy(dtype=float)
            averages = yearly.to_numpy(dtype=float)
            slope = float(np.polyfit(years, averages, 1)[0])
            rows.append({
                "city": city,
                "month": int(month),
                "first_average": float(averages[0]),
                "last_average": float(averages[-1]),
                "slope": slope,
                "change": float(averages[-1] - averages[0]),
                "trend": self._classify(slope),
            })
        columns = self.schemas["temperature_trends"].names
        result = pd.DataFrame(rows, columns=columns)
        return result.sort_values(["city", "month"]).reset_index(drop=True)

    def _classify(self, slope: float) -> str:
        if slope > self.slope_threshold:
            return "growing"
        if slope < -self.slope_threshold:
            return "declining"
        return "stable"

    @staticmethod
    def _cities_with(trends: pd.DataFrame, trend: str) -> pd.DataFrame:
        column = f"{trend}_months"
        return (
            trends[trends["trend"] == trend]
            .groupby("city", as_index=False)
            .size()
            .rename(columns={"size": column})
            .sort_values([column, "city"], ascending=[False, True])
            .reset_index(drop=True)
        )
