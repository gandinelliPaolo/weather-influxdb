import json
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq

from .schema import Schema
from .table import Table
from .table_repository import TableRepository


class ParquetTableRepository(TableRepository):
    """Tables as Parquet files: typed columns, with the schema inside.

    Parquet keeps the type of every column (integers stay integers, dates stay
    dates, an ordered category keeps its order). The schema is stored in the
    file's own key-value metadata, under the key ``tabular.schema``, so a
    single file is enough to read the table back.
    """

    suffix = ".parquet"
    KEY = b"tabular.schema"

    def save(self, table: Table) -> Path:
        self.directory.mkdir(parents=True, exist_ok=True)
        arrow = pa.Table.from_pandas(table.data, preserve_index=False)
        arrow = arrow.replace_schema_metadata({
            **(arrow.schema.metadata or {}),
            self.KEY: json.dumps(table.schema.to_dict()).encode("utf-8"),
        })
        path = self.path(table.name)
        pq.write_table(arrow, path)
        return path

    def load(self, name: str) -> Table:
        arrow = pq.read_table(self.path(name))
        raw = (arrow.schema.metadata or {}).get(self.KEY)
        schema = Schema.from_dict(json.loads(raw) if raw else [])
        return Table(name, schema.apply(arrow.to_pandas()), schema)
