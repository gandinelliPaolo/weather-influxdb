# Data

The [Historical Hourly Weather Data](https://www.kaggle.com/datasets/selfishgene/historical-hourly-weather-data)
dataset from Kaggle: hourly observations for 36 cities, from October 2012 to
November 2017, about 45,000 hours per city.

## What is used

| Measurement | Source file | Unit | Values per city |
|---|---|---|---|
| temperature | `temperature.csv` | Kelvin, converted to °C | ~45,000 |
| humidity | `humidity.csv` | % | ~45,000 |
| weather description | `weather_description.csv` | text (`light rain`, `sky is clear`…) | ~45,000 |

A fourth file, `city_attributes.csv`, gives the country and the coordinates of
each city. The measurement files are wide tables: one row per hour, one column
per city, missing hours left empty.

## How it is stored in InfluxDB

Each observation becomes one **point**: the measurement name, the value as a
**field**, and the context as **tags**, so that queries can filter and group
on them.

<div class="dm-card-grid" markdown>

<div class="dm-card" markdown>
:material-tag-outline: Tags

city, country, latitude, longitude, season (derived from the month).
</div>

<div class="dm-card" markdown>
:material-numeric: Field

the observed value: °C, %, or the text of the description.
</div>

<div class="dm-card" markdown>
:material-clock-outline: Time

one point per city and hour.
</div>

</div>

## Quality checks while loading

| Check | Rule | Effect |
|---|---|---|
| Impossible temperature | outside −50 … 50 °C | value dropped |
| Impossible humidity | outside 0 … 100 % | value dropped |
| High humidity | above 90 % / 98 % | warning / alert |
| Extreme heat | above 45 °C | alert |

!!! note
    The limits are written once, in a configuration file; warnings and alerts
    are saved in a log and summarised at the end of the load.
