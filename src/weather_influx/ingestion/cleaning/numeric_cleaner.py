import pandas as pd

from .cleaner import Cleaner


class NumericCleaner(Cleaner):
    """Reads values as numbers, shifts them by an offset, keeps only valid ones.

    Args:
        offset: added to every value (``-273.15`` converts Kelvin to Celsius).
        valid_range: ``(min, max)``; values outside it, after the offset, are
            discarded. ``None`` keeps every number.
    """

    def __init__(
        self,
        offset: float = 0.0,
        valid_range: tuple[float, float] | None = None,
    ) -> None:
        self.offset = offset
        self.valid_range = valid_range

    def clean(self, frame: pd.DataFrame) -> pd.DataFrame:
        result = frame.copy()
        for column in self.value_columns(result):
            values = pd.to_numeric(result[column], errors="coerce") + self.offset
            if self.valid_range is not None:
                values = values.where(values.between(*self.valid_range))
            result[column] = values
        return result
