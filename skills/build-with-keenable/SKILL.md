---
name: build-with-keenable
description: Add Keenable web search, page fetch, Monitors and SELECT to an application or agent using the official Python, TypeScript or Go SDK, raw HTTP, MCP, or a framework integration such as LangChain, LlamaIndex, Vercel AI SDK, CrewAI or Mastra. Use when the user wants to build, integrate, wire up or give their app or agent web search, add search tool-calling to an LLM, wants to watch a topic for new pages from code, or asks how to use the Keenable API, SDK or keys.
---

# Build with Keenable

Keenable is web search and page fetch on its own index, built for agents. **Search and fetch work with no account or API key**, so you can ship a working integration first and add a key later without changing any code.

## Decide the integration

| The project | Use | Reference |
| --- | --- | --- |
| Python app/agent | `pip install keenable` | [references/python.md](references/python.md) |
| TypeScript/Node (18+) | `npm install keenable` | [references/typescript.md](references/typescript.md) |
| Go (1.22+) | `go get github.com/keenableai/keenable-sdk/go@v0.1.1` | [references/go.md](references/go.md) |
| Other language, Monitors, or (in TS) `live` / `prompt` / `max_chars` on fetch, `mode=realtime` | Raw HTTP | [references/http.md](references/http.md) |
| An MCP client, or an LLM API that takes remote MCP tools | `https://api.keenable.ai/mcp` | [references/mcp.md](references/mcp.md) |
| A framework | First-party integration | [Integrations](https://docs.keenable.ai/integrations.md): LangChain `langchain-keenable`, Vercel AI SDK `@keenable/ai-sdk`, Mastra `@keenable/mastra`, Agno, CrewAI, LlamaIndex, Haystack, Google ADK, Pipecat, n8n, Dify and more |

Prefer the SDK for the project's language. Check the project's lockfile first and match the existing stack.

## Steps

1. Install the SDK into the project (Python: inside the project's venv).
2. Create the client with no arguments. It reads `KEENABLE_API_KEY` from the environment and runs keyless when the variable is unset.
3. Set `client_source` / `clientSource` / `ClientSource` to the product's name. It is sent as `X-Keenable-Title` and attributes the traffic.
4. For tool calling, use the SDK's built-in `TOOLS` (OpenAI-format `keenable_search` and `keenable_fetch`) and `run_tool_call(client, name, args)` / `runToolCall(client, name, args)` / `keenable.RunToolCall(ctx, client, name, args)` instead of writing tool schemas by hand.
5. Feed results to the model with `to_context()` / `toContext()` / `ToContext(nil)`, a numbered `[n] Title (url)` block the model can cite.
6. Handle errors by type (below).
7. **Run one test search with `max_results=3` and show the user the three citations.** If it fails with 429 or no network, stop, show the error and point to https://docs.keenable.ai/api-keys.

## Keys

- Keyless: 1,000 requests/hour and 10/second per IP, shared with everything else on that IP. Fine for development and light use.
- With a key: 100,000 free requests a month, no hourly cap. Create one at https://docs.keenable.ai/api-keys and set `KEENABLE_API_KEY`.
- Read the key from the environment or a secret manager. **Never hard-code it, and never ask the user to paste it into chat.**

## Errors (all SDKs)

| Class (Py / TS) | Go | Meaning | Do |
| --- | --- | --- | --- |
| `KeenableRateLimitError` | `RateLimitError` | 429 | Back off for `Retry-After`, then retry |
| `KeenableAuthError` | `AuthError` | 401/403 key rejected | Fix the key. Don't retry |
| `KeenableAPIError` (`status_code`) | `APIError` (`StatusCode`) | Other non-2xx | **402** = out of credits. Stop and surface it. 5xx: retry ≤3 |
| `KeenableConnectionError` | `ConnectionError` | Network | Retry with backoff |
| `KeenableInvalidRequestError` | `InvalidRequestError` | Bad args, nothing sent | Fix the call |

All share the base `KeenableError` (Go: the `keenable.Error` interface). Full table: [references/errors.md](references/errors.md).

## SDK gaps (use HTTP for these)

Check the installed version first: the SDKs are moving fast.

- Python `keenable>=0.1.5`: `fetch(url, max_chars=, live=, prompt=)`, `search(mode="realtime", exclude_domains=, disable_cards=)` all work.
- TypeScript `keenable@0.1.4`: `fetch` takes only a URL, and `mode` accepts only `pro`. For `prompt`, `live` or `max_chars`, call `GET /v1/fetch` (see [references/http.md](references/http.md)).
- Monitors: the published Python and TS SDKs don't have `client.monitors` yet. Use HTTP (below).

## Monitors (API key required)

A monitor is a saved search that returns only new pages about a topic, by webhook, on a schedule, or by polling. It needs `KEENABLE_API_KEY` (no keyless tier) and costs no credits for now.

1. **List before create** (`GET /v1/monitors`, follow `next_cursor`). Reuse an active monitor whose `search.query` matches.
2. **Create** with `POST /v1/monitors` and an `Idempotency-Key` header: `{"search": {"query": "<topic in plain words>"}, "schedule"?, "webhook"?: {"url", "events": ["monitor.hit"]}, "metadata"?}`. Store `webhook.secret` from this response: no other response returns it.
3. **Read** with `GET /v1/monitors/{id}/hits?limit=&min_importance=&cursor=`, newest first. Stop at the last `id` you processed.
4. **Verify webhooks** on the raw body (Standard Webhooks HMAC-SHA256) before parsing. Reply `2xx` within 15s. Deduplicate retries by event `id`.
5. A new monitor is empty for minutes to hours and never backfills. Use Search for the history.

Full guidance: the `keenable-monitor` skill. Copyable clients: [Python](../../recipes/news-to-slack/keenable_monitors.py), [TypeScript](../../recipes/daily-digest/src/keenable-http.ts).

## Gotchas

- `published_at` is ISO 8601 on search results and **Unix seconds** on fetch responses over HTTP.
- Card URLs (`https://cards.keenable.ai/w/...`) expire after a day. Don't persist them as citations.
- `query_time` is point-in-time search, not a recency filter. Use `published_after` (`"7d"`) for recent results.
- SELECT has no REST endpoint for API keys. Use the SELECT MCP server (`https://select.keenable.ai/mcp`), or x402 pay-per-request without an account.

## References

- Full docs index for agents: https://docs.keenable.ai/llms.txt
- SDKs: https://docs.keenable.ai/sdks.md
- Docs MCP server (search the docs, `submit_feedback`): `https://docs.keenable.ai/mcp`
