from influxdb_client import Point, WritePrecision


class PointBuilder:
    """Builds the InfluxDB point of one observation.

    A point has the measurement name, one field ``value`` and these tags:
    ``city``, the country and coordinates of the city, and ``season``.

    Args:
        cities: country and coordinates by city name (see ``RawDataReader``).
    """

    def __init__(self, cities: dict[str, dict[str, object]]) -> None:
        self.cities = cities

    def build(self, measurement: str, city: str, timestamp, value: float, season: str | None) -> Point:
        point = Point(measurement).field("value", float(value)).tag("city", city)
        for key, tag_value in self.cities.get(city, {}).items():
            point = point.tag(key, str(tag_value))
        if season is not None:
            point = point.tag("season", season)
        return point.time(timestamp, WritePrecision.S)
