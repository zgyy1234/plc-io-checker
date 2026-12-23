#!/usr/bin/env python3
"""PLC I/O point-table checker.

Reads a CSV point table and reports duplicate addresses, duplicate
signal names, missing fields, and addresses that match no common
PLC address pattern. Standard library only.

Example CSV columns (Chinese or English headers both work):
    address,signal,station,module,note
    X100,StartButton,1,InputModule,
"""

from __future__ import annotations

import argparse
import csv
import re
import sys
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path

HEADER_ALIASES = {
    "address": "address", "地址": "address", "点位": "address", "io地址": "address",
    "signal": "signal", "信号": "signal", "信号名": "signal", "名称": "signal",
    "station": "station", "站号": "station", "分站": "station",
    "module": "module", "模块": "module",
    "note": "note", "备注": "note", "注释": "note",
}

# Common patterns: hex-style X/Y/M points (e.g. X28A, Y100)
# and bit-style I/Q/M points (e.g. I0.1, Q1.0).
ADDRESS_PATTERNS = [
    re.compile(r"^[XYM][0-9A-F]+$"),
    re.compile(r"^[IQM]\d+\.\d+$"),
]

SPARE_MARKERS = ("备用", "预留", "spare", "reserved")


@dataclass
class Issue:
    level: str  # "error" or "warning"
    row: int
    message: str

    def __str__(self) -> str:
        return f"[{self.level}] row {self.row}: {self.message}"


def normalize_address(value: str) -> str:
    return value.strip().upper().replace(" ", "")


def is_spare(signal: str, note: str) -> bool:
    text = f"{signal} {note}".lower()
    return any(marker in text for marker in SPARE_MARKERS)


def load_rows(path: Path) -> list[dict]:
    with path.open(newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames is None:
            raise ValueError("CSV has no header row")
        field_map = {}
        for name in reader.fieldnames:
            key = HEADER_ALIASES.get(name.strip().lower())
            if key:
                field_map[name] = key
        if "address" not in field_map.values():
            raise ValueError("CSV needs an address column (address / 地址)")
        rows = []
        for i, raw in enumerate(reader, start=2):  # row 1 is the header
            row = {"_row": i}
            for src, dst in field_map.items():
                row[dst] = (raw.get(src) or "").strip()
            rows.append(row)
        return rows


def check(rows: list[dict]) -> list[Issue]:
    issues: list[Issue] = []
    by_address: dict[str, list[dict]] = defaultdict(list)
    by_signal: dict[str, list[dict]] = defaultdict(list)

    for row in rows:
        address = normalize_address(row.get("address", ""))
        signal = row.get("signal", "").strip()
        note = row.get("note", "")
        spare = is_spare(signal, note)

        if not address:
            issues.append(Issue("error", row["_row"], "missing address"))
            continue
        if not signal and not spare:
            issues.append(Issue("warning", row["_row"],
                                f"{address} has no signal name"))
        if not any(p.match(address) for p in ADDRESS_PATTERNS):
            issues.append(Issue("warning", row["_row"],
                                f"{address} matches no common PLC address pattern"))
        by_address[address].append(row)
        if signal and not spare:
            by_signal[signal].append(row)

    for address, group in by_address.items():
        if len(group) > 1:
            rows_text = ", ".join(str(r["_row"]) for r in group)
            issues.append(Issue("error", group[0]["_row"],
                                f"duplicate address {address} on rows {rows_text}"))
    for signal, group in by_signal.items():
        if len(group) > 1:
            rows_text = ", ".join(str(r["_row"]) for r in group)
            issues.append(Issue("warning", group[0]["_row"],
                                f"duplicate signal name '{signal}' on rows {rows_text}"))

    return sorted(issues, key=lambda i: (i.row, i.level))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Check a PLC I/O point table (CSV).")
    parser.add_argument("csv_file", help="path to the CSV point table")
    args = parser.parse_args(argv)

    try:
        rows = load_rows(Path(args.csv_file))
    except (OSError, ValueError) as exc:
        print(f"cannot read point table: {exc}", file=sys.stderr)
        return 2

    issues = check(rows)
    for issue in issues:
        print(issue)
    errors = sum(1 for i in issues if i.level == "error")
    warnings = len(issues) - errors
    print(f"checked {len(rows)} points: {errors} error(s), {warnings} warning(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
