from dataclasses import dataclass, field

import pandas as pd

from .schema import Schema


@dataclass(frozen=True)
class Table:
    """A named table together with what its columns mean.

    A value object: name, rows and schema always travel together (to be
    saved, read back or drawn), so they are kept in one object instead of
    being passed around as separate values. Facts about the rows, such as the
    season they refer to, are columns of the data, not extra attributes.

    Attributes:
        name: the table's name; a repository uses it as the file name.
        data: the rows.
        schema: kind, label, unit and order of the columns.
    """

    name: str
    data: pd.DataFrame
    schema: Schema = field(default_factory=Schema)
