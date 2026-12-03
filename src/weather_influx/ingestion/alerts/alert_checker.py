import logging
from datetime import datetime

from ..thresholds import Thresholds
from .ingestion_alert import IngestionAlert


class AlertChecker:
    """Compares each ingested value with the warning and alert levels.

    A value above the ``alert`` level raises an alert (logged as an error); a
    value above only the ``warning`` level raises a warning. Every event is
    logged and kept in :attr:`events`.

    Args:
        thresholds: where the levels are defined.
        logger: where events are logged (this module's logger by default).
    """

    def __init__(self, thresholds: Thresholds, logger: logging.Logger | None = None) -> None:
        self.thresholds = thresholds
        self.logger = logger or logging.getLogger(__name__)
        self.events: list[IngestionAlert] = []

    def check(
        self, measurement: str, city: str, timestamp: datetime, value: float
    ) -> IngestionAlert | None:
        """Check one value; return the event it raised, or ``None``."""
        limits = self.thresholds.for_measurement(measurement)
        if limits.alert is not None and value > limits.alert:
            kind = "alert"
        elif limits.warning is not None and value > limits.warning:
            kind = "warning"
        else:
            return None

        event = IngestionAlert(kind, measurement, city, timestamp, value)
        self.events.append(event)
        message = f"{kind.upper()}: {measurement}={value:.2f} city={city} time={timestamp}"
        (self.logger.error if kind == "alert" else self.logger.warning)(message)
        return event
