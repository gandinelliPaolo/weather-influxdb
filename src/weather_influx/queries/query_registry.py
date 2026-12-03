from configkit import ClassLoader, ConfigSource

from ..influx import InfluxDatabase
from .query_definition import QueryDefinition


class QueryRegistry:
    """The query definitions of the project, by id, as listed in the configuration.

    The configuration has a ``queries`` object; each key is a query id, each
    value names the class that defines it and, optionally, the arguments of
    its constructor::

        {"queries": {
            "2": {"class": "weather_influx.queries.DailyHumidityVariationQuery",
                  "params": {"year": 2012, "month": 11}}
        }}

    Every definition is created once, when the registry is created, so a
    wrong class name or a wrong parameter is reported before anything runs.
    Adding a query means writing its class and adding one entry to the file.

    Args:
        config: the configuration (usually ``config/queries.json``).
        database: given to every definition, which runs its query there.

    Raises:
        KeyError: if the configuration has no ``queries`` object.
        ImportError, TypeError: if an entry names a class that does not
            exist or is not a ``QueryDefinition``, or gives wrong parameters.
    """

    def __init__(self, config: ConfigSource, database: InfluxDatabase) -> None:
        loader = ClassLoader(QueryDefinition)
        self._definitions: dict[int, QueryDefinition] = {}
        for query_id, entry in config.require("queries").items():
            definition_class = loader.load(entry["class"])
            self._definitions[int(query_id)] = definition_class(database, **entry.get("params", {}))

    @property
    def ids(self) -> list[int]:
        """The ids of the configured queries, sorted."""
        return sorted(self._definitions)

    def get_definition(self, query_id: int) -> QueryDefinition:
        """The definition of the query with ``query_id``: an object that can run it.

        Raises:
            KeyError: if no query has that id.
        """
        if query_id not in self._definitions:
            raise KeyError(f"no query {query_id}; configured: {self.ids}")
        return self._definitions[query_id]
