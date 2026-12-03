from __future__ import annotations

from dataclasses import dataclass

from configkit import ConfigSource


@dataclass(frozen=True)
class InfluxConfig:
    """Connection settings for InfluxDB. Plain immutable data.

    Attributes:
        url: address of the server.
        token: the API token (a secret).
        org: the organisation.
        bucket: the bucket the project reads and writes.
        timeout_ms: timeout of each request in milliseconds; ``None`` for the
            client's default.
    """

    url: str
    token: str
    org: str
    bucket: str
    timeout_ms: int | None = None

    @classmethod
    def from_sources(cls, settings: ConfigSource, secrets: ConfigSource) -> InfluxConfig:
        """Build the settings from two sources: the plain ones and the secrets.

        ``settings`` gives ``url``, ``org``, ``bucket`` and, optionally,
        ``timeout_ms`` (usually ``config/influx.json``); ``secrets`` gives
        ``INFLUX_TOKEN`` (usually the environment or ``.env``).

        Raises:
            KeyError: if a required value is missing.
        """
        timeout_ms = settings.get("timeout_ms")
        return cls(
            url=settings.require("url"),
            token=secrets.require("INFLUX_TOKEN"),
            org=settings.require("org"),
            bucket=settings.require("bucket"),
            timeout_ms=int(timeout_ms) if timeout_ms else None,
        )
