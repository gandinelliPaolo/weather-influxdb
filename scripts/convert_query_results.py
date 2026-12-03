"""One-off conversion of the query results to the format of the new code.

Reads the CSV files that the old analyses wrote to ``query_results/`` and
writes, to ``results/queries/``, the Parquet tables that ``weather-influx
query`` would write for the same runs: short names (``q3_rain_peak_winter``),
a ``season`` column, and the schema of the query class inside the file. It
uses the query classes themselves for names, schemas and the season column,
so the files are the same as those of a real run.

It then checks the derived tables: recomputed with the new code from the
converted main tables, they must equal the converted old ones.

Usage: python scripts/convert_query_results.py
"""
from pathlib import Path

import pandas as pd

from configkit import JsonConfig
from tabular import ParquetTableRepository
from weather_influx.queries import QueryRegistry
from weather_influx.season import SEASONS

ROOT = Path(__file__).resolve().parents[1]
OLD_DIR = ROOT / "query_results"
NEW_DIR = ROOT / "results" / "queries"

OLD_NAMES = {
    "query_1_temperature_by_city_season": (1, "temperature_city_season"),
    "query_2_humidity_daily_variation": (2, "humidity_daily_variation"),
    "query_3_weather_description_peak": (3, "rain_peak"),
    "query_4_temperature_monthly_average": (4, "temperature_monthly"),
    "query_4_temperature_monthly_trends": (4, "temperature_trends"),
    "query_4_temperature_growing_cities": (4, "growing_cities"),
    "query_4_temperature_declining_cities": (4, "declining_cities"),
    "query_5_humidity_annual_average": (5, "humidity_annual"),
    "query_5_humidity_annual_highest": (5, "humidity_highest"),
    "query_5_humidity_annual_lowest": (5, "humidity_lowest"),
}


class NoDatabase:
    """The registry needs a database; the conversion never queries it."""

    bucket = "unused"

    def query(self, flux):
        raise RuntimeError("the conversion does not query InfluxDB")


def split_name(stem: str) -> tuple[str, str | None]:
    """The old base name and the season of a result file."""
    for season in SEASONS:
        if stem.endswith(f"_{season.name}"):
            return stem[: -len(season.name) - 1], season.name
    return stem, None


def main() -> None:
    registry = QueryRegistry(JsonConfig(ROOT / "config" / "queries.json"), NoDatabase())
    repository = ParquetTableRepository(NEW_DIR)
    converted = {}
    for path in sorted(OLD_DIR.glob("*.csv")):
        base, season = split_name(path.stem)
        query_id, key = OLD_NAMES[base]
        definition = registry.get_definition(query_id)
        data = pd.read_csv(path)
        if key == "rain_peak":
            # the old Query 3 wrote the season itself; the new one adds it like every query
            data = data.drop(columns="season")
        table = definition._table(key, data, season)
        repository.save(table)
        converted[(query_id, key, season)] = table
        print(f"{path.name:50} -> {table.name}.parquet ({len(table.data)} rows)")

    print("\nDerived tables recomputed by the new code:")
    for (query_id, key, season), table in converted.items():
        definition = registry.get_definition(query_id)
        if key != definition.main_key:
            continue
        main_data = table.data.drop(columns="season")
        for derived_key, frame in definition.derive(main_data).items():
            expected = converted.get((query_id, derived_key, season))
            if expected is None:
                continue
            recomputed = definition._table(derived_key, frame, season)
            pd.testing.assert_frame_equal(
                recomputed.data.reset_index(drop=True),
                expected.data.reset_index(drop=True),
                check_dtype=False,
                atol=1e-9,
            )
            print(f"  {recomputed.name}: same as the converted file")


if __name__ == "__main__":
    main()
