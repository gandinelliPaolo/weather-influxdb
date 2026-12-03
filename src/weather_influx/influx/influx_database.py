from __future__ import annotations

from collections.abc import Iterable

from influxdb_client import InfluxDBClient, Point
from influxdb_client.client.flux_table import FluxRecord
from urllib3.exceptions import HTTPError

from .influx_config import InfluxConfig


class InfluxDatabase:
    """The InfluxDB bucket of the project: run Flux queries and write points.

    It owns the one ``InfluxDBClient`` of a run, which nobody else sees. Use it
    as a context manager: ``with InfluxDatabase(config) as database:`` opens
    the client and closes it on exit, even when an error occurs; closing also
    flushes the pending writes.

    Args:
        config: url, token, organisation and bucket.
    """

    def __init__(self, config: InfluxConfig) -> None:
        self.config = config
        self._client = InfluxDBClient(
            url=config.url,
            token=config.token,
            org=config.org,
            timeout=config.timeout_ms,
        )
        self._write_api = None

    @property
    def bucket(self) -> str:
        """The bucket that queries read from and points are written to."""
        return self.config.bucket

    def query(self, flux: str) -> list[FluxRecord]:
        """Run ``flux`` and return all records of all result tables.

        Raises:
            RuntimeError: if InfluxDB cannot be reached.
        """
        records: list[FluxRecord] = []
        try:
            for table in self._client.query_api().query(flux):
                records.extend(table.records)
        except HTTPError as exc:
            raise RuntimeError(
                "Cannot reach InfluxDB: check that the service is running "
                "and that INFLUX_URL is correct"
            ) from exc
        return records

    def ensure_bucket(self) -> None:
        """Create the bucket if it does not exist yet."""
        buckets = self._client.buckets_api()
        if buckets.find_bucket_by_name(self.bucket):
            return
        buckets.create_bucket(bucket_name=self.bucket, org=self.config.org)

    def write(self, points: Iterable[Point]) -> None:
        """Write ``points`` to the bucket."""
        if self._write_api is None:
            self._write_api = self._client.write_api()
        self._write_api.write(bucket=self.bucket, org=self.config.org, record=list(points))

    def close(self) -> None:
        self._client.close()

    def __enter__(self) -> InfluxDatabase:
        return self

    def __exit__(self, *exc_info: object) -> None:
        self.close()
