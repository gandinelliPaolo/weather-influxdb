from __future__ import annotations

from typing import Any

import pandas as pd

from .column import Column


class Schema:
    """The columns of a table, by name.

    Example:
        ```python
        schema = Schema(
            Column("city", "category"),
            Column("average", "number", label="Average temperature", unit="°C"),
        )
        typed = schema.apply(pd.read_csv("result.csv"))
        schema["average"].axis_label   # "Average temperature (°C)"
        ```

    Args:
        columns: the described columns. Columns of the table that are not
            listed are left as they are.
    """

    def __init__(self, *columns: Column) -> None:
        self.columns = {column.name: column for column in columns}

    @property
    def names(self) -> list[str]:
        """Names of the described columns, in declaration order."""
        return list(self.columns)

    def __getitem__(self, name: str) -> Column:
        """The description of ``name``; a plain number column if not described."""
        return self.columns.get(name, Column(name))

    def to_dict(self) -> list[dict[str, Any]]:
        """The described columns as plain values, in order, to store them with the data."""
        return [column.to_dict() for column in self.columns.values()]

    @classmethod
    def from_dict(cls, values: list[dict[str, Any]]) -> Schema:
        """The schema described by ``values``, as written by :meth:`to_dict`."""
        return cls(*(Column.from_dict(column) for column in values))

    def apply(self, data: pd.DataFrame) -> pd.DataFrame:
        """A copy of ``data`` with every described column converted to its kind."""
        typed = data.copy()
        for name, column in self.columns.items():
            if name in typed.columns:
                typed[name] = column.cast(typed[name])
        return typed
