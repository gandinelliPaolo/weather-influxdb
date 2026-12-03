from dataclasses import dataclass

from tabular import Column


@dataclass(frozen=True)
class Season:
    """A meteorological season and the months it covers.

    Attributes:
        name: lowercase key, used in the command line and in file names.
        months: the months of the season.
    """

    name: str
    months: tuple[int, ...]

    @property
    def tag(self) -> str:
        """The value of the ``season`` tag stored on InfluxDB points (``"Winter"``).

        This is the only place that defines how a season is written in the
        database: the ingestion writes it and every query filters on it.
        """
        return self.name.capitalize()

    @staticmethod
    def tag_for(name: str) -> str:
        """The stored tag value for a season name (case does not matter).

        Raises:
            ValueError: if ``name`` is not one of the four seasons.
        """
        for season in SEASONS:
            if season.name == name.lower():
                return season.tag
        raise ValueError(f"unknown season {name!r}; expected one of {[s.name for s in SEASONS]}")


SEASONS = (
    Season("winter", (12, 1, 2)),
    Season("spring", (3, 4, 5)),
    Season("summer", (6, 7, 8)),
    Season("autumn", (9, 10, 11)),
)
"""The four seasons."""

SEASON_COLUMN = Column("season", "category", label="Season", order=tuple(s.tag for s in SEASONS))
"""The ``season`` column of every result: the stored tag (``Winter``), in calendar order."""
