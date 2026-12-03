"""The command line: reads the arguments, calls the application, shows the outcome.

It builds no object of the project itself: every use case is a method of
:class:`WeatherApp`, which another front end (a web page, a scheduler) can
call in the same way.
"""

import argparse
import logging

from .app import WeatherApp

logger = logging.getLogger(__name__)


def build_parser(app: WeatherApp) -> argparse.ArgumentParser:
    seasons = app.season_names()
    parser = argparse.ArgumentParser(
        prog="weather-influx",
        description="Weather data analysis on InfluxDB.",
    )
    commands = parser.add_subparsers(dest="command", required=True)

    ingest = commands.add_parser("ingest", help="Read the raw CSV files and write them to InfluxDB")
    ingest.add_argument("--data-dir", help="Folder with the CSV files (default: data_raw/)")

    commands.add_parser("queries", help="List the configured queries")

    query = commands.add_parser("query", help="Run one query and save its tables to results/queries/")
    query.add_argument("--id", type=int, required=True, help="The query to run (see the command 'queries')")
    query.add_argument("--season", choices=seasons, help="Restrict the query to this season (default: all the data)")

    groups = commands.add_parser("groups", help="List the groups (countries) that can be clustered")
    groups.add_argument("--measurement", required=True, help="A measurement of config/clustering.json")

    cluster = commands.add_parser(
        "cluster", help="Cluster a measurement for one group, year by year, and save it to results/clusters/"
    )
    cluster.add_argument("--measurement", required=True, help="A measurement of config/clustering.json, such as temperature")
    cluster.add_argument("--group", required=True, help="A value of the group tag, such as a country (see the command 'groups')")
    cluster.add_argument("--season", choices=seasons, help="Restrict the data to this season (default: all the data)")
    draw_queries = commands.add_parser("draw-queries", help="Draw the saved query results to charts/queries/")
    draw_queries.add_argument("--id", type=int, nargs="+", help="Only these queries (default: all)")

    commands.add_parser("draw-clusters", help="Draw the saved clustering results to charts/clusters/")
    return parser


def run(app: WeatherApp, args: argparse.Namespace) -> None:
    """Execute the command in ``args`` with ``app`` and print the outcome."""
    if args.command == "ingest":
        report = app.ingest(args.data_dir)
        for measurement, count in report.written.items():
            logger.info("%s: written %d points", measurement, count)
        logger.info(
            "%d warnings, %d alerts (details in %s)",
            report.warnings, report.alerts, app.alerts_log,
        )
    elif args.command == "queries":
        for query_id, summary in app.list_queries().items():
            print(f"{query_id}  {summary}")
    elif args.command == "query":
        app.run_query(args.id, args.season)
    elif args.command == "groups":
        for group in app.list_groups(args.measurement):
            print(group)
    elif args.command == "cluster":
        app.run_clustering(args.measurement, args.group, args.season)
    elif args.command == "draw-queries":
        logger.info("%d charts", len(app.draw_query_charts(args.id)))
    elif args.command == "draw-clusters":
        logger.info("%d charts", len(app.draw_cluster_charts()))


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    app = WeatherApp()
    parser = build_parser(app)
    args = parser.parse_args()
    try:
        run(app, args)
    except (KeyError, ValueError, RuntimeError) as exc:
        # a refused request or an unreachable server: a message, not a traceback
        parser.exit(2, f"weather-influx {args.command}: error: {exc.args[0] if exc.args else exc}\n")


if __name__ == "__main__":
    main()
