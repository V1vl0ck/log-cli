import argparse
import sys
from datetime import date
from pathlib import Path

from logcli.analyzers import LogAnalyzer
from logcli.exceptions import LogReadError, LogWriteError, UnsupportedFormatError
from logcli.factories import (
    create_date_range_filter,
    create_level_filter,
    create_path_filter,
    create_status_filter,
)
from logcli.file_io import write_json
from logcli.logger import setup_logging
from logcli.models import LogFilter, LogRecord
from logcli.pipeline import LogPipeline


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="LogCLI - Web server log analyzer"
    )

    parser.add_argument(
        "-i", "--input",
        type=Path,
        required=True,
        help="Input log file",
    )

    parser.add_argument(
        "-o", "--output",
        type=Path,
        required=True,
        help="Output JSON file",
    )

    parser.add_argument(
        "-m", "--mode",
        choices=["process", "analyze", "stats"],
        required=True,
        help="Processing mode",
    )

    parser.add_argument(
        "-v", "--verbose",
        action="store_true",
        help="Enable verbose logging",
    )

    parser.add_argument(
        "--level",
        choices=["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"],
        help="Filter by log level",
    )

    parser.add_argument(
        "--status",
        type=int,
        help="Filter by HTTP status code",
    )

    parser.add_argument(
        "--path",
        help="Filter by request path",
    )

    parser.add_argument(
        "--start",
        type=date.fromisoformat,
        help="Start date (YYYY-MM-DD)",
    )

    parser.add_argument(
        "--end",
        type=date.fromisoformat,
        help="End date (YYYY-MM-DD)",
    )

    return parser


def build_filters(args: argparse.Namespace) -> list[LogFilter]:
    filters: list[LogFilter] = []

    if args.level is not None:
        filters.append(create_level_filter(args.level))

    if args.status is not None:
        filters.append(create_status_filter(args.status))

    if args.path is not None:
        filters.append(create_path_filter(args.path))

    if args.start is not None or args.end is not None:
        filters.append(
            create_date_range_filter(args.start, args.end)
        )

    return filters


def format_records(records: list[LogRecord]) -> str:
    if not records:
        return "No matching records."

    path_width = max(
        12,
        max(len(record["path"]) for record in records),
    )

    header = (
        f"{'TIMESTAMP':<19}  "
        f"{'LEVEL':<8}  "
        f"{'PATH':<{path_width}}  "
        f"{'STATUS':<6}  "
        "RESPONSE"
    )

    lines = [header, "-" * len(header)]

    for record in records:
        timestamp = record["timestamp"].isoformat(sep=" ")

        lines.append(
            f"{timestamp:<19}  "
            f"{record['level']:<8}  "
            f"{record['path']:<{path_width}}  "
            f"{record['code']:<6}  "
            f"{record['duration_ms']} ms"
        )

    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.status is not None and not 100 <= args.status <= 599:
        parser.error("HTTP status code must be between 100 and 599")

    if (
        args.start is not None
        and args.end is not None
        and args.start > args.end
    ):
        parser.error("Start date must not be later than end date")

    if args.input.resolve() == args.output.resolve():
        parser.error("Input and output files must be different")

    log_file = Path(__file__).parent / "data" / "app.log"

    if log_file.resolve() in (
        args.input.resolve(),
        args.output.resolve(),
    ):
        parser.error("Input and output must not use the application log")

    try:
        logger = setup_logging(log_file, verbose=args.verbose)
    except OSError as exc:
        sys.stderr.write(f"Unable to configure logging: {exc}\n")
        return 2

    try:
        logger.info("Starting LogCLI")

        analyzer = LogAnalyzer.from_file(args.input)

        logger.info("Loaded %d records", len(analyzer))

        filters = build_filters(args)
        pipeline = LogPipeline(filters)

        filtered = analyzer(pipeline.process)

        logger.info("Matched %d records", len(filtered))

        result: list[LogRecord] | dict[str, object]

        if args.mode == "process":
            records = list(filtered)
            result = records

            report = (
                "LOGCLI | Process\n\n"
                f"Total records:    {len(analyzer)}\n"
                f"Matched records:  {len(records)}\n\n"
                f"{format_records(records)}"
            )

        elif args.mode == "analyze":
            errors = filtered.errors_over_period()
            error_counts = LogAnalyzer(errors).count_by_status()

            client_errors = sum(
                count
                for code, count in error_counts.items()
                if 400 <= code <= 499
            )

            server_errors = sum(
                count
                for code, count in error_counts.items()
                if 500 <= code <= 599
            )

            result = {
                "total_requests": len(filtered),
                "total_errors": len(errors),
                "client_errors": client_errors,
                "server_errors": server_errors,
                "errors_by_status": error_counts,
                "errors": errors,
            }

            distribution = "\n".join(
                f"{code:<6} {count}"
                for code, count in sorted(error_counts.items())
            ) or "No errors."

            report = (
                "LOGCLI | Error Analysis\n\n"
                f"Total requests:  {len(filtered)}\n"
                f"HTTP errors:     {len(errors)}\n"
                f"Client errors:   {client_errors}\n"
                f"Server errors:   {server_errors}\n\n"
                "ERROR DISTRIBUTION\n"
                "------------------\n"
                f"{distribution}\n\n"
                "ERROR RECORDS\n\n"
                f"{format_records(errors)}"
            )

        else:
            total_requests = len(filtered)
            total_errors = len(filtered.errors_over_period())
            average_time = filtered.average_response_time()
            frequent_path = filtered.most_frequent_path()
            status_counts = filtered.count_by_status()

            result = {
                "total_requests": total_requests,
                "total_errors": total_errors,
                "average_response_time_ms": average_time,
                "most_frequent_path": frequent_path,
                "requests_by_status": status_counts,
            }

            average_text = (
                f"{average_time:.2f} ms"
                if average_time is not None
                else "N/A"
            )

            distribution = "\n".join(
                f"{code:<6} {count:<6} {count / total_requests:.2%}"
                for code, count in sorted(status_counts.items())
            ) if total_requests else "No records."

            report = (
                "LOGCLI | Statistics\n\n"
                f"Total requests:        {total_requests}\n"
                f"HTTP errors:           {total_errors}\n"
                f"Average response:      {average_text}\n"
                f"Most frequent path:    {frequent_path or 'N/A'}\n\n"
                "HTTP STATUS DISTRIBUTION\n"
                "------------------------\n"
                f"{distribution}"
            )

        write_json(args.output, result)

        logger.info("Results saved to %s", args.output)

        sys.stdout.write(
            f"{report}\n\n"
            f"Saved to: {args.output}\n"
        )

        return 0

    except LogReadError as exc:
        logger.error("%s", exc)
        return 1

    except LogWriteError as exc:
        logger.error("%s", exc)
        return 2

    except UnsupportedFormatError as exc:
        logger.error("%s", exc)
        return 3


if __name__ == "__main__":
    raise SystemExit(main())