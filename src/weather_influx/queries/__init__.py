"""The analytic queries on InfluxDB: one definition class per query, and a registry."""

from .annual_humidity_query import AnnualHumidityQuery
from .daily_humidity_variation_query import DailyHumidityVariationQuery
from .monthly_temperature_query import MonthlyTemperatureQuery
from .query_definition import QueryDefinition
from .query_registry import QueryRegistry
from .rainy_day_peak_query import RainyDayPeakQuery
from .seasonal_temperature_query import SeasonalTemperatureQuery

__all__ = [
    "AnnualHumidityQuery",
    "DailyHumidityVariationQuery",
    "MonthlyTemperatureQuery",
    "QueryDefinition",
    "QueryRegistry",
    "RainyDayPeakQuery",
    "SeasonalTemperatureQuery",
]
