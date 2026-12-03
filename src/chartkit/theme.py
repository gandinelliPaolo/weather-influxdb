from contextlib import AbstractContextManager
from dataclasses import dataclass

import matplotlib.pyplot as plt
from matplotlib import font_manager


@dataclass(frozen=True)
class Theme:
    """How every chart looks: colours, text, grid and size.

    The default values are a colour-blind-safe categorical palette and a light,
    quiet frame, so the data stands out. Replace the theme to restyle every
    chart at once.

    Attributes:
        palette: series colours, used in this fixed order and never cycled.
        surface: background colour.
        ink: colour of titles.
        ink_secondary: colour of axis labels, values and legends.
        ink_muted: colour of tick labels.
        grid: colour of the grid lines.
        baseline: colour of the zero line and of the axes.
        font_family: font families, in order of preference.
        title_size: font size of the title.
        text_size: font size of every other text.
        figsize: default figure size in inches.
        dpi: resolution of the saved image.
    """

    palette: tuple[str, ...] = (
        "#2a78d6", "#eb6834", "#1baf7a", "#eda100",
        "#e87ba4", "#008300", "#6250d6", "#e34948",
    )
    surface: str = "#fcfcfb"
    ink: str = "#0b0b0b"
    ink_secondary: str = "#52514e"
    ink_muted: str = "#898781"
    grid: str = "#e1e0d9"
    baseline: str = "#c3c2b7"
    font_family: tuple[str, ...] = ("Segoe UI", "Helvetica", "Arial", "DejaVu Sans")
    title_size: float = 13
    text_size: float = 10
    figsize: tuple[float, float] = (8, 4.5)
    dpi: int = 150

    def installed_fonts(self) -> list[str]:
        """The families of ``font_family`` installed on this machine, in order."""
        installed = {font.name for font in font_manager.fontManager.ttflist}
        return [family for family in self.font_family if family in installed] or ["DejaVu Sans"]

    def context(self) -> AbstractContextManager:
        """A matplotlib context that applies the theme to the charts drawn inside it."""
        return plt.rc_context({
            "figure.facecolor": self.surface,
            "axes.facecolor": self.surface,
            "savefig.facecolor": self.surface,
            # concrete names, not "sans-serif": fonts are resolved when the
            # figure is saved, after this context has been left
            "font.family": self.installed_fonts(),
            "font.size": self.text_size,
            "text.color": self.ink,
            "axes.titlesize": self.title_size,
            "axes.titleweight": "bold",
            "axes.titlelocation": "left",
            "axes.titlepad": 12,
            "axes.titlecolor": self.ink,
            "axes.labelcolor": self.ink_secondary,
            "axes.labelsize": self.text_size,
            "axes.edgecolor": self.baseline,
            "axes.linewidth": 0.8,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.grid": False,
            "axes.axisbelow": True,
            "axes.prop_cycle": plt.cycler(color=list(self.palette)),
            "grid.color": self.grid,
            "grid.linewidth": 0.8,
            "xtick.color": self.baseline,
            "ytick.color": self.baseline,
            "xtick.labelcolor": self.ink_muted,
            "ytick.labelcolor": self.ink_muted,
            "legend.frameon": False,
            "legend.labelcolor": self.ink_secondary,
        })


DEFAULT_THEME = Theme()
"""The theme used when a chart is not given one."""
