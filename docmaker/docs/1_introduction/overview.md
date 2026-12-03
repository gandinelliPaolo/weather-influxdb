# Introduction

Five years of hourly weather for 36 cities in the United States, Canada and
Israel, loaded into **InfluxDB**, a time-series database, and explored with two
independent analyses: questions answered with **Flux** queries, and an
**incremental clustering** that follows how recurring temperatures change from
2012 to 2017.

!!! info "In short"
    A Python application that loads, cleans and tags about 4.8 million
    observations, then answers analytic questions on them and draws the
    results. Every step is a command started on its own.

## What the project does

<div class="dm-card-grid" markdown>

<div class="dm-card dm-card-list" markdown>
:material-database-import: Ingestion

- reads the CSV files and converts the values
- drops impossible values
- tags each value with city, country and season
- raises warnings and alerts on dangerous values
- writes to InfluxDB in batches
</div>

<div class="dm-card dm-card-list" markdown>
:material-database-search: Flux queries

Five questions on temperature, humidity and rain, each saved as a typed table:

- seasonal averages
- daily humidity variation
- rainiest day
- monthly trends
- annual extremes
</div>

<div class="dm-card" markdown>
:material-chart-scatter-plot: Incremental clustering

Mini-batch k-means fed one year at a time, for a country and a season: the
centroids of each year show how the recurring values move.
</div>

<div class="dm-card" markdown>
:material-chart-line: Charts

A separate program draws every saved table as a chart, configured per
result, without computing anything.
</div>

</div>

## Objectives

1. Model the data for InfluxDB: what becomes a tag (city, country, season) and
   what a field (the observed value).
2. Check the quality of the data while it is loaded.
3. Answer analytic questions with Flux: time windows, grouping by tags, filters
   on season and period.
4. Apply incremental clustering to data read from InfluxDB, one batch at a
   time.

## Technologies

<div class="dm-badges" markdown>
`Python` `InfluxDB` `Flux` `pandas` `scikit-learn` `Parquet` `matplotlib`
</div>
