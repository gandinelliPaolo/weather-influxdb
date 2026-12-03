import os
from pathlib import Path

import pandas as pd

from ..paths import PROJECT_ROOT


class RawDataReader:
    """Reads the dataset CSV files as they are, without cleaning the values.

    The measurement files are wide tables: a ``datetime`` column and one column
    per city. Only rows whose ``datetime`` cannot be read are dropped here.

    Args:
        data_dir: folder with the CSV files (``data_raw/`` by default).
    """

    CITIES_FILE = "city_attributes.csv"

    def __init__(self, data_dir: str | os.PathLike[str] | None = None) -> None:
        self.data_dir = Path(data_dir) if data_dir is not None else PROJECT_ROOT / "data_raw"

    def list_csv_files(self) -> list[Path]:
        """All the CSV files of the data folder, sorted by name."""
        if not self.data_dir.exists():
            raise FileNotFoundError(f"Data directory not found: {self.data_dir}")
        return sorted(path for path in self.data_dir.glob("*.csv") if path.is_file())

    def read_cities(self) -> dict[str, dict[str, object]]:
        """Country and coordinates of every city, by city name."""
        path = self.data_dir / self.CITIES_FILE
        if not path.exists():
            raise FileNotFoundError(f"City data not found: {path}")

        frame = pd.read_csv(path, encoding="utf-8")
        return {
            str(row["City"]): {
                "Country": row["Country"],
                "Latitude": row["Latitude"],
                "Longitude": row["Longitude"],
            }
            for _, row in frame.iterrows()
        }

    def read_measurements(self) -> dict[str, pd.DataFrame]:
        """One raw wide table per measurement, named after its file."""
        measurements: dict[str, pd.DataFrame] = {}
        for path in self.list_csv_files():
            if path.name == self.CITIES_FILE:
                continue
            frame = pd.read_csv(path, encoding="utf-8")
            frame["datetime"] = pd.to_datetime(
                frame["datetime"], format="%Y-%m-%d %H:%M:%S", errors="coerce"
            )
            measurements[path.stem] = frame.dropna(subset=["datetime"])
        return measurements
