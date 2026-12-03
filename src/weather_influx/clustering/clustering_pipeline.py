import pandas as pd

from tabular import Column, Schema, Table

from ..influx import MeasurementReader
from ..season import SEASON_COLUMN, Season
from .clustering_settings import ClusteringSettings
from .incremental_clusterer import IncrementalClusterer


class ClusteringPipeline:
    """Finds how the recurring values of a measurement change over the years, for one group.

    One request names a measurement (``temperature``), a group, that is a
    value of the configured tag (``Canada`` for ``Country``), and optionally a
    season. The pipeline reads the points of that group one year at a time
    and feeds them, in order, to a single :class:`IncrementalClusterer`; the
    clusters found after each year become the rows of the result.

    It reads, the clusterer only computes: the clusterer never sees InfluxDB.

    Args:
        reader: reads the points from InfluxDB.
        settings: the measurements that can be clustered, the group tag, the
            number of clusters and the years.
    """

    STATISTICS = ("centroid", "mean", "maximum", "minimum")

    def __init__(self, reader: MeasurementReader, settings: ClusteringSettings) -> None:
        self.reader = reader
        self.settings = settings

    def groups(self, measurement: str) -> list[str]:
        """The values of the group tag that have data for ``measurement``, sorted."""
        return self.reader.tag_values(self.settings.measurement(measurement).name, self.settings.group_tag)

    def run(self, measurement: str, group: str, season: str | None = None) -> Table:
        """Cluster ``measurement`` for ``group``, on all the data or on ``season`` only.

        The result has one row per cluster and year; ``cluster`` is the rank
        of the cluster in that year, 1 being the lowest centroid. A year
        without data has no rows.

        Raises:
            KeyError: if the measurement is not configured.
            ValueError: if the season is not one of the four.
        """
        column = self.settings.measurement(measurement)
        season = season.lower() if season else None
        season_tag = Season.tag_for(season) if season else None
        schema = self.schema(column)
        group_column = schema.names[0]

        clusterer = IncrementalClusterer(self.settings.num_clusters)
        rows = []
        for year in self.settings.years:
            points = self.reader.read(
                column.name, year=year, tags={self.settings.group_tag: group}, season_tag=season_tag
            )
            values = points["value"] if "value" in points else pd.Series(dtype=float)
            for rank, cluster in enumerate(clusterer.update(values), start=1):
                rows.append({
                    group_column: group,
                    "season": season_tag,
                    "year": year,
                    "cluster": rank,
                    **{name: getattr(cluster, name) for name in self.STATISTICS},
                })
        data = pd.DataFrame(rows, columns=schema.names)
        return Table(self.name_for(measurement, group, season), schema.apply(data), schema)

    def schema(self, measurement: Column) -> Schema:
        """The columns of a result; the statistics take label and unit of ``measurement``."""
        label = measurement.title.lower()
        tag = self.settings.group_tag
        return Schema(
            Column(tag.lower(), "category", label=tag.capitalize()),
            SEASON_COLUMN,
            Column("year", "integer", label="Year"),
            Column("cluster", "integer", label="Cluster"),
            *(
                Column(name, label=f"{name.capitalize()} {label}", unit=measurement.unit)
                for name in self.STATISTICS
            ),
        )

    @staticmethod
    def name_for(measurement: str, group: str, season: str | None) -> str:
        """Name of a result: ``clusters_<measurement>_<group>``, plus ``_<season>`` if any."""
        name = f"clusters_{measurement}_{group}"
        return f"{name}_{season}" if season else name
