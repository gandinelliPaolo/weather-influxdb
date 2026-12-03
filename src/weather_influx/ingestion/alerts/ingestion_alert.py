from dataclasses import dataclass
from datetime import datetime
from typing import Literal


@dataclass(frozen=True)
class IngestionAlert:
    """One value that crossed a threshold while being ingested."""

    kind: Literal["warning", "alert"]
    measurement: str
    city: str
    timestamp: datetime
    value: float
