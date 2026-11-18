#!/usr/bin/env python3
"""topic-radar: one timeline of a topic, past and future. Search + Monitors.

A monitor only sees pages crawled after it's created, and Search only sees what
was already published. This recipe uses both:

  1. Backfill: several searches over the last N days (keyless works).
  2. Forward: find or create a monitor for the topic (needs KEENABLE_API_KEY).
  3. Merge both into a deduplicated, dated timeline (markdown), and keep the
     monitor's last-seen id so each rerun adds only what's new.

    python radar.py "EU AI Act enforcement"            # backfill + monitor
    python radar.py "EU AI Act enforcement" --no-monitor --days 14
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from keenable import Keenable


def slug(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")[:60]


def backfill(topic: str, days: int) -> list[dict]:
    client = Keenable(client_source="Keenable Cookbook: topic-radar")
    angles = [
        f"news article reporting a new development about {topic}",
        f"official announcement or press release about {topic}",
        f"analysis or commentary on the latest {topic}",
    ]
    with ThreadPoolExecutor(max_workers=3) as pool:
        batches = pool.map(
            lambda q: client.search(q, published_after=f"{days}d", max_results=10, snippet_max_length=240).results,
            angles,
        )
    return [
        {"url": r.url, "title": r.title, "date": r.published_at or r.acquired_at or "",
         "summary": r.snippet.replace("\n", " ")[:240], "source": "search"}
        for batch in batches for r in batch
    ]


def forward(topic: str, state: dict) -> tuple[list[dict], str]:
    from keenable_monitors import Monitors  # only needed with a key

    mon = Monitors()
    m, created = mon.find_or_create(topic, metadata={"source": "keenable-cookbook/topic-radar"})
    note = f"monitor {m['id']} " + ("created: new pages arrive within minutes to hours" if created else "reused")
    hits = mon.hits(m["id"], limit=200, stop_at=state.get("last_hit_id"))
    if hits:
        state["last_hit_id"] = hits[0]["id"]  # newest first
    state["monitor_id"] = m["id"]
    return [
        {"url": h["url"], "title": h.get("title") or h["url"], "date": h.get("published_at") or h.get("matched_at") or "",
         "summary": h.get("summary") or "", "importance": h.get("importance"),
         "same_story": h.get("same_story") or 0, "source": "monitor"}
        for h in hits
    ], note


def render(topic: str, items: list[dict]) -> str:
    lines = [f"# Topic radar: {topic}", ""]
    day = None
    for it in sorted(items, key=lambda i: i["date"], reverse=True):
        d = it["date"][:10] or "undated"
        if d != day:
            lines += ["", f"## {d}", ""]
            day = d
        badge = f"{'★' * it['importance']} " if it.get("importance") else ""
        more = f" (+{it['same_story']} similar)" if it.get("same_story") else ""
        lines.append(f"- {badge}[{it['title']}]({it['url']}){more} · _{it['source']}_")
        if it["summary"]:
            lines.append(f"  {it['summary']}")
    return "\n".join(lines).replace("\n\n\n", "\n\n") + "\n"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("topic", help="a topic in plain words")
    ap.add_argument("--days", type=int, default=30, help="backfill window (default 30)")
    ap.add_argument("--no-monitor", action="store_true", help="search backfill only, no API key needed")
    ap.add_argument("--out", help="timeline file (default radar-<topic>.md)")
    args = ap.parse_args()

    out = Path(args.out or f"radar-{slug(args.topic)}.md")
    state_path = out.with_suffix(".state.json")
    state = json.loads(state_path.read_text()) if state_path.exists() else {"items": []}

    items = {it["url"]: it for it in state["items"]}
    if not state.get("backfilled"):
        for it in backfill(args.topic, args.days):
            items.setdefault(it["url"], it)
        state["backfilled"] = True
        print(f"backfill: {len(items)} pages from the last {args.days} days")

    if not args.no_monitor:
        if not os.environ.get("KEENABLE_API_KEY"):
            print("KEENABLE_API_KEY is not set: skipping the monitor (use --no-monitor to silence this).", file=sys.stderr)
        else:
            new, note = forward(args.topic, state)
            for it in new:
                items[it["url"]] = it  # a monitor hit carries importance: prefer it
            print(f"{note}; {len(new)} new page(s)")

    state["items"] = list(items.values())
    state_path.write_text(json.dumps(state, indent=2) + "\n")
    out.write_text(render(args.topic, state["items"]))
    print(f"timeline: {out} ({len(items)} pages)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
