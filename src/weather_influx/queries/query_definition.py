from abc import ABC, abstractmethod

import pandas as pd
from influxdb_client.client.flux_table import FluxRecord

from tabular import Schema, Table

from ..influx import InfluxDatabase
from ..season import SEASON_COLUMN, Season


class QueryDefinition(ABC):
    """One analytic question on InfluxDB, with everything that defines it, able to run it.

    Not the Flux text, which it builds with ``FluxQuery``: a subclass holds
    the whole query, that is the Flux, how its records become a table, the
    tables derived from it in pandas, and the name and schema of every
    output. The same object answers on all the data or on one season: the
    season is chosen at each :meth:`run`. *Pattern: Command*, an object that
    represents a complete request and runs it.

    *Pattern: Template Method.* :meth:`run` fixes the sequence (build the
    Flux, execute it, parse the records, derive the other tables, add the
    season, name each table); subclasses supply :meth:`flux`, :meth:`parse`
    and, if they have derived tables, :meth:`derive`. None of them executes
    anything, so all can be tested without a database.

    Every output gets a ``season`` column: the season of the run (``Winter``),
    or empty for a run on all the data. A query whose rows are already split
    by season (Query 1) keeps its own column.

    Attributes:
        query_id: the number of the query; outputs are named ``q<id>_<key>``.
        measurement: the InfluxDB measurement it reads.
        seasonal: whether the query can be restricted to one season.
        schemas: the schema of each output, by key; the first is the table
            returned by :meth:`parse`, the others those of :meth:`derive`.

    Args:
        database: where the query runs.
    """

    SEASON = SEASON_COLUMN
    """The ``season`` column added to every output."""

    query_id: int
    measurement: str
    seasonal: bool = True
    schemas: dict[str, Schema]

    def __init__(self, database: InfluxDatabase) -> None:
        self.database = database

    def run(self, season: str | None = None) -> list[Table]:
        """Answer the query on all the data, or on ``season`` only.

        Raises:
            ValueError: if a season is given and the query is not seasonal.
        """
        season = season.lower() if season else None
        if season is not None and not self.seasonal:
            raise ValueError(f"query {self.query_id} has no seasonal version")
        records = self.database.query(self.flux(self.database.bucket, season))
        main = self.parse(records)
        frames = {self.main_key: main, **self.derive(main)}
        return [self._table(key, frame, season) for key, frame in frames.items()]

    @property
    def main_key(self) -> str:
        """The key of the table returned by :meth:`parse`."""
        return next(iter(self.schemas))

    def name_for(self, key: str, season: str | None) -> str:
        """Name of an output: ``q<id>_<key>``, plus ``_<season>`` for a seasonal run."""
        name = f"q{self.query_id}_{key}"
        return f"{name}_{season}" if season else name

    @staticmethod
    def season_tag(season: str | None) -> str | None:
        """The stored value of ``season`` (``"Winter"``), or ``None`` for all data.

        Passed to ``FluxQuery.season_filter``, which adds no step for ``None``.
        """
        return Season.tag_for(season) if season else None

    @abstractmethod
    def flux(self, bucket: str, season: str | None) -> str:
        """The Flux text on ``bucket`` for ``season`` (``None``: all data)."""

    @abstractmethod
    def parse(self, records: list[FluxRecord]) -> pd.DataFrame:
        """Turn the records returned by InfluxDB into the main table."""

    def derive(self, main: pd.DataFrame) -> dict[str, pd.DataFrame]:
        """The tables computed in pandas from the main one, by key; none by default."""
        return {}

    def _table(self, key: str, frame: pd.DataFrame, season: str | None) -> Table:
        schema = self.schemas[key]
        if self.SEASON.name not in schema.names:
            frame = frame.assign(season=self.season_tag(season))
            schema = Schema(*schema.columns.values(), self.SEASON)
        return Table(self.name_for(key, season), schema.apply(frame), schema)
