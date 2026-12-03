from dataclasses import dataclass


@dataclass(frozen=True)
class IngestionReport:
    """What an ingestion did.

    A value object returned by :meth:`WeatherIngestion.run`; the details of
    every warning and alert are in the alerts log.

    Attributes:
        written: number of points written, by measurement.
        warnings: values above a warning level.
        alerts: values above an alert level.
    """

    written: dict[str, int]
    warnings: int
    alerts: int
