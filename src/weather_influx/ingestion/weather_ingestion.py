import pandas as pd

from ..influx import InfluxDatabase
from .alerts import AlertChecker
from .cleaning import CleanerFactory
from .ingestion_report import IngestionReport
from .point_builder import PointBuilder
from .raw_data_reader import RawDataReader
from .season_tagger import SeasonTagger


class WeatherIngestion:
    """Loads the dataset into InfluxDB.

    For every measurement: clean the raw values, tag each row with its season,
    turn the wide table (one column per city) into one observation per row,
    check each value against the alert levels, build the points and write them.
    The pipeline only decides the order; each step is done by the class it is
    given.

    Args:
        reader: reads the CSV files.
        cleaners: chooses the cleaner of each measurement.
        season_tagger: adds the season of each row.
        alerts: checks the values against the alert levels.
        database: where the points are written.
    """

    def __init__(
        self,
        reader: RawDataReader,
        cleaners: CleanerFactory,
        season_tagger: SeasonTagger,
        alerts: AlertChecker,
        database: InfluxDatabase,
    ) -> None:
        self.reader = reader
        self.cleaners = cleaners
        self.season_tagger = season_tagger
        self.alerts = alerts
        self.database = database

    def run(self) -> IngestionReport:
        """Ingest every measurement; return how many points were written and how many alerts were raised."""
        builder = PointBuilder(self.reader.read_cities())
        self.database.ensure_bucket()

        written: dict[str, int] = {}
        for measurement, raw in self.reader.read_measurements().items():
            points = []
            observations = self._observations(measurement, raw)
            for timestamp, season, city, value in observations.itertuples(index=False):
                self.alerts.check(measurement, city, timestamp, float(value))
                points.append(builder.build(measurement, city, timestamp, value, season))
            if points:
                self.database.write(points)
                written[measurement] = len(points)
        kinds = [event.kind for event in self.alerts.events]
        return IngestionReport(written, kinds.count("warning"), kinds.count("alert"))

    def _observations(self, measurement: str, raw: pd.DataFrame) -> pd.DataFrame:
        cleaned = self.cleaners.create(measurement).clean(raw)
        tagged = self.season_tagger.tag(cleaned)
        long_format = tagged.melt(
            id_vars=["datetime", "season"], var_name="city", value_name="value"
        )
        return long_format.dropna(subset=["value"])
