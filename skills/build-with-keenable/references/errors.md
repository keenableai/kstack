# Errors

Branch on the body's `code`. Treat an unknown `code` by its HTTP status.

| Status | Code | Retry? | Do |
| --- | --- | --- | --- |
| 400 | `missing_parameter`, `invalid_parameter`, `unknown_parameter`, `invalid_request` | No | Fix the field named in `param` / `details` |
| 400 | `missing_app_title` | No | Add `X-Keenable-Title`, or use a key on the keyed path |
| 400 | `zdr_prompt_unsupported` | No | Org has zero data retention. Drop `prompt` |
| 401 | `missing_api_key`, `invalid_api_key`, `invalid_bearer_token` | No | Send or fix the key. Or go keyless on `/public` |
| 402 | `insufficient_credits` | **No** | Stop. A human buys credits (`billing_url`) or waits for the monthly reset |
| 403 | `credentials_forbidden` | No | Key revoked. A human creates a new one |
| 403/422 | `target_blocked` | No | Site refused the fetcher. Use another source |
| 404 | `page_not_found` | No | Fix the URL |
| 422 | (extraction failed: login, paywall) | No | Skip the URL |
| 429 | `rate_limit_per_second`, `public_rate_limit_per_second` | Yes | Wait `retry_after_seconds` |
| 429 | `public_rate_limit_hourly` | Yes, after the wait | Keyless hourly cap. Add an API key to remove it |
| 429 | `search_rate_limited`, `fetch_rate_limited`, `target_rate_limited` | Yes | Wait ~1s |
| 502/504 | `target_unreachable`, `target_timeout` | Yes, ≤3 | Then try another URL |
| 503 | `auth_unavailable` | Yes | Wait `Retry-After` (~5s) |
| 529 | `search_overloaded` | Yes | Back off |

Reliable retry loop: honour `Retry-After`, exponential backoff with jitter, max 3 attempts, and never
retry 400/401/402/403/404/422 unchanged.

Include `request_id` when reporting a problem. Full list: https://docs.keenable.ai/errors.md
