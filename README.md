# Weather on InfluxDB

A Python project that loads five years of hourly weather data for 36 cities into
**InfluxDB**, answers five analytical questions about it with **Flux** queries,
looks for recurring values with **incremental clustering**, and draws the
results.

**[Read the documentation site](https://gandinellipaolo.github.io/weather-influxdb/)**: the project in five minutes, and the code explored package by package.

It was built to show a complete InfluxDB workflow, from time-series ingestion
and data-quality rules to queries, typed results, charts and documentation.

<p align="center">
  <img src="docmaker/docs/3_results/images/q1_Montreal.png" alt="Average temperature per season in Montreal" width="48%">
  <img src="docmaker/docs/3_results/images/clusters_Canada_winter.png" alt="Temperature clusters in Canada, winter" width="48%">
</p>

## What it does

Four programs, each started on its own with a request that says what to run:

| Step | What happens | Command |
|---|---|---|
| **Ingest** | Reads the CSV files, converts Kelvin to Celsius, discards invalid values, tags each point with city, country, coordinates and season, logs humidity and temperature alerts, and writes the points to InfluxDB. | `weather-influx ingest` |
| **Query** | Runs one of five Flux queries (seasonal temperature, daily humidity variation, rainiest day, monthly temperature trends, annual humidity), on all the data or on one season, and saves its tables as Parquet. | `weather-influx query --id 3 --season winter` |
| **Cluster** | Groups the values of a measurement for one country into recurring values, year after year, with the same incremental model, to see whether they changed from 2012 to 2017. | `weather-influx cluster --measurement temperature --group Canada` |
| **Draw** | Draws the saved tables as charts, without touching the database. | `weather-influx draw-queries`, `weather-influx draw-clusters` |

Every saved table carries its schema (types, labels, units, order), so the
charts are drawn from the files alone.

## How the code is organised

```mermaid
flowchart LR
    CLI[cli] --> APP[app]
    APP --> ING[ingestion]
    APP --> QRY[queries]
    APP --> CLU[clustering]
    APP --> VIS[visualization]
    ING --> DB[(InfluxDB)]
    QRY --> DB
    CLU --> DB
    QRY --> RES[("results/<br/>Parquet")]
    CLU --> RES
    RES --> VIS
    VIS --> PNG[("charts/<br/>PNG")]
```

| Package | Responsibility |
|---|---|
| `app` | `WeatherApp`: the use cases as methods, for the command line or any other front end; the only place that creates and connects the objects. |
| `ingestion` | CSV files to InfluxDB points: cleaning, season tags, alert levels. |
| `queries` | The five questions, one class per query, listed in `config/queries.json`. |
| `clustering` | Incremental k-means of one measurement for one country, year by year. |
| `visualization` | Charts of the saved results, as described in `config/charts.json`. |
| `influx` | Shared infrastructure: configuration, the database, a builder of Flux queries. |
| `tabular`, `chartkit`, `configkit` | Reusable packages, independent of this project: typed tables on files, charts, configuration. |

Design choices worth a look: no block decides what to run, the request comes
from outside; which class answers each query and which chart draws each result
are in configuration files, so adding one needs no change to existing code;
the blocks never import each other and share only a file format; configuration
is plain JSON, with secrets only in the environment. The documentation explains
each package with diagrams.

## Getting started

Requirements: Python 3.10 or later and InfluxDB 2.x.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e .
```

**1. Start InfluxDB** and create an organisation, a bucket and an API token from
its web interface.

**2. Get the data.** Download the CSV files of the dataset (see *Data* below)
into `data_raw/`.

**3. Configure.** Set url, organisation and bucket in `config/influx.json`, and
the token in a `.env` file in the repository root (it is not committed):

```dotenv
INFLUX_TOKEN=your-token
```

A variable already set in the environment wins over the file.

**4. Run.**

```powershell
weather-influx ingest                                   # CSV files -> InfluxDB
weather-influx queries                                  # list the queries
weather-influx query --id 3                             # one query, all the data
weather-influx query --id 3 --season winter             # one query, one season
weather-influx groups --measurement temperature         # the countries
weather-influx cluster --measurement temperature --group Canada --season winter
weather-influx draw-queries --id 3                      # charts of query 3
weather-influx draw-clusters                            # charts of the clustering
```

Each command has `--help`. To run everything, call the commands in a loop or
from a scheduler. Alerts raised during ingestion are written to
`logs/ingestion_alerts.log`.

## Documentation

The [documentation site](https://gandinellipaolo.github.io/weather-influxdb/)
is generated by docMaker, a documentation tool I wrote:
the pages written by hand are in `docmaker/docs`, the published site in `docs/`.

## Data

The weather data is the Kaggle dataset
[Historical Hourly Weather Data 2012-2017](https://www.kaggle.com/datasets/selfishgene/historical-hourly-weather-data).
Only the temperature, humidity and weather-description files are used, together
with the city attributes. Check the dataset's licence before redistributing it.
