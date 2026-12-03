---
hide:
  - navigation
  - toc
---

<div class="dm-hero" markdown>

<div class="dm-hero-text" markdown>

<p class="dm-kicker">Time-series data project</p>

# Weather on InfluxDB

Five years of hourly weather for 36 cities in the United States, Canada and
Israel, loaded into InfluxDB, queried with Flux and grouped with incremental
clustering to see how recurring temperatures change over the years.

[Read the project](doc/1_introduction/overview.md){ .md-button .md-button--primary }
[Explore the code](xray/index.md){ .md-button }

</div>

<div class="dm-hero-picture" markdown>
![Average temperature by season in Montreal](doc/images/hero.png)
</div>

</div>

## Skills shown

<div class="dm-card-grid" markdown>

<div class="dm-card" markdown>
:material-database-clock: Time-series database

InfluxDB: measurements and tags, batch ingestion of millions of points, Flux
queries with windows and aggregates.
</div>

<div class="dm-card" markdown>
:material-chart-scatter-plot: Data analysis

Seasonal statistics, trends, and incremental clustering of recurring values
from 2012 to 2017.
</div>

<div class="dm-card" markdown>
:material-language-python: Python engineering

Packages with one responsibility each, configuration in files, typed tables
saved as Parquet.
</div>

<div class="dm-card" markdown>
:material-chart-line: Visualisation

Charts drawn from the saved results, configured per query, never computed
while drawing.
</div>

</div>

## Technologies

<div class="dm-badges" markdown>
`Python` `InfluxDB` `Flux` `pandas` `scikit-learn` `Parquet` `matplotlib`
</div>
