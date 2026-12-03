from abc import ABC, abstractmethod
from typing import Any


class ConfigSource(ABC):
    """Configuration values, read by key.

    Subclasses decide where the values come from (a JSON file, the
    environment, ...); the code that uses them only sees this interface.
    """

    @abstractmethod
    def get(self, key: str, default: Any = None) -> Any:
        """The value of ``key``, or ``default`` if it is not set."""

    def require(self, key: str) -> Any:
        """The value of ``key``.

        Raises:
            KeyError: if ``key`` is not set, naming the key and the source.
        """
        value = self.get(key)
        if value is None or value == "":
            raise KeyError(f"{key!r} is missing in {self}")
        return value
