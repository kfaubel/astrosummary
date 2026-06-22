from __future__ import annotations

import argparse
import re
import sys
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path


FILTER_ORDER = ["L", "R", "G", "B", "S", "H", "O"]
FILENAME_RE = re.compile(
    r"^(?P<date>\d{4}-\d{2}-\d{2})_\d{2}-\d{2}-\d{2}_(?P<filter>[LRGBSHO])_.*?(?P<exposure>\d+(?:\.\d+)?)s_.*\.fits$",
    re.IGNORECASE,
)


@dataclass(frozen=True)
class SummaryRow:
    filter_name: str
    date: str
    file_count: int
    total_exposure_minutes: float


@dataclass(frozen=True)
class DisplayRow:
    filter_name: str
    date: str
    file_count: int
    total_exposure_minutes: float
    right_align_date: bool = False


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Summarize astrophotography LIGHT frames by filter and date."
    )
    parser.add_argument(
        "root",
        nargs="?",
        default=".",
        help="Top-level project directory containing the Data folder (defaults to current directory).",
    )
    return parser.parse_args(argv)


def extract_frame_info(filename: str) -> tuple[str, str, float] | None:
    match = FILENAME_RE.match(filename)
    if match is None:
        return None

    date = match.group("date")
    filter_name = match.group("filter").upper()
    exposure_seconds = float(match.group("exposure"))
    return date, filter_name, exposure_seconds


def collect_summary_rows(root: Path) -> list[SummaryRow]:
    data_dir = root / "Data"
    if not data_dir.is_dir():
        raise FileNotFoundError(f"Data folder not found: {data_dir}")

    grouped: dict[tuple[str, str], list[float]] = defaultdict(lambda: [0, 0.0])

    for light_dir in data_dir.rglob("LIGHT"):
        if not light_dir.is_dir():
            continue

        for file_path in light_dir.iterdir():
            if not file_path.is_file():
                continue

            extracted = extract_frame_info(file_path.name)
            if extracted is None:
                continue

            date, filter_name, exposure_seconds = extracted
            key = (filter_name, date)
            grouped[key][0] += 1
            grouped[key][1] += exposure_seconds

    rows: list[SummaryRow] = []
    by_filter: dict[str, list[tuple[str, int, float]]] = defaultdict(list)

    for (filter_name, date), (file_count, exposure_seconds) in grouped.items():
        by_filter[filter_name].append((date, file_count, exposure_seconds))

    for filter_name in FILTER_ORDER:
        entries = sorted(by_filter.get(filter_name, []), key=lambda item: item[0])
        if not entries:
            continue

        total_files = 0
        total_exposure_seconds = 0.0

        for date, file_count, exposure_seconds in entries:
            total_files += file_count
            total_exposure_seconds += exposure_seconds
            rows.append(
                SummaryRow(
                    filter_name=filter_name,
                    date=date,
                    file_count=file_count,
                    total_exposure_minutes=exposure_seconds / 60.0,
                )
            )

        rows.append(
            SummaryRow(
                filter_name=filter_name,
                date="Total",
                file_count=total_files,
                total_exposure_minutes=total_exposure_seconds / 60.0,
            )
        )

    return rows


def build_grand_total_row(rows: list[SummaryRow]) -> SummaryRow:
    total_files = sum(row.file_count for row in rows if row.date != "Total")
    total_exposure_minutes = sum(
        row.total_exposure_minutes for row in rows if row.date != "Total"
    )
    return SummaryRow(
        filter_name="Grand Total",
        date="",
        file_count=total_files,
        total_exposure_minutes=total_exposure_minutes,
    )


def format_table(rows: list[SummaryRow]) -> str:
    headers = ["Filter", "Date", "Files", "Exposure Time (min)"]
    display_rows: list[DisplayRow | None] = []
    for index, row in enumerate(rows):
        display_rows.append(
            DisplayRow(
                filter_name=row.filter_name,
                date=row.date,
                file_count=row.file_count,
                total_exposure_minutes=row.total_exposure_minutes,
                right_align_date=row.date == "Total",
            )
        )
        if row.date == "Total" and index != len(rows) - 1:
            display_rows.append(None)

    if rows:
        display_rows.append(None)
        grand_total_row = build_grand_total_row(rows)
        display_rows.append(
            DisplayRow(
                filter_name=grand_total_row.filter_name,
                date=grand_total_row.date,
                file_count=grand_total_row.file_count,
                total_exposure_minutes=grand_total_row.total_exposure_minutes,
            )
        )

    widths = [len(header) for header in headers]
    for row in display_rows:
        if row is None:
            continue

        values = [
            row.filter_name,
            row.date,
            str(row.file_count),
            str(round(row.total_exposure_minutes)),
        ]
        for index, value in enumerate(values):
            widths[index] = max(widths[index], len(value))

    def format_row(row: DisplayRow | list[str]) -> str:
        if isinstance(row, DisplayRow):
            date_value = f"{row.date:>{widths[1]}}" if row.right_align_date else f"{row.date:<{widths[1]}}"
            return (
                f"{row.filter_name:<{widths[0]}} | "
                f"{date_value} | "
                f"{row.file_count:>{widths[2]}} | "
                f"{round(row.total_exposure_minutes):>{widths[3]}}"
            )

        values = row
        return (
            f"{values[0]:<{widths[0]}} | "
            f"{values[1]:<{widths[1]}} | "
            f"{values[2]:>{widths[2]}} | "
            f"{values[3]:>{widths[3]}}"
        )

    separator = "-+-".join("-" * width for width in widths)
    lines = [format_row(headers), separator]

    for row in display_rows:
        if row is None:
            lines.append(separator)
            continue

        lines.append(format_row(row))

    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    root = Path(args.root).expanduser().resolve()

    try:
        rows = collect_summary_rows(root)
    except FileNotFoundError as exc:
        print(str(exc), file=sys.stderr)
        return 1

    if not rows:
        print("No matching FITS files found under Data/**/LIGHT.")
        return 0

    print(format_table(rows))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())