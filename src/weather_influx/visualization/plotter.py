import calendar
import os
import re
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

from chartkit import Chart
from tabular import Table


class Plotter:
    """Draws a table as PNG files: one chart, or one per group of rows.

    The file names come from the table: ``<table name>.png``, or, when the
    rows are split into groups, ``<table name>/<group values>.png``. Results
    of different seasons have different table names, so their charts never
    overwrite each other.

    The title is a template filled with the values that are the same on
    every row of the chart, such as ``{city}`` in a chart of one city or
    ``{season}`` in a seasonal result; ``{season}`` is ``all seasons`` when the data
    is not restricted to a season, and ``{month_name}`` is added when there is
    a ``month``.

    Args:
        chart: draws one group of rows.
        title: template of the title, such as ``"Average temperature - {city}"``.
        group_by: the columns whose values split the rows into one chart each.
    """

    def __init__(self, chart: Chart, title: str, group_by: tuple[str, ...] = ()) -> None:
        self.chart = chart
        self.title = title
        self.group_by = tuple(group_by)

    def plot(self, table: Table, output_dir: str | os.PathLike[str]) -> list[Path]:
        """Write the charts of ``table`` under ``output_dir`` and return their paths."""
        if table.data.empty:
            return []
        paths = []
        for values, group in self._groups(table.data):
            figure = self.chart.render(group, table.schema, self._title(group))
            try:
                path = self._path(Path(output_dir), table.name, values)
                figure.savefig(path, bbox_inches="tight")
                paths.append(path)
            finally:
                plt.close(figure)
        return paths

    def _groups(self, data: pd.DataFrame):
        if not self.group_by:
            yield (), data
            return
        for key, group in data.groupby(list(self.group_by), sort=True, observed=True):
            yield (key if isinstance(key, tuple) else (key,)), group

    def _title(self, group: pd.DataFrame) -> str:
        context = {
            column: values.iloc[0]
            for column, values in group.items()
            if values.nunique(dropna=False) == 1
        }
        if pd.isna(context.get("season", None)):
            context["season"] = "all seasons"
        if "month" in context:
            context["month_name"] = calendar.month_name[int(context["month"])]
        # a placeholder without a value is left as it is
        return re.sub(r"\{(\w+)\}", lambda m: str(context.get(m.group(1), m.group(0))), self.title)

    @staticmethod
    def _path(output_dir: Path, name: str, values: tuple) -> Path:
        if values:
            path = output_dir / name / ("_".join(str(value) for value in values) + ".png")
        else:
            path = output_dir / f"{name}.png"
        path.parent.mkdir(parents=True, exist_ok=True)
        return path

