"""Typed tables on files: what each column means, and repositories that keep it.

A small, reusable package with no dependency on any project. A
:class:`Schema` says what each column of a DataFrame means; a :class:`Table`
keeps the data together with its schema; a :class:`TableRepository` saves
tables as files and reads them back without losing the schema (Parquet, or
CSV with a schema file beside it).
"""

from .column import Column
from .csv_table_repository import CsvTableRepository
from .parquet_table_repository import ParquetTableRepository
from .schema import Schema
from .table import Table
from .table_repository import TableRepository

__all__ = [
    "Column",
    "CsvTableRepository",
    "ParquetTableRepository",
    "Schema",
    "Table",
    "TableRepository",
]
