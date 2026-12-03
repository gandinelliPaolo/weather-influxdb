import numpy as np
import pandas as pd

from .cleaner import Cleaner


class RainFlagCleaner(Cleaner):
    """Turns weather descriptions into 1 (the text mentions rain) or 0.

    A missing description stays missing, so it is not written to InfluxDB.
    """

    def clean(self, frame: pd.DataFrame) -> pd.DataFrame:
        result = frame.copy()
        for column in self.value_columns(result):
            text = result[column].astype("string")
            flag = text.str.lower().str.contains("rain", na=False).astype("float64")
            result[column] = flag.where(text.notna(), np.nan)
        return result
