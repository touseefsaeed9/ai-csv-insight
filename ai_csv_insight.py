#!/usr/bin/env python3
"""AI CSV Insight — instant profiling for any CSV file.

Day 2 of building and sharing one small AI/Python project every day.

No API key, no internet, no dependencies: just the Python standard library.
Point it at a CSV file and it reports the shape of the data, the type of
every column, missing values, numeric statistics, most common values,
duplicate rows, and simple data-quality warnings — as a readable report
or as JSON.
"""

from __future__ import annotations

import argparse
import csv
import io
import json
import re
import statistics
import sys
from collections import Counter
from dataclasses import asdict, dataclass, field
from datetime import date, datetime
from pathlib import Path
from typing import Optional

MISSING = {"", "null", "none", "na", "n/a", "nan", "-"}
BOOLEANS = {"true", "false", "yes", "no"}
DATE_FORMATS = ("%Y-%m-%d", "%d/%m/%Y", "%m/%d/%Y", "%Y/%m/%d", "%d-%m-%Y")


@dataclass
class ColumnProfile:
    name: str
    inferred_type: str
    missing: int
    missing_percent: float
    unique: int
    leading_zero_values: int = 0
    top_values: list = field(default_factory=list)
    minimum: Optional[float] = None
    maximum: Optional[float] = None
    mean: Optional[float] = None
    median: Optional[float] = None
    earliest: Optional[str] = None
    latest: Optional[str] = None


@dataclass
class CsvProfile:
    rows: int
    columns: int
    duplicate_rows: int
    column_profiles: list
    warnings: list


def _is_missing(value: str) -> bool:
    return value.strip().lower() in MISSING


def _parse_number(value: str) -> Optional[float]:
    try:
        return float(value.replace(",", "").strip())
    except ValueError:
        return None


def _parse_date(value: str) -> Optional[date]:
    value = value.strip()
    for fmt in DATE_FORMATS:
        try:
            return datetime.strptime(value, fmt).date()
        except ValueError:
            continue
    return None


LEADING_ZERO = re.compile(r"^0\d+$")


def has_leading_zero(value: str) -> bool:
    """True for values like '007' — numeric-looking IDs, not numbers."""
    return bool(LEADING_ZERO.match(value.strip()))


def infer_type(values: list[str]) -> str:
    """Infer a column type from its non-missing values."""
    if not values:
        return "empty"
    lowered = [v.strip().lower() for v in values]
    if all(v in BOOLEANS for v in lowered):
        return "boolean"
    # '007' and '7' can be two different products. If a column of digits
    # contains leading zeros, treat it as an identifier, not a number,
    # so the values are never merged — and flag it for the importer.
    if all(v.strip().isdigit() for v in values) and any(
        has_leading_zero(v) for v in values
    ):
        return "identifier"
    numbers = [_parse_number(v) for v in values]
    if all(n is not None for n in numbers):
        return "integer" if all(float(n).is_integer() for n in numbers) else "number"
    if all(_parse_date(v) is not None for v in values):
        return "date"
    return "text"


def profile_column(name: str, raw_values: list[str], total_rows: int) -> ColumnProfile:
    values = [v.strip() for v in raw_values if not _is_missing(v)]
    missing = total_rows - len(values)
    kind = infer_type(values)
    profile = ColumnProfile(
        name=name,
        inferred_type=kind,
        missing=missing,
        missing_percent=round(100 * missing / total_rows, 1) if total_rows else 0.0,
        unique=len(set(values)),
        leading_zero_values=sum(1 for v in values if has_leading_zero(v)),
        top_values=[{"value": v, "count": c} for v, c in Counter(values).most_common(3)],
    )
    if kind in ("integer", "number") and values:
        numbers = [n for n in (_parse_number(v) for v in values) if n is not None]
        profile.minimum = min(numbers)
        profile.maximum = max(numbers)
        profile.mean = round(statistics.fmean(numbers), 2)
        profile.median = round(statistics.median(numbers), 2)
    if kind == "date" and values:
        dates = [d for d in (_parse_date(v) for v in values) if d is not None]
        profile.earliest = min(dates).isoformat()
        profile.latest = max(dates).isoformat()
    return profile


def profile_csv(text: str) -> CsvProfile:
    """Profile CSV content given as a string."""
    sample = text[:8192]
    try:
        dialect = csv.Sniffer().sniff(sample, delimiters=",;\t|")
    except csv.Error:
        dialect = csv.excel
    reader = csv.DictReader(io.StringIO(text), dialect=dialect)
    if not reader.fieldnames:
        raise ValueError("No header row found — is this a CSV file?")
    headers = [h.strip() for h in reader.fieldnames if h and h.strip()]
    rows = []
    for row in reader:
        cleaned = {h: (row.get(h) or "") for h in headers}
        if any(v.strip() for v in cleaned.values()):
            rows.append(cleaned)

    profiles = [
        profile_column(h, [r[h] for r in rows], len(rows)) for h in headers
    ]
    seen = Counter(tuple(r[h] for h in headers) for r in rows)
    duplicates = sum(count - 1 for count in seen.values() if count > 1)

    warnings = []
    for p in profiles:
        if p.inferred_type == "empty":
            warnings.append(f"Column '{p.name}' is completely empty.")
        elif p.missing_percent >= 30:
            warnings.append(
                f"Column '{p.name}' is {p.missing_percent}% missing."
            )
        if p.unique == 1 and len(rows) > 1:
            warnings.append(f"Column '{p.name}' has the same value in every row.")
        if p.leading_zero_values:
            example = next(
                v for v in (r[p.name].strip() for r in rows) if has_leading_zero(v)
            )
            warnings.append(
                f"Column '{p.name}' has {p.leading_zero_values} leading-zero "
                f"value(s) like '{example}' that look numeric. They are treated "
                f"as identifiers so '{example}' stays distinct from "
                f"'{example.lstrip('0') or '0'}' — import as text if these are "
                f"IDs, or as numbers if they are not."
            )
    if duplicates:
        warnings.append(f"{duplicates} duplicate row(s) found.")

    return CsvProfile(
        rows=len(rows),
        columns=len(headers),
        duplicate_rows=duplicates,
        column_profiles=profiles,
        warnings=warnings,
    )


def render_report(profile: CsvProfile) -> str:
    lines = [
        "AI CSV Insight",
        "=" * 40,
        f"Rows: {profile.rows}   Columns: {profile.columns}   "
        f"Duplicate rows: {profile.duplicate_rows}",
        "",
    ]
    for p in profile.column_profiles:
        lines.append(f"{p.name}  ({p.inferred_type})")
        lines.append(
            f"  missing: {p.missing} ({p.missing_percent}%)   unique: {p.unique}"
        )
        if p.minimum is not None:
            lines.append(
                f"  min: {p.minimum:g}   max: {p.maximum:g}   "
                f"mean: {p.mean:g}   median: {p.median:g}"
            )
        if p.earliest:
            lines.append(f"  range: {p.earliest} to {p.latest}")
        if p.top_values and p.inferred_type in ("text", "boolean", "identifier"):
            top = ", ".join(f"{t['value']} ({t['count']})" for t in p.top_values)
            lines.append(f"  top values: {top}")
    if profile.warnings:
        lines.append("")
        lines.append("Warnings:")
        lines.extend(f"  ! {w}" for w in profile.warnings)
    return "\n".join(lines)


def main(argv: Optional[list] = None) -> int:
    parser = argparse.ArgumentParser(
        description="Profile a CSV file instantly — no dependencies."
    )
    parser.add_argument("file", nargs="?", help="CSV file to profile (default: stdin)")
    parser.add_argument("--json", action="store_true", help="Output JSON instead of a report")
    args = parser.parse_args(argv)

    if args.file:
        text = Path(args.file).read_text(encoding="utf-8-sig")
    else:
        text = sys.stdin.read()

    try:
        profile = profile_csv(text)
    except ValueError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    if args.json:
        print(json.dumps(asdict(profile), indent=2))
    else:
        print(render_report(profile))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
