#!/usr/bin/env python3
"""Fill rate per column for a kstack CSV, plus value cells that lack a source.

Convention: every data column `x` has a sibling `x_source` (URL) and, for
numbers, names and dates, `x_quote`. An empty cell means unknown.

Usage:
  csv_fill_rate.py FILE.csv [--key domain] [--allow-source NAME ...] [--strict] [--max-list 50]

Prints one line per value column: filled, rows, fill %, missing_source.
Then lists every filled value cell whose `x_source` is empty or not an
http(s) URL, every source or quote that sits next to an empty value, and
the value columns that have no `x_source` column at all.

--allow-source NAME accepts a non-URL source with that exact text, case-insensitive
(use it for the `people` or `email` provider name that k-enrich records as the source).

Exit code: 0, or 1 with --strict when any problem cell is listed. 2 on bad input.
Standard library only.
"""
from __future__ import annotations

import argparse
import csv
import sys

SIBLINGS = ("_source", "_quote")
# Columns that never need their own source: derived values, or covered by the parent column's source.
EXEMPT_PREFIX = ("score",)
# Derived by k-find or k-compete, not read off a page.
EXEMPT_COLS = {"mentions", "found_via", "evidence_type", "evidence_count", "note", "notes"}
SKIP = {"company", "name"}  # row labels: sourced only when they have their own _source column
EXEMPT_SUFFIX = ("_date",)


def filled(v: str | None) -> bool:
    return bool(v and v.strip())


def is_url(v: str) -> bool:
    return v.strip().lower().startswith(("http://", "https://"))


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("file")
    ap.add_argument("--key", default="domain", help="key column (default: domain, else first column)")
    ap.add_argument("--allow-source", action="append", default=[], metavar="NAME",
                    help="non-URL source text to accept, such as a provider name (repeatable)")
    ap.add_argument("--strict", action="store_true", help="exit 1 when any problem cell is found")
    ap.add_argument("--max-list", type=int, default=50, help="max problem cells to list (default 50)")
    args = ap.parse_args()
    allowed = {a.strip().lower() for a in args.allow_source}

    try:
        with open(args.file, newline="", encoding="utf-8-sig") as f:
            reader = csv.DictReader(f)
            header = reader.fieldnames or []
            rows = list(reader)
    except OSError as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    if not header:
        print("error: no header row", file=sys.stderr)
        return 2

    cols = set(header)
    key = args.key if args.key in cols else header[0]

    def parent(col: str) -> str | None:
        for suf in SIBLINGS:
            if col.endswith(suf) and col[: -len(suf)] in cols:
                return col[: -len(suf)]
        return None

    value_cols = [c for c in header if c != key and parent(c) is None]
    n = len(rows)
    problems: list[str] = []
    unsourced_cols: list[str] = []
    table: list[tuple[str, str, str, str, str]] = []

    for c in value_cols:
        src = c + "_source"
        has_src = src in cols
        exempt = (c in EXEMPT_COLS or c in SKIP or c.startswith(EXEMPT_PREFIX)
                  or (c.endswith(EXEMPT_SUFFIX) and c[: -len("_date")] in cols))
        n_filled = missing = 0
        for i, r in enumerate(rows, start=2):  # line 1 is the header
            rid = f"line {i} ({r.get(key) or '?'})"
            if filled(r.get(c)):
                n_filled += 1
                if has_src:
                    s = r.get(src) or ""
                    if not filled(s):
                        missing += 1
                        problems.append(f"{rid}: {c} = {r[c].strip()!r} has no {src}")
                    elif not is_url(s) and s.strip().lower() not in allowed:
                        missing += 1
                        problems.append(f"{rid}: {src} = {s.strip()!r} is not an http(s) URL")
            else:
                for suf in SIBLINGS:
                    if filled(r.get(c + suf)):
                        problems.append(f"{rid}: {c}{suf} is filled but {c} is empty")
        if not has_src and not exempt and n_filled:
            unsourced_cols.append(c)
        pct = f"{100 * n_filled / n:.1f}%" if n else "-"
        table.append((c, str(n_filled), str(n), pct, str(missing) if has_src else "-"))

    head = ("column", "filled", "rows", "fill", "missing_source")
    widths = [max(len(x[i]) for x in [head, *table]) for i in range(5)]
    print(f"{args.file}: {n} rows, key column '{key}'")
    for line in [head, *table]:
        print("  ".join(v.ljust(widths[i]) for i, v in enumerate(line)).rstrip())

    if problems:
        print(f"\nproblem cells: {len(problems)}")
        for p in problems[: args.max_list]:
            print(f"  {p}")
        if len(problems) > args.max_list:
            print(f"  ... {len(problems) - args.max_list} more (raise --max-list)")
    else:
        print("\nproblem cells: 0")
    if unsourced_cols:
        print(f"\ncolumns with values but no _source column: {', '.join(unsourced_cols)}")

    return 1 if args.strict and problems else 0


if __name__ == "__main__":
    sys.exit(main())
