from abc import ABC, abstractmethod

import pandas as pd


class Cleaner(ABC):
    """Turns the raw city columns of one measurement into clean numbers.

    *Pattern: Strategy.* Each measurement is cleaned by the cleaner that suits
    it. The ``datetime`` column is never touched; invalid values become ``NaN``
    and are not written to InfluxDB.
    """

    @abstractmethod
    def clean(self, frame: pd.DataFrame) -> pd.DataFrame:
        """Return a cleaned copy of ``frame``."""

    @staticmethod
    def value_columns(frame: pd.DataFrame) -> list[str]:
        """The city columns: every column except ``datetime``."""
        return [column for column in frame.columns if column != "datetime"]
