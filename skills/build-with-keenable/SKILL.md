---
name: build-with-keenable
description: Add Keenable web search, page fetch and SELECT to an application or agent using the official Python, TypeScript or Go SDK, raw HTTP, MCP, or a framework integration such as LangChain, LlamaIndex, Vercel AI SDK, CrewAI or Mastra. Use when the user wants to build, integrate, wire up or give their app or agent web search, add search tool-calling to an LLM, or asks how to use the Keenable API, SDK or keys.
---

# Build with Keenable

Keenable is web search and page fetch on its own index, built for agents. **Search and fetch work with no account or API key**, so you can ship a working integration first and add a key later without changing any code.

## Decide the integration

| The project | Use | Reference |
| --- | --- | --- |
| Python app/agent | `pip install keenable` | [references/python.md](references/python.md) |
| TypeScript/Node (18+) | `npm install keenable` | [references/typescript.md](references/typescript.md) |
| Go (1.22+) | `go get github.com/keenableai/keenable-sdk/go@v0.1.1` | [references/go.md](references/go.md) |
| Other language, or need `live` / `prompt` / `max_chars` on fetch, `mode=realtime`, `disable_cards` | Raw HTTP | [references/http.md](references/http.md) |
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

## SDK 0.1.x gaps (use HTTP for these)

- Python/TS `mode` accepts only `pro`.
- No SDK sends `disable_cards`.
- `fetch` takes only a URL. `live`, `prompt` and `max_chars` need HTTP.

## Gotchas

- `published_at` is an ISO 8601 UTC string on both search and fetch, and is left out when unknown. Older API versions sent Unix seconds on fetch; accept both only if you read stored older responses.
- Card URLs (`https://cards.keenable.ai/w/...`) expire after a day. Don't persist them as citations.
- `query_time` is point-in-time search, not a recency filter. Use `published_after` (`"7d"`) for recent results.
- SELECT has no REST endpoint for API keys. Use the SELECT MCP server (`https://select.keenable.ai/mcp`), or x402 pay-per-request without an account.

## References

- Full docs index for agents: https://docs.keenable.ai/llms.txt
- SDKs: https://docs.keenable.ai/sdks.md
- Docs MCP server (search the docs, `submit_feedback`): `https://docs.keenable.ai/mcp`
