"""Clean, consistent charts from a DataFrame and its schema.

A small, reusable package: it knows nothing about files, queries or any
project. A :class:`Chart` draws a table and returns a matplotlib figure; the
:class:`Theme` decides how every chart looks.
"""

from .bar_chart import BarChart
from .chart import Chart
from .line_chart import LineChart
from .theme import DEFAULT_THEME, Theme

__all__ = ["BarChart", "Chart", "DEFAULT_THEME", "LineChart", "Theme"]
