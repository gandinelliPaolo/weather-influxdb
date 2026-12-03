from abc import ABC, abstractmethod

import matplotlib

matplotlib.use("Agg")  # draw to files only, no window
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.axes import Axes  # noqa: E402
from matplotlib.figure import Figure  # noqa: E402

from tabular import Schema  # noqa: E402

from .theme import DEFAULT_THEME, Theme  # noqa: E402


class Chart(ABC):
    """Draws one table as one figure.

    *Pattern: Template Method.* :meth:`render` does what is the same for every
    chart: types the columns with the schema, applies the theme, sets the
    title. Subclasses only implement :meth:`draw`: the marks and axis labels.

    A chart knows column names, not files: saving and naming the figure is
    left to the caller.

    Args:
        x: column on the horizontal axis (the category axis for bars).
        y: column with the values.
        theme: how the chart looks.
    """

    def __init__(self, x: str, y: str, theme: Theme = DEFAULT_THEME) -> None:
        self.x = x
        self.y = y
        self.theme = theme

    def render(
        self, data: pd.DataFrame, schema: Schema | None = None, title: str | None = None
    ) -> Figure:
        """Draw ``data`` and return the figure, to be saved and closed by the caller.

        Args:
            data: the table to draw.
            schema: kind, label, unit and order of the columns. Without it,
                columns keep their names and types.
            title: title of the figure.
        """
        schema = schema or Schema()
        data = schema.apply(data)
        with self.theme.context():
            fig, ax = plt.subplots(figsize=self.figsize(data), dpi=self.theme.dpi)
            self.draw(ax, data, schema)
            if title:
                ax.set_title(title, pad=self.title_pad())
            ax.tick_params(length=0)
        return fig

    def title_pad(self) -> float:
        """Space between the title and the plot; subclasses may need more."""
        return 12

    def figsize(self, data: pd.DataFrame) -> tuple[float, float]:
        """Size of the figure; subclasses may adapt it to the data."""
        return self.theme.figsize

    @abstractmethod
    def draw(self, ax: Axes, data: pd.DataFrame, schema: Schema) -> None:
        """Draw the marks of ``data`` on ``ax`` and label the axes."""
