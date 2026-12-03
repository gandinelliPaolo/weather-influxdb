from ..thresholds import Thresholds
from .cleaner import Cleaner
from .numeric_cleaner import NumericCleaner
from .rain_flag_cleaner import RainFlagCleaner


class CleanerFactory:
    """Chooses the cleaner for a measurement.

    *Pattern: Factory.* The valid range of a measurement comes from the
    thresholds file, so adding a range for a new measurement needs no code.
    What is fixed here is what the data itself requires: temperatures arrive
    in Kelvin, and weather descriptions are text.

    Args:
        thresholds: where the valid ranges are defined.
    """

    UNIT_OFFSETS = {"temperature": -273.15}
    """Offset that converts the raw value to the stored unit (Kelvin to Celsius)."""

    TEXT_MEASUREMENTS = ("weather_description",)
    """Measurements whose raw values are text, not numbers."""

    def __init__(self, thresholds: Thresholds) -> None:
        self.thresholds = thresholds

    def create(self, measurement: str) -> Cleaner:
        """The cleaner to use for ``measurement``."""
        if measurement in self.TEXT_MEASUREMENTS:
            return RainFlagCleaner()
        return NumericCleaner(
            offset=self.UNIT_OFFSETS.get(measurement, 0.0),
            valid_range=self.thresholds.for_measurement(measurement).valid_range,
        )
