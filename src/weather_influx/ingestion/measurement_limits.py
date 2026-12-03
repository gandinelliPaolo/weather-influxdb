from dataclasses import dataclass


@dataclass(frozen=True)
class MeasurementLimits:
    """Limits of one measurement. Any of them can be absent (``None``).

    Attributes:
        min: lowest valid value; lower values are discarded at ingestion.
        max: highest valid value; higher values are discarded at ingestion.
        warning: values above this raise a warning.
        alert: values above this raise an alert.
    """

    min: float | None = None
    max: float | None = None
    warning: float | None = None
    alert: float | None = None

    @property
    def valid_range(self) -> tuple[float, float] | None:
        """``(min, max)`` when both are defined, otherwise ``None``."""
        if self.min is None or self.max is None:
            return None
        return (self.min, self.max)
