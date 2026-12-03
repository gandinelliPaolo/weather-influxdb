import logging
import os
from collections.abc import Callable, Iterable
from pathlib import Path

from configkit import EnvConfig, JsonConfig
from tabular import ParquetTableRepository, Table

from ..clustering import ClusteringPipeline, ClusteringSettings
from ..influx import InfluxConfig, InfluxDatabase, MeasurementReader
from ..ingestion import (
    AlertChecker,
    CleanerFactory,
    IngestionReport,
    RawDataReader,
    SeasonTagger,
    Thresholds,
    WeatherIngestion,
)
from ..paths import PROJECT_ROOT
from ..queries import QueryDefinition, QueryRegistry
from ..season import SEASONS
from ..visualization import ChartDrawer, ChartRegistry

logger = logging.getLogger(__name__)


class WeatherApp:
    """The use cases of the project, for any front end.

    *Pattern: Facade*, and the *composition root* of the project: it is the
    only place that chooses the concrete classes (Parquet files, JSON
    configuration, the folders), creates the objects and connects them. A
    front end, such as the command line or a web page, only calls these
    methods and shows what they return; it never builds the objects itself.

    Each use case opens its own connection to InfluxDB and closes it at the
    end, so the application can serve one request after another.

    Args:
        root: the project folder, with ``config/``, ``results/``, ``logs/``
            and ``.env``.
        database_factory: creates the database from its settings; replaced
            only to run the use cases without a server.
    """

    def __init__(
        self,
        root: str | os.PathLike[str] = PROJECT_ROOT,
        database_factory: Callable[[InfluxConfig], InfluxDatabase] = InfluxDatabase,
    ) -> None:
        self.root = Path(root)
        self.config_dir = self.root / "config"
        self.results_dir = self.root / "results"
        self.charts_dir = self.root / "charts"
        self.alerts_log = self.root / "logs" / "ingestion_alerts.log"
        """Where :meth:`ingest` writes every warning and alert."""
        self.database_factory = database_factory

    def influx_config(self) -> InfluxConfig:
        """The InfluxDB settings: ``config/influx.json``, plus the token from the environment or ``.env``."""
        return InfluxConfig.from_sources(
            JsonConfig(self.config_dir / "influx.json"), EnvConfig(self.root / ".env")
        )

    # ingestion

    def ingest(self, data_dir: str | os.PathLike[str] | None = None) -> IngestionReport:
        """Load the raw CSV files into InfluxDB; the details of the alerts go to :attr:`alerts_log`.

        Args:
            data_dir: the folder of the CSV files (``data_raw/`` by default).
        """
        thresholds = Thresholds.from_config(JsonConfig(self.config_dir / "ingestion_thresholds.json"))
        alerts = AlertChecker(thresholds, self._alerts_logger(self.alerts_log))
        with self.database_factory(self.influx_config()) as database:
            return WeatherIngestion(
                RawDataReader(data_dir or self.root / "data_raw"),
                CleanerFactory(thresholds),
                SeasonTagger(),
                alerts,
                database,
            ).run()

    @staticmethod
    def _alerts_logger(path: Path) -> logging.Logger:
        """A logger that writes every warning and alert to ``path`` only, not to the console."""
        path.parent.mkdir(parents=True, exist_ok=True)
        handler = logging.FileHandler(path, mode="w", encoding="utf-8")
        handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
        alert_logger = logging.getLogger("weather_influx.ingestion.alerts")
        alert_logger.handlers = [handler]
        alert_logger.setLevel(logging.WARNING)
        alert_logger.propagate = False
        return alert_logger

    # queries

    def season_names(self) -> list[str]:
        """The seasons a request can name (``winter``, ...), in calendar order, such as for a menu."""
        return [season.name for season in SEASONS]

    def list_queries(self) -> dict[int, str]:
        """The configured queries: id and a one-line description, such as for a button."""
        with self.database_factory(self.influx_config()) as database:
            registry = self._query_registry(database)
            return {
                query_id: self._summary(registry.get_definition(query_id))
                for query_id in registry.ids
            }

    def run_query(self, query_id: int, season: str | None = None) -> list[Table]:
        """Run one query on all the data, or on ``season`` only; save and return its tables.

        Raises:
            KeyError: if no query has that id.
            ValueError: if a season is given and the query is not seasonal.
        """
        repository = ParquetTableRepository(self.results_dir / "queries")
        with self.database_factory(self.influx_config()) as database:
            definition = self._query_registry(database).get_definition(query_id)
            tables = definition.run(season)
        for table in tables:
            path = repository.save(table)
            logger.info("saved %s (%d rows)", path, len(table.data))
        return tables

    def _query_registry(self, database: InfluxDatabase) -> QueryRegistry:
        return QueryRegistry(JsonConfig(self.config_dir / "queries.json"), database)

    @staticmethod
    def _summary(definition: QueryDefinition) -> str:
        """The first line of the class description: "Query 3: the day with the most rain..."."""
        doc = (type(definition).__doc__ or "").strip()
        return doc.splitlines()[0] if doc else type(definition).__name__

    # clustering

    def list_groups(self, measurement: str) -> list[str]:
        """The groups that can be clustered for ``measurement``: the values of the group tag (countries)."""
        with self.database_factory(self.influx_config()) as database:
            return self._clustering(database).groups(measurement)

    def run_clustering(self, measurement: str, group: str, season: str | None = None) -> Table:
        """Cluster ``measurement`` for one group, on all the data or on ``season`` only; save and return the table.

        Raises:
            KeyError: if the measurement is not configured.
        """
        repository = ParquetTableRepository(self.results_dir / "clusters")
        with self.database_factory(self.influx_config()) as database:
            table = self._clustering(database).run(measurement, group, season)
        path = repository.save(table)
        logger.info("saved %s (%d rows)", path, len(table.data))
        return table

    def _clustering(self, database: InfluxDatabase) -> ClusteringPipeline:
        settings = ClusteringSettings.from_config(JsonConfig(self.config_dir / "clustering.json"))
        return ClusteringPipeline(MeasurementReader(database), settings)

    # visualization: reads only the result files, never InfluxDB

    def draw_query_charts(self, query_ids: Iterable[int] | None = None) -> list[Path]:
        """Draw the saved results of ``query_ids`` (all the queries if omitted); return the PNG files."""
        return self._chart_drawer().draw_queries(query_ids)

    def draw_cluster_charts(self) -> list[Path]:
        """Draw every saved clustering result; return the PNG files."""
        return self._chart_drawer().draw_clusters()

    def _chart_drawer(self) -> ChartDrawer:
        return ChartDrawer(
            ParquetTableRepository(self.results_dir / "queries"),
            ParquetTableRepository(self.results_dir / "clusters"),
            ChartRegistry(JsonConfig(self.config_dir / "charts.json")),
            self.charts_dir,
        )
