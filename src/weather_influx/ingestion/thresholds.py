from __future__ import annotations

from configkit import ConfigSource

from .measurement_limits import MeasurementLimits


class Thresholds:
    """The limits of every measurement that has some.

    This is the single place where valid ranges and alert levels are defined:
    cleaning uses ``min`` and ``max``, the alert checker uses ``warning`` and
    ``alert``.

    Args:
        limits: limits by measurement name.
    """

    def __init__(self, limits: dict[str, MeasurementLimits]) -> None:
        self.limits = limits

    @classmethod
    def from_config(cls, config: ConfigSource) -> Thresholds:
        """Read the limits from a configuration with a ``measurements`` object::

            {"measurements": {
                "humidity": {"min": 0, "max": 100, "warning": 90, "alert": 98}
            }}

        Raises:
            KeyError: if the configuration has no ``measurements`` object.
        """
        return cls({
            name: MeasurementLimits(**values)
            for name, values in config.require("measurements").items()
        })

    def for_measurement(self, measurement: str) -> MeasurementLimits:
        """Limits of ``measurement``; all ``None`` if it has none."""
        return self.limits.get(measurement, MeasurementLimits())
