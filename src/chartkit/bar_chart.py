import pandas as pd
from matplotlib.axes import Axes

from tabular import Schema

from .chart import Chart
from .theme import DEFAULT_THEME, Theme


class BarChart(Chart):
    """One bar per category, with its value at the tip.

    The bars follow the order of the category column when its schema gives
    one (for example the seasons). Otherwise they are sorted by value, largest
    first. From ``horizontal_from`` categories on, the bars are horizontal, so
    long names stay readable without rotating them.

    Args:
        x: the category column.
        y: the value column.
        horizontal_from: number of categories from which bars become horizontal.
        theme: how the chart looks.
    """

    BAR_SIZE = 0.6

    def __init__(
        self, x: str, y: str, horizontal_from: int = 8, theme: Theme = DEFAULT_THEME
    ) -> None:
        super().__init__(x, y, theme)
        self.horizontal_from = horizontal_from

    def figsize(self, data: pd.DataFrame) -> tuple[float, float]:
        width, height = self.theme.figsize
        if self._horizontal(data):
            return width, max(height, 0.26 * len(data) + 1.2)
        return width, height

    def draw(self, ax: Axes, data: pd.DataFrame, schema: Schema) -> None:
        data = self._ordered(data)
        categories = data[self.x].astype(str).to_list()
        values = data[self.y].astype("float64").to_list()
        color = self.theme.palette[0]
        category, value = schema[self.x], schema[self.y]

        if self._horizontal(data):
            bars = ax.barh(categories[::-1], values[::-1], height=self.BAR_SIZE, color=color)
            ax.axvline(0, color=self.theme.baseline, linewidth=0.8)
            ax.grid(axis="x")
            ax.set_xlabel(value.axis_label)
            ax.spines["left"].set_visible(False)
            ax.margins(x=0.08, y=0.01)
        else:
            bars = ax.bar(categories, values, width=self.BAR_SIZE, color=color)
            ax.axhline(0, color=self.theme.baseline, linewidth=0.8)
            ax.grid(axis="y")
            ax.set_xlabel(category.title)
            ax.set_ylabel(value.axis_label)
            ax.spines["bottom"].set_visible(False)
            ax.margins(y=0.1)

        ax.bar_label(
            bars, fmt=self._format(values), padding=3,
            color=self.theme.ink_secondary, fontsize=self.theme.text_size - 1,
        )

    def _horizontal(self, data: pd.DataFrame) -> bool:
        return data[self.x].nunique() >= self.horizontal_from

    def _ordered(self, data: pd.DataFrame) -> pd.DataFrame:
        column = data[self.x]
        if isinstance(column.dtype, pd.CategoricalDtype) and column.cat.ordered:
            return data.sort_values(self.x)
        return data.sort_values(self.y, ascending=False)

    @staticmethod
    def _format(values: list[float]) -> str:
        """No decimals for counts and large values, one decimal otherwise."""
        numbers = pd.Series(values, dtype="float64").dropna()
        if numbers.empty or (numbers % 1 == 0).all() or numbers.abs().max() >= 100:
            return "{:,.0f}"
        return "{:,.1f}"
