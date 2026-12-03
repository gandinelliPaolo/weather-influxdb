from typing import Any

from chartkit import Chart
from configkit import ClassLoader, ConfigSource

from ..season import SEASONS
from .plotter import Plotter


class ChartRegistry:
    """Which chart draws each saved result, as listed in the configuration.

    The configuration has one entry for each query result that is drawn, by
    its name, and a single entry for every clustering result::

        {"queries": {
            "q3_rain_peak": {"chart": "chartkit.BarChart",
                             "params": {"x": "city", "y": "rain"},
                             "title": "Rainy hours on the rainiest day - {season}"}
         },
         "clusters": {"chart": "chartkit.LineChart",
                      "params": {"x": "year", "y": "centroid", "series": "cluster"},
                      "title": "Recurring values - {country}, {season}"}}

    The seasonal versions of a query result (``q3_rain_peak_winter``) use the
    entry of the result (``q3_rain_peak``). Every plotter is created when the
    registry is created, so a wrong chart class or parameter is reported at
    once.

    Args:
        config: the configuration (usually ``config/charts.json``).

    Raises:
        KeyError: if ``queries`` or ``clusters`` is missing.
        ImportError, TypeError: if an entry names a class that does not exist
            or is not a ``Chart``, or gives wrong parameters.
    """

    def __init__(self, config: ConfigSource) -> None:
        loader = ClassLoader(Chart)
        self._queries = {
            name: self._plotter(loader, entry)
            for name, entry in config.require("queries").items()
        }
        self._clusters = self._plotter(loader, config.require("clusters"))

    def for_query_result(self, name: str) -> Plotter | None:
        """The plotter of the query result ``name``; ``None`` if it is not drawn."""
        return self._queries.get(self._without_season(name))

    def for_cluster_result(self) -> Plotter:
        """The plotter of every clustering result."""
        return self._clusters

    @staticmethod
    def _without_season(name: str) -> str:
        for season in SEASONS:
            if name.endswith(f"_{season.name}"):
                return name[: -len(season.name) - 1]
        return name

    @staticmethod
    def _plotter(loader: ClassLoader, entry: dict[str, Any]) -> Plotter:
        chart = loader.load(entry["chart"])(**entry.get("params", {}))
        return Plotter(chart, entry.get("title", ""), tuple(entry.get("group_by", ())))
