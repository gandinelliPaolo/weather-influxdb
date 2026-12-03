import logging
import os
from collections.abc import Iterable
from pathlib import Path

from tabular import TableRepository

from .chart_registry import ChartRegistry

logger = logging.getLogger(__name__)


class ChartDrawer:
    """Draws the saved results: the visualization as a program of its own.

    It reads only the result files and the chart configuration: it never
    queries InfluxDB and knows nothing about how a result was computed. Each
    file carries its schema, so labels, units and order are already there.

    Args:
        queries: the saved query results.
        clusters: the saved clustering results.
        registry: which chart draws each result.
        output_dir: where the charts go, in ``queries/`` and ``clusters/``.
    """

    def __init__(
        self,
        queries: TableRepository,
        clusters: TableRepository,
        registry: ChartRegistry,
        output_dir: str | os.PathLike[str],
    ) -> None:
        self.queries = queries
        self.clusters = clusters
        self.registry = registry
        self.output_dir = Path(output_dir)

    def draw_queries(self, query_ids: Iterable[int] | None = None) -> list[Path]:
        """Draw the saved results of ``query_ids`` (all the queries if omitted).

        A result without a chart in the configuration, or without rows, is skipped.
        """
        prefixes = tuple(f"q{query_id}_" for query_id in query_ids) if query_ids else ("q",)
        paths = []
        for name in self.queries.names():
            plotter = self.registry.for_query_result(name)
            if not name.startswith(prefixes) or plotter is None:
                continue
            drawn = plotter.plot(self.queries.load(name), self.output_dir / "queries")
            logger.info("%s: %d charts", name, len(drawn))
            paths += drawn
        return paths

    def draw_clusters(self) -> list[Path]:
        """Draw every saved clustering result, one chart each."""
        plotter = self.registry.for_cluster_result()
        paths = []
        for name in self.clusters.names():
            paths += plotter.plot(self.clusters.load(name), self.output_dir / "clusters")
        logger.info("clusters: %d charts", len(paths))
        return paths
