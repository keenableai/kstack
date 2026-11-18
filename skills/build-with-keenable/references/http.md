# Raw HTTP

Base URL `https://api.keenable.ai`.

| | Keyless | With key |
| --- | --- | --- |
| Search | `POST /v1/search/public` | `POST /v1/search` |
| Fetch | `GET /v1/fetch/public` | `GET /v1/fetch` |
| Required header | `X-Keenable-Title: <your app>` | `X-API-Key: keen_...` (or `Authorization: Bearer keen_...`) |

Missing `X-Keenable-Title` on a keyless call → `400 missing_app_title`.

## Search

```bash
curl -X POST https://api.keenable.ai/v1/search \
  -H "Content-Type: application/json" \
  -H "X-API-Key: $KEENABLE_API_KEY" \
  -d '{"query": "post-training quantization LLM", "site": "arxiv.org",
       "published_after": "2026-01-01", "max_results": 5, "snippet_max_length": 400}'
```

Body: `query` (required), `mode` (`pro`|`realtime`), `site`, `published_after`, `published_before`,
`acquired_after`, `acquired_before`, `query_time`, `max_results` (1–50), `snippet_max_length` (180–10000),
`disable_cards`, `session_id`.

Date values: `YYYY-MM-DD` (whole day UTC), ISO timestamp (UTC when no offset), or a relative delta
`30min` `2h` `7d` `1w` `1mo` `1y`.

Response: `{query, mode, results: [{title, url, snippet, published_at (ISO), acquired_at}], warning?, usage?}`.

## Fetch

```bash
curl -G https://api.keenable.ai/v1/fetch/public \
  -H "X-Keenable-Title: My App" \
  --data-urlencode "url=https://example.com/pricing" \
  --data-urlencode "prompt=List every plan with its monthly price" \
  --data-urlencode "live=true"
```

Query params: `url` (required), `max_chars` (default 50000), `live` (bool), `prompt` (≤2000 chars).

Response: `{url (final, cite this), content, title?, author?, published_at? (Unix seconds), usage?}`.

## Monitors (API key required)

| Call | Path |
| --- | --- |
| List | `GET /v1/monitors?limit=100&cursor=` returns `{data, has_more, next_cursor}` |
| Create | `POST /v1/monitors` with an `Idempotency-Key` header. Body `{name?, search: {query, max_results?, include_domains?, exclude_domains?}, schedule?, webhook?: {url, events}, output_schema?, metadata?}` |
| Pages | `GET /v1/monitors/{id}/hits?limit=1..100&min_importance=3..5&cursor=`, newest first |
| Run now | `POST /v1/monitors/{id}/trigger` returns a run `{status, results}` |
| Pause / resume | `PATCH /v1/monitors/{id}` with `{"status": "paused"}` / `{"status": "active"}` |

Schedules: `{"type":"cron","value":"0 9 * * 1-5","timezone":"UTC"}` (at most hourly), `{"type":"interval","value":"6h"}`, `{"type":"once","value":"2h"}`.
Webhook signature: `base64(HMAC_SHA256(b64decode(secret after "whsec_"), "<webhook-id>.<webhook-timestamp>.<raw body>"))`, compared with each `v1,<sig>` in `webhook-signature`.
See https://docs.keenable.ai/products/monitors.md.

## Session grouping

Send `session_id` (body) or the `X-Keenable-Session-Id` header (the header wins) with the same value on
every call in one agent session.

## Error body

```json
{"error": "Rate limit exceeded", "message": "...", "code": "rate_limit_per_second",
 "fix": "...", "retryable": true, "retry_after_seconds": 1, "request_id": "req-123"}
```

Branch on `code`, use `retryable` and `retry_after_seconds` / the `Retry-After` header. See [errors.md](errors.md).
