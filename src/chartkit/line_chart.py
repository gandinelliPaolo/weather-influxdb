import matplotlib.dates as mdates
import pandas as pd
from matplotlib.axes import Axes

from tabular import Schema

from .chart import Chart
from .theme import DEFAULT_THEME, Theme


class LineChart(Chart):
    """Values along an ordered axis (years, days), as lines with markers.

    With ``series``, each value of that column is a separate line, coloured in
    the fixed order of the theme palette, listed in a legend and labelled at
    its end. Integer axes (years) get one tick per value. Date axes get compact
    date labels.

    Args:
        x: the column along the horizontal axis.
        y: the value column.
        series: column whose values are drawn as separate lines, or ``None``.
        theme: how the chart looks.
    """

    def __init__(
        self, x: str, y: str, series: str | None = None, theme: Theme = DEFAULT_THEME
    ) -> None:
        super().__init__(x, y, theme)
        self.series = series

    def title_pad(self) -> float:
        return 30 if self.series else 12

    def draw(self, ax: Axes, data: pd.DataFrame, schema: Schema) -> None:
        if self.series is None:
            self._line(ax, data, self.theme.palette[0])
        else:
            self._series(ax, data, schema)
        ax.grid(axis="y")
        ax.set_xlabel(schema[self.x].title)
        ax.set_ylabel(schema[self.y].axis_label)
        self._format_x(ax, data, schema)

    def _series(self, ax: Axes, data: pd.DataFrame, schema: Schema) -> None:
        groups = list(data.groupby(self.series, sort=True, observed=True))
        if len(groups) > len(self.theme.palette):
            raise ValueError(f"{len(groups)} series but only {len(self.theme.palette)} colours")
        title = schema[self.series].title
        for color, (value, group) in zip(self.theme.palette, groups):
            label = f"{title} {value}"
            ordered = self._line(ax, group, color, label=label)
            ax.annotate(
                label, (ordered[self.x].iloc[-1], ordered[self.y].iloc[-1]),
                xytext=(8, 0), textcoords="offset points", va="center",
                color=self.theme.ink_secondary, fontsize=self.theme.text_size - 1,
            )
        ax.legend(
            loc="lower left", bbox_to_anchor=(0, 1.0), ncol=len(groups),
            borderaxespad=0.3, handlelength=1.5, columnspacing=1.5,
        )

    def _line(
        self, ax: Axes, data: pd.DataFrame, color: str, label: str | None = None
    ) -> pd.DataFrame:
        ordered = data.sort_values(self.x)
        ax.plot(
            ordered[self.x], ordered[self.y], color=color, label=label,
            linewidth=2, marker="o", markersize=5,
            markeredgecolor=self.theme.surface, markeredgewidth=1.2,
        )
        return ordered

    def _format_x(self, ax: Axes, data: pd.DataFrame, schema: Schema) -> None:
        kind = schema[self.x].kind
        if kind == "integer" or pd.api.types.is_integer_dtype(data[self.x]):
            ax.set_xticks(sorted(int(v) for v in data[self.x].dropna().unique()))
        elif kind == "date":
            locator = mdates.AutoDateLocator()
            ax.xaxis.set_major_locator(locator)
            ax.xaxis.set_major_formatter(mdates.ConciseDateFormatter(locator, show_offset=False))
