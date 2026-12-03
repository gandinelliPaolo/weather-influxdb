import os
from pathlib import Path
from typing import Any

from .config_source import ConfigSource


class EnvConfig(ConfigSource):
    """Configuration values from environment variables, for secrets.

    An optional ``.env`` file fills in the variables that are not already set
    in the environment; it never overrides them. Values are strings.

    Example:
        ```python
        secrets = EnvConfig(".env")
        secrets.require("INFLUX_TOKEN")
        ```

    Args:
        dotenv_path: a ``.env`` file with ``NAME=value`` lines; ignored if it
            does not exist.
    """

    def __init__(self, dotenv_path: str | os.PathLike[str] | None = None) -> None:
        self.dotenv_path = Path(dotenv_path) if dotenv_path is not None else None
        self.file_values = self._read_dotenv()

    def get(self, key: str, default: Any = None) -> Any:
        return os.environ.get(key, self.file_values.get(key, default))

    def _read_dotenv(self) -> dict[str, str]:
        if self.dotenv_path is None or not self.dotenv_path.exists():
            return {}
        values = {}
        for line in self.dotenv_path.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            values[key.strip()] = value.strip()
        return values

    def __str__(self) -> str:
        if self.dotenv_path is None:
            return "the environment"
        return f"the environment or {self.dotenv_path}"
