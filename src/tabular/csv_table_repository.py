import json
from pathlib import Path

import pandas as pd

from .schema import Schema
from .table import Table
from .table_repository import TableRepository


class CsvTableRepository(TableRepository):
    """Tables as CSV files, readable by eye or in a spreadsheet.

    A CSV file cannot hold types or descriptions, so the schema goes to a file
    beside it, ``<name>.schema.json``; on loading, the schema converts the
    columns back to their kinds. A CSV without that file is loaded with an
    empty schema.
    """

    suffix = ".csv"

    def schema_path(self, name: str) -> Path:
        """The file beside the CSV that holds its schema."""
        return self.directory / f"{name}.schema.json"

    def save(self, table: Table) -> Path:
        self.directory.mkdir(parents=True, exist_ok=True)
        path = self.path(table.name)
        table.data.to_csv(path, index=False, encoding="utf-8", lineterminator="\n")
        self.schema_path(table.name).write_text(
            json.dumps(table.schema.to_dict(), indent=1, ensure_ascii=False), encoding="utf-8"
        )
        return path

    def load(self, name: str) -> Table:
        data = pd.read_csv(self.path(name))
        schema_file = self.schema_path(name)
        values = json.loads(schema_file.read_text(encoding="utf-8")) if schema_file.is_file() else []
        schema = Schema.from_dict(values)
        return Table(name, schema.apply(data), schema)
