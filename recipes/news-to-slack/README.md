# news-to-slack

Important new pages about a topic, posted to Slack minutes after Keenable crawls them. **Needs `KEENABLE_API_KEY`.**

| Uses | How |
| --- | --- |
| Monitors (webhook) | The monitor sends each new page as a signed `monitor.hit` event |
| Standard Webhooks | `webhook.py` verifies the HMAC signature on the raw body, rejects stale timestamps, and drops retries by event `id` |

```
Keenable crawler ──monitor.hit──▶ webhook.py /keenable ──(importance ≥ 4)──▶ Slack incoming webhook
```

## Run

```bash
pip install -r requirements.txt
export KEENABLE_API_KEY=keen_...   # the variables are listed in .env.example

# 1. Start the server. Expose it publicly (e.g. `cloudflared tunnel --url http://localhost:8080`), or deploy it.
KEENABLE_WEBHOOK_SECRET=whsec_... SLACK_WEBHOOK_URL=https://hooks.slack.com/services/... python webhook.py

# 2. Create the monitor and point it at the public URL. Prints the signing secret once.
python setup_monitor.py "AI chip export controls" https://your-host.example.com/keenable --exclude reddit.com
```

```text
Created mon_3kq9z2c8f1a04b7d9e6f5a21 (active).
KEENABLE_WEBHOOK_SECRET=whsec_...
The first pages arrive minutes to hours from now. A monitor never backfills.
```

Run `setup_monitor.py` again and it reuses the existing monitor instead of making a duplicate. A Slack message looks like this (illustrative):

> ★★★★★ **New rule restricts exports of AI accelerators to …**
> The Commerce Department published an interim final rule that …
> _AI chip export controls · +2 more on this story_

Without `SLACK_WEBHOOK_URL`, messages go to stdout, which is handy for a first test.

## Notes

- The handler answers `204` right away and posts to Slack on a background thread. Keenable expects a `2xx` within 15 seconds and retries for about 15 hours with backoff.
- `monitor.disabled` is logged as an error. A monitor is disabled after 3 days with no successful delivery, so keep the endpoint up.
- `verify()` is about 15 lines of stdlib code you can copy into any Python service. The scheme is in the [Monitors guide](https://docs.keenable.ai/products/monitors.md).
- `keenable_monitors.py` is a small stdlib client for the Monitors API (list, find, create, hits, update, trigger). The published SDKs don't cover Monitors yet.
