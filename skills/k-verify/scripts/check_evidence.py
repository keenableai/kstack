#!/usr/bin/env python3
"""Structural evidence check for a kstack CSV. Reads only; never edits the file.

Convention: one row per company, key column `domain`. Every data column `x`
has a sibling `x_source` (URL) and, for numbers, names and dates, `x_quote`.
An empty cell means unknown.

Usage:
  check_evidence.py FILE.csv [--key domain] [--allow-source NAME ...] [--max-list 50]

Reports four kinds of problem:
  no-source      a filled value cell whose `x_source` is empty (or has no `x_source` column)
  bad-source     a filled `x_source` that is not an http(s) URL
  orphan-quote   a filled `x_quote` (or `x_source`) next to an empty value
  dup-domain     the same domain on more than one row (scheme, www. and path ignored)

--allow-source NAME accepts a non-URL source with that exact text, case-insensitive
(use it for provider names such as the `people` provider recorded by k-enrich).

Columns skipped as values: the key, `score`, `score_*`, the derived columns `mentions`,
`found_via`, `evidence_type`, `evidence_count`, `note` and `notes`, `x_date` when `x` exists
(the date is covered by `x_source`), `company` and `name` unless they have their own
`_source` column, and every
`*_source` / `*_quote` column. A value column with no `x_source` column at all is listed
under "columns without a source column"; its filled cells count as no-source.

This checks structure only. It does not fetch a source or compare a quote: that is
the k-verify skill's job.

Exit code: 0 clean, 1 problems found, 2 bad input. Standard library only.
"""
from __future__ import annotations

import argparse
import csv
import re
import sys
from collections import defaultdict

SKIP = {"company", "name"}  # checked only when they have their own _source column
# Derived by k-find or k-compete, not read off a page.
DERIVED = {"mentions", "found_via", "evidence_type", "evidence_count", "note", "notes"}


def filled(v: str | None) -> bool:
    return bool(v and v.strip())


def is_url(v: str) -> bool:
    return re.match(r"^https?://[^\s/]+\.[^\s/]+", v.strip(), re.I) is not None


def norm_domain(v: str) -> str:
    d = v.strip().lower()
    d = re.sub(r"^[a-z][a-z0-9+.-]*://", "", d)
    d = d.split("/")[0].split("?")[0].split("#")[0].split("@")[-1].split(":")[0]
    if d.startswith("www."):
        d = d[4:]
    return d.rstrip(".")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("file")
    ap.add_argument("--key", default="domain", help="key column (default: domain, else first column)")
    ap.add_argument("--allow-source", action="append", default=[], metavar="NAME",
                    help="non-URL source text to accept, e.g. a provider name (repeatable)")
    ap.add_argument("--max-list", type=int, default=50, help="max cells to list per problem kind (default 50)")
    args = ap.parse_args()
    allowed = {a.strip().lower() for a in args.allow_source}

    try:
        with open(args.file, newline="", encoding="utf-8-sig") as f:
            reader = csv.DictReader(f)
            header = [h.strip() for h in (reader.fieldnames or [])]
            reader.fieldnames = header
            rows = list(reader)
    except (OSError, UnicodeDecodeError, csv.Error) as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    if not header:
        print("error: no header row", file=sys.stderr)
        return 2

    cols = set(header)
    key = args.key if args.key in cols else header[0]
    values = [c for c in header
              if c != key and c not in DERIVED and c != "score" and not c.startswith("score_")
              and not c.endswith(("_source", "_quote"))
              and not (c in SKIP and f"{c}_source" not in cols)
              and not (c.endswith("_date") and c[: -len("_date")] in cols)]
    no_source_col = [c for c in values if f"{c}_source" not in cols]

    problems: dict[str, list[str]] = defaultdict(list)
    seen: dict[str, list[int]] = defaultdict(list)
    checked = 0

    for i, row in enumerate(rows, start=2):  # line 1 is the header
        rid = (row.get(key) or "").strip() or f"(line {i})"
        where = f"line {i} {rid}"
        if filled(row.get(key)):
            seen[norm_domain(row[key])].append(i)
        for c in values:
            val, src, quote = row.get(c), row.get(f"{c}_source"), row.get(f"{c}_quote")
            if filled(val):
                checked += 1
                if not filled(src):
                    problems["no-source"].append(f"{where}: {c}={val.strip()!r} has no {c}_source")
            else:
                if filled(quote):
                    problems["orphan-quote"].append(f"{where}: {c}_quote is filled but {c} is empty")
                if filled(src):
                    problems["orphan-quote"].append(f"{where}: {c}_source is filled but {c} is empty")
            if filled(src) and not is_url(src) and src.strip().lower() not in allowed:
                problems["bad-source"].append(f"{where}: {c}_source={src.strip()!r} is not an http(s) URL")

    for dom, lines in seen.items():
        if len(lines) > 1:
            problems["dup-domain"].append(f"{dom}: lines {', '.join(map(str, lines))}")

    total = sum(len(v) for v in problems.values())
    print(f"file: {args.file}")
    print(f"rows: {len(rows)}  key: {key}  value columns: {len(values)}  filled value cells: {checked}")
    if no_source_col:
        print(f"columns without a source column: {', '.join(no_source_col)}")
    print()
    print(f"{'problem':<14}count")
    for kind in ("no-source", "bad-source", "orphan-quote", "dup-domain"):
        print(f"{kind:<14}{len(problems[kind])}")
    for kind in ("no-source", "bad-source", "orphan-quote", "dup-domain"):
        items = problems[kind]
        if not items:
            continue
        print(f"\n[{kind}]")
        for line in items[: args.max_list]:
            print(f"  {line}")
        if len(items) > args.max_list:
            print(f"  ... {len(items) - args.max_list} more")
    print()
    print("OK: no problems" if total == 0 else f"FAIL: {total} problems")
    return 0 if total == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
