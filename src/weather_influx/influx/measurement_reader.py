import pandas as pd

from .flux_query import FluxQuery
from .influx_database import InfluxDatabase


class MeasurementReader:
    """Reads raw points of any measurement from InfluxDB, as a table.

    A standard block built with :class:`FluxQuery`, for the cases that need the
    points themselves rather than an aggregation computed by InfluxDB. It knows
    nothing about temperatures, countries or seasons: the caller says which
    measurement to read and which tags to filter on.

    Example:
        ```python
        reader = MeasurementReader(database)
        reader.read("temperature", year=2015, tags={"Country": "Canada"}, season_tag="Winter")
        reader.tag_values("temperature", "Country")   # ["Canada", "Israel", ...]
        ```

    Args:
        database: runs the Flux queries on its bucket.
    """

    FIELD = "value"

    def __init__(self, database: InfluxDatabase) -> None:
        self.database = database

    def query(self, measurement: str, year: int | None = None) -> FluxQuery:
        """The common base: ``measurement`` in one year (or the whole dataset), field ``value``."""
        query = FluxQuery(self.database.bucket)
        query = query.year_range(year) if year is not None else query.dataset_range()
        return query.measurement_filter(measurement).field_filter(self.FIELD)

    def read(
        self,
        measurement: str,
        year: int | None = None,
        tags: dict[str, str] | None = None,
        season_tag: str | None = None,
    ) -> pd.DataFrame:
        """The points of ``measurement``, filtered on ``tags`` and on the season.

        Returns:
            A table with a ``time`` column, a ``value`` column and one column per
            tag of the points (``city``, ``Country``, ``season``, ...).
        """
        query = self.query(measurement, year)
        for tag, value in (tags or {}).items():
            query = query.tag_filter(tag, value)
        query = query.season_filter(season_tag)

        rows = []
        for record in self.database.query(str(query)):
            row = {"time": record.get_time(), "value": record.get_value()}
            row.update(self._tags(record.values))
            rows.append(row)
        return pd.DataFrame(rows, columns=self._columns(rows))

    def tag_values(self, measurement: str, tag: str) -> list[str]:
        """The distinct values of ``tag`` in ``measurement``, sorted."""
        query = (
            FluxQuery(self.database.bucket)
            .dataset_range()
            .measurement_filter(measurement)
            .keep(tag)
            .distinct(tag)
        )
        values = {record.values.get(tag) for record in self.database.query(str(query))}
        return sorted(str(value) for value in values if value)

    @staticmethod
    def _tags(values: dict) -> dict:
        """The tags of a record: drops the internal columns (``_time``, ``result``, ...)."""
        return {
            key: value
            for key, value in values.items()
            if not key.startswith("_") and key not in ("result", "table")
        }

    @staticmethod
    def _columns(rows: list[dict]) -> list[str]:
        columns = ["time", "value"]
        for row in rows:
            columns += [key for key in row if key not in columns]
        return columns
