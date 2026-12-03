import os
from abc import ABC, abstractmethod
from pathlib import Path

from .table import Table


class TableRepository(ABC):
    """Saves tables as files in one folder and reads them back, schema included.

    A service object, not a value: it holds no table, only the folder where
    tables are kept. *Pattern: Repository*, with the file format as a
    *Strategy*: subclasses choose the format; whoever saves or loads tables
    only sees this interface, so the format can be changed where the
    repository is created.

    Args:
        directory: the folder of the files; created when the first table is saved.
    """

    suffix: str
    """File extension of the format, such as ``".parquet"``."""

    def __init__(self, directory: str | os.PathLike[str]) -> None:
        self.directory = Path(directory)

    def path(self, name: str) -> Path:
        """The file of the table called ``name``."""
        return self.directory / f"{name}{self.suffix}"

    def exists(self, name: str) -> bool:
        """Whether a table called ``name`` has been saved."""
        return self.path(name).is_file()

    def names(self) -> list[str]:
        """The names of the saved tables, sorted."""
        if not self.directory.is_dir():
            return []
        return sorted(path.stem for path in self.directory.glob(f"*{self.suffix}"))

    @abstractmethod
    def save(self, table: Table) -> Path:
        """Write ``table`` and return the path of its file."""

    @abstractmethod
    def load(self, name: str) -> Table:
        """Read the table called ``name``, with its schema.

        Raises:
            FileNotFoundError: if no such table has been saved.
        """
