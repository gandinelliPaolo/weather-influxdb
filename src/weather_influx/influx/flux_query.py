from dataclasses import dataclass, replace


@dataclass(frozen=True)
class FluxQuery:
    """Builds the text of a Flux query, one step at a time.

    *Pattern: Builder.* Each method adds one Flux step (``|> ...``) and returns a
    **new** query, so a common base can be shared by several queries without
    being changed by them:

    ```python
    base = (FluxQuery(bucket)
            .year_range(2017)
            .measurement_filter("weather_description")
            .field_filter("value"))
    rain_peak = base.daily_aggregation("sum").group_by("city").max()
    str(rain_peak)   # the Flux text
    ```

    Values embedded in string literals (measurement, tag values) are escaped.
    The steps that have no method of their own can be added with :meth:`pipe`.

    Args:
        bucket: the bucket the query reads from.
    """

    bucket: str
    steps: tuple[str, ...] = ()
    imports: tuple[str, ...] = ()

    DATASET_START = "2012-09-01T00:00:00Z"
    DATASET_STOP = "2017-12-01T00:00:00Z"

    # --- time range ---------------------------------------------------------

    def dataset_range(self) -> "FluxQuery":
        """The whole dataset (October 2012 - November 2017)."""
        return self.pipe(f"range(start: {self.DATASET_START}, stop: {self.DATASET_STOP})")

    def year_range(self, year: int) -> "FluxQuery":
        """One calendar year."""
        return self.pipe(f"range(start: {year}-01-01T00:00:00Z, stop: {year + 1}-01-01T00:00:00Z)")

    def month_range(self, year: int, month: int) -> "FluxQuery":
        """One calendar month."""
        next_year, next_month = (year + 1, 1) if month == 12 else (year, month + 1)
        return self.pipe(
            f"range(start: {year}-{month:02d}-01T00:00:00Z, "
            f"stop: {next_year}-{next_month:02d}-01T00:00:00Z)"
        )

    # --- filters ------------------------------------------------------------

    def measurement_filter(self, measurement: str) -> "FluxQuery":
        """Only the points of ``measurement``."""
        return self.pipe(f'filter(fn: (r) => r._measurement == "{self.escape(measurement)}")')

    def field_filter(self, field: str) -> "FluxQuery":
        """Only the values of ``field`` (the ingestion writes one field, ``value``)."""
        return self.pipe(f'filter(fn: (r) => r._field == "{self.escape(field)}")')

    def tag_filter(self, tag: str, value: str) -> "FluxQuery":
        """Only the points whose ``tag`` equals ``value``."""
        return self.pipe(f'filter(fn: (r) => r.{tag} == "{self.escape(value)}")')

    def season_filter(self, season_tag: str | None) -> "FluxQuery":
        """Only one season (the stored tag value, such as ``"Winter"``); no step for ``None``."""
        if season_tag is None:
            return self
        return self.tag_filter("season", season_tag)

    # --- shaping and aggregation -------------------------------------------

    def group_by(self, *columns: str) -> "FluxQuery":
        """One table per combination of ``columns``; the aggregations then work per table."""
        names = ", ".join(f'"{column}"' for column in columns)
        return self.pipe(f"group(columns: [{names}])")

    def daily_aggregation(self, function: str) -> "FluxQuery":
        """One value per day, computed with ``function`` (``"sum"``, ``"min"``, ``"max"``...).

        Each value is stamped with the start of its day (``timeSrc: "_start"``):
        by default InfluxDB stamps a window with its end, which is midnight of
        the next day, so every day would carry the date of the following one.
        """
        return self.pipe(
            f'aggregateWindow(every: 1d, fn: {function}, createEmpty: false, timeSrc: "_start")'
        )

    def mean(self) -> "FluxQuery":
        return self.pipe("mean()")

    def max(self) -> "FluxQuery":
        return self.pipe("max()")

    def min(self) -> "FluxQuery":
        return self.pipe("min()")

    def rename(self, **columns: str) -> "FluxQuery":
        """Rename columns: ``rename(_value="min_humidity")``."""
        pairs = ", ".join(f'{old}: "{new}"' for old, new in columns.items())
        return self.pipe(f"rename(columns: {{{pairs}}})")

    def keep(self, *columns: str) -> "FluxQuery":
        """Drop every column except ``columns``."""
        names = ", ".join(f'"{column}"' for column in columns)
        return self.pipe(f"keep(columns: [{names}])")

    def distinct(self, column: str) -> "FluxQuery":
        """The distinct values of ``column``."""
        return self.pipe(f'distinct(column: "{column}")')

    # --- generic ------------------------------------------------------------

    def pipe(self, step: str) -> "FluxQuery":
        """Add a Flux step written by hand (without the leading ``|>``)."""
        return replace(self, steps=self.steps + (step,))

    def import_package(self, package: str) -> "FluxQuery":
        """Import a Flux package (``"date"``), written at the top of the query."""
        if package in self.imports:
            return self
        return replace(self, imports=self.imports + (package,))

    @staticmethod
    def escape(value: str) -> str:
        """Escape a value so it can be embedded in a Flux string literal."""
        return value.replace("\\", "\\\\").replace('"', '\\"')

    def __str__(self) -> str:
        lines = [f'import "{package}"' for package in self.imports]
        lines.append(f'from(bucket: "{self.escape(self.bucket)}")')
        lines += [f"  |> {step}" for step in self.steps]
        return "\n".join(lines)
