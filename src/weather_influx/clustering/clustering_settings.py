from __future__ import annotations

from dataclasses import dataclass

from configkit import ConfigSource
from tabular import Column


@dataclass(frozen=True)
class ClusteringSettings:
    """What the clustering may run on and how: plain immutable data.

    Attributes:
        measurements: the measurements that can be clustered, by name, each
            with its label and unit.
        group_tag: the tag whose values are the groups (``Country``).
        num_clusters: how many recurring values to look for.
        years: the years fed to the model, in order.
    """

    measurements: dict[str, Column]
    group_tag: str
    num_clusters: int
    years: tuple[int, ...]

    @classmethod
    def from_config(cls, config: ConfigSource) -> ClusteringSettings:
        """Read the settings from a configuration such as::

            {"measurements": {"temperature": {"label": "Temperature", "unit": "°C"}},
             "group_tag": "Country", "num_clusters": 4,
             "years": [2012, 2013, 2014, 2015, 2016, 2017]}

        Raises:
            KeyError: if a value is missing.
        """
        measurements = {
            name: Column(name, label=values.get("label"), unit=values.get("unit"))
            for name, values in config.require("measurements").items()
        }
        return cls(
            measurements=measurements,
            group_tag=config.require("group_tag"),
            num_clusters=int(config.require("num_clusters")),
            years=tuple(int(year) for year in config.require("years")),
        )

    def measurement(self, name: str) -> Column:
        """The measurement called ``name``, with its label and unit.

        Raises:
            KeyError: if it is not one of the configured measurements.
        """
        if name not in self.measurements:
            raise KeyError(f"cannot cluster {name!r}; configured: {sorted(self.measurements)}")
        return self.measurements[name]
