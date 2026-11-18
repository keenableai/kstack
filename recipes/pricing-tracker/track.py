#!/usr/bin/env python3
"""pricing-tracker: watch competitor pricing pages and report what changed. Keyless.

Fetches each page live (not from the index), has Keenable Fetch extract the plans
as JSON with a `prompt`, saves a snapshot, and prints a diff against the
previous run. Run it from cron or CI to get alerts when a plan or price moves.

    python track.py                     # pages from urls.txt
    python track.py https://example.com/pricing --state state.json
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from keenable import Keenable, KeenableError, KeenableRateLimitError

PROMPT = (
    "Extract every pricing plan on this page. Reply with only a JSON array, no prose, where each item is "
    '{"plan": string, "price": string exactly as shown (e.g. "$20/user/month", "Free", "Custom"), '
    '"billing": "monthly" | "yearly" | "usage" | "custom" | null, "key_limits": short string or null}. '
    "Use the monthly price when both monthly and yearly are shown. If there is no pricing, reply []."
)


def extract(client: Keenable, url: str) -> list[dict] | str:
    try:
        text = client.fetch(url, prompt=PROMPT, live=True).content
    except KeenableRateLimitError:
        raise
    except KeenableError as e:
        return f"fetch failed: {e}"
    match = re.search(r"\[.*\]", text, re.S)  # tolerate ```json fences or a stray sentence
    try:
        plans = json.loads(match.group(0)) if match else []
    except json.JSONDecodeError:
        return "could not parse the extracted plans"
    return [p for p in plans if isinstance(p, dict) and p.get("plan")]


def norm_price(price) -> str:
    """The amount and period only, so "$20/mo." == "$20 / month with unlimited members"."""
    s = str(price or "").lower()
    amount = re.search(r"[$€£¥]?\s?\d[\d,]*(\.\d+)?", s)
    if not amount:
        return re.sub(r"\W", "", s)  # "Free", "Custom", "Contact sales"
    period = "/year" if re.search(r"/\s*(yr|year)|annual|per year", s) else ""
    return amount.group(0).replace(" ", "").replace(",", "") + period


def diff(old: list[dict], new: list[dict]) -> list[str]:
    """Plans added or removed, and price changes. Wording of limits is too noisy to diff."""
    o = {p["plan"].strip().lower(): p for p in old}
    n = {p["plan"].strip().lower(): p for p in new}
    out = [f"  + new plan {n[k]['plan']}: {n[k].get('price')}" for k in n.keys() - o.keys()]
    out += [f"  - removed plan {o[k]['plan']} (was {o[k].get('price')})" for k in o.keys() - n.keys()]
    for k in o.keys() & n.keys():
        if norm_price(o[k].get("price")) != norm_price(n[k].get("price")):
            out.append(f"  ~ {n[k]['plan']} price: {o[k].get('price')} -> {n[k].get('price')}")
    return sorted(out)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("urls", nargs="*", help="pricing pages (default: urls.txt)")
    ap.add_argument("--urls-file", default="urls.txt")
    ap.add_argument("--state", default="pricing-state.json", help="snapshot file from the previous run")
    args = ap.parse_args()

    urls = args.urls or [
        line.strip() for line in Path(args.urls_file).read_text().splitlines()
        if line.strip() and not line.startswith("#")
    ]
    state_path = Path(args.state)
    state = json.loads(state_path.read_text()) if state_path.exists() else {}

    client = Keenable(client_source="Keenable Cookbook: pricing-tracker")
    with ThreadPoolExecutor(max_workers=5) as pool:
        results = dict(zip(urls, pool.map(lambda u: extract(client, u), urls)))

    changed = 0
    for url, plans in results.items():
        print(url)
        if isinstance(plans, str):
            print(f"  ! {plans} (keeping the previous snapshot)")
            continue
        prev = state.get(url, {}).get("plans")
        if prev is None:
            print(f"  first snapshot: {len(plans)} plans")
            for p in plans:
                print(f"    {p['plan']}: {p.get('price')}" + (f" ({p['key_limits']})" if p.get("key_limits") else ""))
        else:
            lines = diff(prev, plans)
            changed += bool(lines)
            print("\n".join(lines) if lines else "  no change")
        state[url] = {"checked_at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"), "plans": plans}

    state_path.write_text(json.dumps(state, indent=2) + "\n")
    print(f"\n{changed} page(s) changed. Snapshot saved to {state_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
