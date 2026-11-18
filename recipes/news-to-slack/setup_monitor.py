#!/usr/bin/env python3
"""Create (or reuse) the monitor that feeds webhook.py.

    python setup_monitor.py "new open-weights LLM releases" https://your-host.example.com/keenable

Prints the webhook signing secret once. Put it in KEENABLE_WEBHOOK_SECRET.
"""
import argparse

from keenable_monitors import Monitors

ap = argparse.ArgumentParser()
ap.add_argument("topic", help="what to watch, in plain words")
ap.add_argument("webhook_url", help="public URL of webhook.py's /keenable route")
ap.add_argument("--exclude", nargs="*", default=[], help="domains to leave out")
args = ap.parse_args()

mon = Monitors()
existing = mon.find(args.topic)
if existing and (existing.get("webhook") or {}).get("url") == args.webhook_url:
    print(f"Reusing {existing['id']} (already active with this webhook).")
    print("Its secret was shown when it was created. Lost it? Create a new monitor and pause this one.")
    raise SystemExit(0)

m = mon.create(
    args.topic,
    search={"exclude_domains": args.exclude} if args.exclude else None,
    webhook={"url": args.webhook_url, "events": ["monitor.hit", "monitor.disabled"]},
    metadata={"topic": args.topic, "source": "keenable-cookbook/news-to-slack"},
)
print(f"Created {m['id']} ({m['status']}).")
print(f"KEENABLE_WEBHOOK_SECRET={m['webhook']['secret']}")
print("The first pages arrive minutes to hours from now. A monitor never backfills.")
