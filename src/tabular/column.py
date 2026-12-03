from __future__ import annotations

from dataclasses import dataclass
from typing import Any, ClassVar

import pandas as pd


@dataclass(frozen=True)
class Column:
    """What one column of a table holds.

    Attributes:
        name: column name in the DataFrame.
        kind: ``"category"`` (labels, such as a city), ``"number"`` (a measured
            value), ``"integer"`` (an ordered count, such as a year or month)
            or ``"date"``.
        label: human-readable name; derived from ``name`` if omitted.
        unit: unit of the values (``"°C"``, ``"%"``), if any.
        order: the natural order of a category column (for example the
            seasons); ``None`` when the order is not meaningful.
    """

    name: str
    kind: str = "number"
    label: str | None = None
    unit: str | None = None
    order: tuple | None = None

    KINDS: ClassVar[tuple[str, ...]] = ("category", "number", "integer", "date")

    def __post_init__(self) -> None:
        if self.kind not in self.KINDS:
            raise ValueError(f"kind must be one of {self.KINDS}, got {self.kind!r}")

    @property
    def title(self) -> str:
        """The label, or the name made readable (``first_average`` -> ``First average``)."""
        return self.label or self.name.replace("_", " ").capitalize()

    @property
    def axis_label(self) -> str:
        """The title followed by the unit, as shown on a chart axis."""
        return f"{self.title} ({self.unit})" if self.unit else self.title

    def to_dict(self) -> dict[str, Any]:
        """The description as plain values, to store it with the data; unset fields are left out."""
        values: dict[str, Any] = {"name": self.name, "kind": self.kind}
        if self.label is not None:
            values["label"] = self.label
        if self.unit is not None:
            values["unit"] = self.unit
        if self.order is not None:
            values["order"] = list(self.order)
        return values

    @classmethod
    def from_dict(cls, values: dict[str, Any]) -> Column:
        """The column described by ``values``, as written by :meth:`to_dict`."""
        order = values.get("order")
        return cls(
            values["name"],
            values.get("kind", "number"),
            values.get("label"),
            values.get("unit"),
            tuple(order) if order is not None else None,
        )

    def cast(self, values: pd.Series) -> pd.Series:
        """Convert ``values`` (for example as read from a CSV) to this kind."""
        if self.kind == "date":
            # one form, whatever the source (CSV text, Python dates, Parquet,
            # times with a zone): UTC without zone, nanosecond resolution
            dates = pd.to_datetime(values, utc=True).dt.tz_localize(None)
            return dates.astype("datetime64[ns]")
        if self.kind == "integer":
            return pd.to_numeric(values).astype("Int64")
        if self.kind == "number":
            return pd.to_numeric(values)
        if self.order is not None:
            return pd.Categorical(values, categories=list(self.order), ordered=True)
        return values
