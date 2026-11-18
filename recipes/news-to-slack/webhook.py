#!/usr/bin/env python3
"""news-to-slack: post important new pages about a topic to Slack, minutes after they appear.

A Keenable monitor sends each new page to this server as a signed `monitor.hit`
webhook. The server verifies the signature, drops repeats and pages below
MIN_IMPORTANCE, and posts the rest to a Slack incoming webhook.

    KEENABLE_WEBHOOK_SECRET=whsec_... SLACK_WEBHOOK_URL=https://hooks.slack.com/... python webhook.py
"""
from __future__ import annotations

import base64
import hashlib
import hmac
import json
import os
import threading
import time
import urllib.request
from collections import OrderedDict

from flask import Flask, request

SECRET = os.environ.get("KEENABLE_WEBHOOK_SECRET", "")
SLACK_URL = os.environ.get("SLACK_WEBHOOK_URL", "")  # unset: print to stdout instead
MIN_IMPORTANCE = int(os.environ.get("MIN_IMPORTANCE", "4"))
TOLERANCE_S = 5 * 60

app = Flask(__name__)
seen: OrderedDict[str, None] = OrderedDict()  # retries reuse the event id


def verify(raw: bytes, headers) -> dict:
    """Standard Webhooks: base64(HMAC-SHA256(key, "<id>.<timestamp>.<body>")), key = b64decode(secret after whsec_)."""
    msg_id = headers.get("webhook-id", "")
    ts = headers.get("webhook-timestamp", "")
    sigs = headers.get("webhook-signature", "")
    if not (msg_id and ts.isdigit() and sigs):
        raise ValueError("missing webhook headers")
    if abs(time.time() - int(ts)) > TOLERANCE_S:
        raise ValueError("timestamp outside tolerance")
    key = base64.b64decode(SECRET.removeprefix("whsec_"))
    expected = base64.b64encode(hmac.new(key, f"{msg_id}.{ts}.".encode() + raw, hashlib.sha256).digest()).decode()
    for entry in sigs.split():
        version, _, sig = entry.partition(",")
        if version == "v1" and hmac.compare_digest(sig, expected):
            return json.loads(raw)
    raise ValueError("bad signature")


def slack_message(event: dict) -> dict:
    r = event["data"]["result"]
    stars = "★" * (r.get("importance") or 0)
    topic = (event.get("metadata") or {}).get("topic", "")
    lines = [f"{stars} *<{r['url']}|{r.get('title') or r['url']}>*"]
    if r.get("summary"):
        lines.append(r["summary"])
    extra = [topic, f"+{r['same_story']} more on this story" if r.get("same_story") else ""]
    if any(extra):
        lines.append("_" + " · ".join(e for e in extra if e) + "_")
    return {"text": "\n".join(lines), "unfurl_links": False}


def deliver(event: dict) -> None:
    msg = slack_message(event)
    if not SLACK_URL:
        print(msg["text"], flush=True)
        return
    req = urllib.request.Request(SLACK_URL, data=json.dumps(msg).encode(), headers={"Content-Type": "application/json"})
    urllib.request.urlopen(req, timeout=10).read()


@app.post("/keenable")
def keenable_webhook():
    raw = request.get_data()  # verify the raw bytes, before any JSON parsing
    try:
        event = verify(raw, request.headers)
    except ValueError as e:
        app.logger.warning("rejected delivery: %s", e)
        return "", 400
    if event["id"] in seen:
        return "", 204
    seen[event["id"]] = None
    while len(seen) > 10_000:
        seen.popitem(last=False)

    if event["type"] == "monitor.hit" and (event["data"]["result"].get("importance") or 0) >= MIN_IMPORTANCE:
        # Answer within 15 s; post to Slack off the request thread.
        threading.Thread(target=deliver, args=(event,), daemon=True).start()
    elif event["type"] == "monitor.disabled":
        app.logger.error("monitor %s disabled: %s", event["data"]["monitor_id"], event["data"].get("reason"))
    return "", 204


if __name__ == "__main__":
    if not SECRET:
        raise SystemExit("Set KEENABLE_WEBHOOK_SECRET to the secret printed by setup_monitor.py")
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", "8080")))
