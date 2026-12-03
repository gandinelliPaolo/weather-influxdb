"""One-off conversion of the clustering results to the format of the new code.

Reads the CSV files that the old clustering wrote to
``query_results/clusters/<country>/<season>/<country>_<season>_clusters.csv``
and writes, to ``results/clusters/``, the Parquet tables that
``weather-influx cluster --measurement temperature --group <country>
--season <season>`` would write: the name ``clusters_temperature_<country>_<season>``,
the ``cluster`` rank (1 = lowest centroid of the year), the season as its
stored tag (``Winter``), and the schema inside the file. Name and schema come
from ``ClusteringPipeline`` itself.

Usage: python scripts/convert_cluster_results.py
"""
from pathlib import Path

import pandas as pd

from configkit import JsonConfig
from tabular import ParquetTableRepository, Table
from weather_influx.clustering import ClusteringPipeline, ClusteringSettings
from weather_influx.season import Season

ROOT = Path(__file__).resolve().parents[1]
OLD_DIR = ROOT / "query_results" / "clusters"
NEW_DIR = ROOT / "results" / "clusters"
MEASUREMENT = "temperature"


def main() -> None:
    settings = ClusteringSettings.from_config(JsonConfig(ROOT / "config" / "clustering.json"))
    pipeline = ClusteringPipeline(reader=None, settings=settings)
    schema = pipeline.schema(settings.measurement(MEASUREMENT))
    repository = ParquetTableRepository(NEW_DIR)
    for path in sorted(OLD_DIR.glob("*/*/*_clusters.csv")):
        group, season = path.parent.parent.name, path.parent.name
        data = pd.read_csv(path)
        data = data.sort_values(["year", "centroid"], kind="stable")
        data["cluster"] = data.groupby("year").cumcount() + 1
        data["season"] = Season.tag_for(season)
        table = Table(
            pipeline.name_for(MEASUREMENT, group, season),
            schema.apply(data[schema.names].reset_index(drop=True)),
            schema,
        )
        repository.save(table)
        print(f"{path.relative_to(ROOT)} -> {table.name}.parquet ({len(table.data)} rows)")


if __name__ == "__main__":
    main()
