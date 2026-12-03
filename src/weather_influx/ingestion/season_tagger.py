import pandas as pd

from ..season import SEASONS


class SeasonTagger:
    """Adds a ``season`` column, derived from the date of each row.

    The column holds the tag value stored in InfluxDB (``Season.tag``).
    """

    def __init__(self) -> None:
        self._season_of_month = {
            month: season.tag for season in SEASONS for month in season.months
        }

    def tag(self, frame: pd.DataFrame) -> pd.DataFrame:
        """Return a copy of ``frame`` with a ``season`` column.

        Raises:
            ValueError: if the frame has no ``datetime`` column.
        """
        if "datetime" not in frame.columns:
            raise ValueError("The DataFrame must contain a 'datetime' column")
        result = frame.copy()
        result["season"] = result["datetime"].dt.month.map(self._season_of_month)
        return result
