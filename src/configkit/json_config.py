import json
import os
from pathlib import Path
from typing import Any

from .config_source import ConfigSource


class JsonConfig(ConfigSource):
    """Configuration values from a JSON file whose top level is an object.

    The file is read when the object is created, so a missing or malformed
    file is reported at once.

    Example:
        ```python
        settings = JsonConfig("config/influx.json")
        settings.require("bucket")          # "homework"
        settings.get("timeout_ms", 10_000)
        ```

    Args:
        path: the JSON file.

    Raises:
        FileNotFoundError: if the file does not exist.
        ValueError: if the top level of the file is not an object.
    """

    def __init__(self, path: str | os.PathLike[str]) -> None:
        self.path = Path(path)
        values = json.loads(self.path.read_text(encoding="utf-8"))
        if not isinstance(values, dict):
            raise ValueError(f"{self.path}: the top level must be a JSON object")
        self.values: dict[str, Any] = values

    def get(self, key: str, default: Any = None) -> Any:
        return self.values.get(key, default)

    def __str__(self) -> str:
        return str(self.path)
