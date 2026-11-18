---
name: keenable-monitor
description: Watch the web for new pages about a topic with Keenable Monitors, and get them by webhook, on a schedule, or by polling. Needs a Keenable API key. Use when the user wants to track, watch, follow, get alerts or a digest about a topic, competitor, product, library release, regulation or person over time, or to be notified when something new is published. For what is already published, use keenable-search instead.
---

# Keenable Monitors

A monitor is a saved search that returns only **what's new**. You describe a topic once. Keenable checks every page it crawls against it, keeps pages that report something new (importance 3–5 out of 5, one page per story), and gives them to you three ways:

| Way | You get | Set up with |
| --- | --- | --- |
| Webhook | Each new page minutes after it's crawled (`monitor.hit`) | `webhook.url` + `events: ["monitor.hit"]` |
| Runs | Pages found since the previous run, on a schedule or when you trigger one | `schedule`, or `POST /v1/monitors/{id}/trigger` |
| Polling | Every accepted page, newest first (last 500) | `GET /v1/monitors/{id}/hits` |

**Needs an API key** (`KEENABLE_API_KEY`). There is no keyless tier: no key gives `401 missing_api_key`. If the key is missing, send the user to https://docs.keenable.ai/api-keys. Never ask them to paste it into chat. Monitors cost no credits for now. Limits: 100 active monitors per organization, and 120 requests a minute (10 of them creates).

## Monitor or search?

- "What has been published about X?" → **Search** (`keenable-search`, `published_after: "30d"`).
- "Tell me when something new about X appears" or "send me a weekly digest" → **Monitor**.
- Most real tasks need **both**. A monitor **never backfills**: it is empty for minutes to hours after creation and only matches pages crawled after that. Run one search for the history, then create the monitor for what comes next.

## Pick the surface

| You have | Use |
| --- | --- |
| Keenable MCP connected with an API key or sign-in | Its Monitors tools |
| A shell | `scripts/monitor.sh list / find / create / hits / run / pause / resume` |
| Writing code | HTTP (below). Check the installed SDK before using `client.monitors` (the published Python 0.1.5 / TS 0.1.4 have no monitors yet) |

## Workflow

1. **List before you create.** `GET /v1/monitors` (follow `next_cursor`) and compare each `search.query` with the topic. Reuse a match only if it is `active` and has the webhook, schedule and options the user asked for. Otherwise ask before changing it, or create a new one. Every key in an organization sees the same monitors.
2. **Write the query as a topic in plain words**: `"new open-weights LLM releases"`, `"pricing changes at Acme Corp"`. Don't use keywords or search operators. Narrow it with `include_domains` / `exclude_domains`.
3. **Create with an `Idempotency-Key` header** (any string, such as a hash of the body). For 24 hours, a retried create with the same key and body returns the same monitor. The same key with another body gives `409 idempotency_conflict`.
4. **Store `webhook.secret` right away.** Only the create response carries it.
5. **Tell the user it starts empty**, and backfill with Search if they need the history.
6. To stop a monitor for a while, **pause it** (`PATCH {"status":"paused"}`). Delete removes the monitor and its pages for good: only delete when the user asks.

## Create

```bash
curl -X POST https://api.keenable.ai/v1/monitors \
  -H "X-API-Key: $KEENABLE_API_KEY" -H "Content-Type: application/json" \
  -H "Idempotency-Key: open-weights-llm-releases" \
  -d '{"name": "Open-weights LLM releases",
       "search": {"query": "new open-weights LLM releases", "max_results": 10},
       "schedule": {"type": "cron", "value": "0 9 * * 1-5", "timezone": "Europe/Paris"},
       "webhook": {"url": "https://hooks.example.com/keenable", "events": ["monitor.hit", "monitor.disabled"]},
       "metadata": {"team": "research"}}'
```

| Field | Notes |
| --- | --- |
| `search.query` | Required. A topic in plain words |
| `search.max_results` | Pages per run, default 10, max 100. Extra pages appear only in `/hits` |
| `search.include_domains` / `exclude_domains` | Host names. Any other `search` field gives `400 monitor_option_not_supported` |
| `schedule` | `{"type":"cron","value":"0 9 * * 1-5","timezone":"UTC"}` (at most hourly), `{"type":"interval","value":"6h"}` (1h–90d), `{"type":"once","value":"2h"}`. `null` removes it |
| `webhook.events` | List `monitor.hit` to get each page instantly. Without `events`, you get lifecycle and run events only, not hits |
| `output_schema` | A JSON Schema. Each run then also returns `output.structured` with `grounding` |
| `metadata` | Up to 50 string keys, echoed in every webhook event |

## Read pages (polling)

`GET /v1/monitors/{id}/hits?limit=50&min_importance=4` returns `{data, has_more, next_cursor}`, newest first.

- Each page has: `id`, `url`, `title`, `summary` (one line), `importance` (3–5), `matched_at`, `published_at`, `same_story` (how many other pages told the same story and were left out), `highlights`, `text`.
- **To read only what's new, keep the last `id` you processed. Read from the top and stop at that `id`.** Use `matched_at` for sorting and deduplication, not `published_at`.
- `min_importance=4` keeps only pages a reader wouldn't want to miss.
- A quiet monitor usually means nothing new was published. That's not a bug.

## Runs

`POST /v1/monitors/{id}/trigger` returns a run `{id, status: queued|running|completed|failed, results, output}`. A run returns the pages found since the previous run, most important first. A disabled monitor gives `409`.

## Webhooks

Deliveries are signed POSTs (Standard Webhooks). **Verify the signature on the raw body before you parse it:**

1. Read the `webhook-id`, `webhook-timestamp` and `webhook-signature` headers.
2. Compute the key: base64-decode the secret after `whsec_`.
3. Compute `base64(HMAC_SHA256(key, "<id>.<timestamp>.<raw body>"))`. Compare it in constant time with each space-separated `v1,<sig>` entry. Reject the delivery if the timestamp is more than 5 minutes off.
4. Answer `2xx` within 15 seconds and do slow work afterwards. Retries keep the same event `id`, so deduplicate on it.

The envelope is `{id, type, created_at, data: {monitor_id, result | run | monitor, reason?}, metadata}`. Types: `monitor.hit`, `monitor.update` (a page you got changed in substance), `monitor.run.completed|failed|created`, `monitor.disabled`, `monitor.created|updated|deleted`.

Python and TypeScript code for verifying a webhook: [recipes/news-to-slack](../../recipes/news-to-slack/webhook.py).

## Statuses and errors

| Status / code | Meaning / do |
| --- | --- |
| `active` / `paused` / `completed` | Set by you (`completed` = a `once` monitor after its run) |
| `disabled` | Keenable stopped it: 10 failed runs in a row, or no webhook delivery succeeded for 3 days. Fix the cause, then `PATCH {"status":"active"}`. You get `monitor.disabled` with the `reason` |
| 401 `missing_api_key` | Monitors needs a key. Point the user to https://docs.keenable.ai/api-keys |
| 403 `monitor_limit_reached` | 100 active monitors. Pause unused ones |
| 403 `monitors_not_enabled` | Monitors is off for this organization. Tell the user |
| 400 `invalid_request` | `message` names the broken rule (often the schedule) |
| 409 `idempotency_conflict` | The same `Idempotency-Key` was used with a different body |
| 429 `rate_limited` | Wait `Retry-After` |

## Examples

```bash
scripts/monitor.sh find "open-weights"                     # reuse before create
scripts/monitor.sh create "Open-weights LLMs" "new open-weights LLM releases"
scripts/monitor.sh hits mon_3kq9z2c8f1a04b7d9e6f5a21 10 4    # newest 10 with importance >= 4
scripts/monitor.sh run mon_3kq9z2c8f1a04b7d9e6f5a21
scripts/monitor.sh pause mon_3kq9z2c8f1a04b7d9e6f5a21
```

Full apps built on Monitors: [news-to-slack](../../recipes/news-to-slack/README.md) (webhook), [daily-digest](../../recipes/daily-digest/README.md) (polling), [topic-radar](../../recipes/topic-radar/README.md) (search backfill plus monitor), [release-watcher](../../recipes/release-watcher/README.md) (monitor plus fetch).

## References

- Monitors guide: https://docs.keenable.ai/products/monitors.md
- API reference: https://docs.keenable.ai/api-reference/monitors/create.md
- Errors: https://docs.keenable.ai/errors.md
