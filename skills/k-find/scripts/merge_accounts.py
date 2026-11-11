#!/usr/bin/env python3
"""Merge newly found accounts into .kstack/accounts.csv.

Usage:
  merge_accounts.py NEW.csv [--into .kstack/accounts.csv] [--icp .kstack/icp.md]

- Normalizes the `domain` column (lowercase, no scheme, no www., no path, no port).
- Dedupes on `domain`. Existing cells are kept; blank cells are filled from the new row.
  `mentions` keeps the higher number.
- Drops every domain listed under "## Exclusions" or "## Do-not-contact" in the ICP file
  (subdomains of a listed domain are dropped too).
- Rows with no usable domain are not written; they are printed so they can be resolved.
- Existing rows keep their order; new rows are appended, most `mentions` first.

Python 3 standard library only. Safe to run repeatedly.
"""
from __future__ import annotations

import argparse
import csv
import re
import sys
from pathlib import Path

BASE_COLUMNS = ["domain", "company", "company_source", "mentions", "hq_country", "hq_country_source",
                "what", "what_source", "fit_reason", "fit_reason_source", "found_via"]
DOMAIN_RE = re.compile(r"^[a-z0-9]([a-z0-9-]*[a-z0-9])?(\.[a-z0-9]([a-z0-9-]*[a-z0-9])?)+$")
TOKEN_RE = re.compile(r"[a-z0-9][a-z0-9.-]*\.[a-z]{2,}", re.I)


def norm_domain(value: str) -> str:
    d = (value or "").strip().lower()
    d = re.sub(r"^[a-z][a-z0-9+.-]*://", "", d)
    d = d.split("/")[0].split("?")[0].split("#")[0].split("@")[-1].split(":")[0]
    d = d.strip(".")
    if d.startswith("www."):
        d = d[4:]
    return d if DOMAIN_RE.match(d) else ""


def blocked_domains(icp: Path) -> set[str]:
    blocked: set[str] = set()
    if not icp.is_file():
        return blocked
    section = ""
    for line in icp.read_text(encoding="utf-8").splitlines():
        if line.startswith("#"):
            section = line.lstrip("#").strip().lower()
            continue
        if section not in ("exclusions", "do-not-contact"):
            continue
        item = line.strip()
        if not item.startswith(("-", "*")):
            continue
        head = re.split(r"\s+-\s+", item.lstrip("-* ").strip(), maxsplit=1)[0]
        if head.lower().startswith("category:"):
            continue
        for token in TOKEN_RE.findall(head):
            d = norm_domain(token)
            if d:
                blocked.add(d)
    return blocked


def is_blocked(domain: str, blocked: set[str]) -> bool:
    return any(domain == b or domain.endswith("." + b) for b in blocked)


def read_csv(path: Path) -> tuple[list[str], list[dict[str, str]]]:
    if not path.is_file():
        return [], []
    with path.open(newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        rows = [{k: (v or "").strip() for k, v in r.items() if k} for r in reader]
        return list(reader.fieldnames or []), rows


def to_int(value: str) -> int:
    try:
        return int(float(value))
    except (TypeError, ValueError):
        return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("new", type=Path)
    ap.add_argument("--into", type=Path, default=Path(".kstack/accounts.csv"))
    ap.add_argument("--icp", type=Path, default=Path(".kstack/icp.md"))
    args = ap.parse_args()

    if not args.new.is_file():
        print(f"error: {args.new} not found", file=sys.stderr)
        return 1
    new_cols, new_rows = read_csv(args.new)
    if "domain" not in new_cols:
        print(f"error: {args.new} has no 'domain' column", file=sys.stderr)
        return 1
    old_cols, old_rows = read_csv(args.into)
    blocked = blocked_domains(args.icp)

    columns = list(old_cols) or list(BASE_COLUMNS)
    for c in new_cols:
        if c not in columns:
            columns.append(c)

    merged: dict[str, dict[str, str]] = {}
    stats = {"existing": 0, "added": 0, "merged": 0, "excluded": 0, "no_domain": 0}
    no_domain: list[str] = []
    excluded: list[str] = []

    for origin, rows in (("old", old_rows), ("new", new_rows)):
        for row in rows:
            d = norm_domain(row.get("domain", ""))
            if not d:
                stats["no_domain"] += 1
                no_domain.append(row.get("company", "") or row.get("domain", "") or "(blank row)")
                continue
            if is_blocked(d, blocked):
                stats["excluded"] += 1
                excluded.append(d)
                continue
            row["domain"] = d
            if d not in merged:
                merged[d] = row
                stats["existing" if origin == "old" else "added"] += 1
                continue
            stats["merged"] += 1
            kept = merged[d]
            for k, v in row.items():
                if k == "mentions":
                    if to_int(v) > to_int(kept.get(k, "")):
                        kept[k] = v
                elif v and not kept.get(k):
                    kept[k] = v

    # Existing rows keep their order; only newly added rows are sorted (most mentions first)
    # and appended, so merging never reorders a list the user already has.
    old_keys = {norm_domain(r.get("domain", "")) for r in old_rows}
    kept_rows = [r for d, r in merged.items() if d in old_keys]
    new_rows_sorted = sorted((r for d, r in merged.items() if d not in old_keys),
                             key=lambda r: (-to_int(r.get("mentions", "")), r["domain"]))
    rows_out = kept_rows + new_rows_sorted
    args.into.parent.mkdir(parents=True, exist_ok=True)
    with args.into.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=columns, extrasaction="ignore")
        w.writeheader()
        for r in rows_out:
            w.writerow({c: r.get(c, "") for c in columns})

    print(f"wrote {args.into}: {len(rows_out)} rows "
          f"({stats['existing']} existing, {stats['added']} added, {stats['merged']} duplicates merged)")
    print(f"dropped: {stats['excluded']} excluded or do-not-contact, {stats['no_domain']} without a domain")
    if excluded:
        print("excluded: " + ", ".join(sorted(set(excluded))))
    if no_domain:
        print("no domain (resolve, then re-run): " + "; ".join(no_domain))
    return 0


if __name__ == "__main__":
    sys.exit(main())
