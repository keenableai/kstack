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
`disable_cards`, `session_id`, `objective` (what the query leaves out and what earlier searches found, for multi-step or ambiguous searches; at most 1,000 characters; helps the ranker).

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

Response: `{url (final, cite this), content, title?, author?, published_at? (ISO 8601 string), truncated, total_chars, usage?}`.

## Session grouping

Send `session_id` (body) or the `X-Keenable-Session-Id` header (the header wins) with the same value on
every call in one agent session.

## Error body

```json
{"error": "Rate limit exceeded", "message": "...", "code": "rate_limit_per_second",
 "fix": "...", "retryable": true, "retry_after_seconds": 1, "request_id": "req-123"}
```

Branch on `code`, use `retryable` and `retry_after_seconds` / the `Retry-After` header. See [errors.md](errors.md).
