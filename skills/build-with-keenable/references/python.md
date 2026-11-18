# Python SDK

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install keenable
```

## Search and fetch

```python
from keenable import Keenable

client = Keenable(client_source="My App")  # reads KEENABLE_API_KEY; keyless if unset

results = client.search(
    "post-training quantization LLM",
    site="arxiv.org",
    published_after="2026-01-01",
    max_results=5,
    snippet_max_length=400,
)
print(results.to_context())   # "[1] Title (url) - published ...\nsnippet\n\n[2] ..."

page = client.fetch("https://arxiv.org/abs/2611.00286")
print(page.title, page.content[:500])

# keenable>=0.1.5: extract one part, read the live page, cap the size
plans = client.fetch("https://vercel.com/pricing", prompt="List every plan with its monthly price", live=True)
print(plans.content)
```

`AsyncKeenable` has the same methods, so you can use `await client.search(...)`.

Constructor options: `api_key`, `base_url`, `timeout` (seconds, default 30), `client_source`.
Env: `KEENABLE_API_KEY`, `KEENABLE_API_URL`.

## Tool calling (OpenAI-format tools)

```python
from keenable import Keenable, TOOLS, run_tool_call

client = Keenable(client_source="My Agent")

# Pass TOOLS to any chat API that takes OpenAI-format function tools
# (SEARCH_TOOL / FETCH_TOOL are the individual definitions).
# When the model calls keenable_search or keenable_fetch:
for call in message.tool_calls:
    # run_tool_call(client, name, arguments) -> str; arguments may be the JSON string or a dict
    output = run_tool_call(client, call.function.name, call.function.arguments)
    messages.append({"role": "tool", "tool_call_id": call.id, "content": output})
```

Async: `await arun_tool_call(async_client, name, arguments)` with `AsyncKeenable`.

## Errors

```python
from keenable import (KeenableError, KeenableRateLimitError, KeenableAuthError,
                      KeenableAPIError, KeenableConnectionError)

try:
    results = client.search("query")
except KeenableRateLimitError:
    ...  # back off, retry
except KeenableAPIError as e:
    if e.status_code == 402:
        raise  # out of credits: surface to a human, don't retry
```

## Fetch options

`max_chars`, `live` and `prompt` are keyword arguments from `keenable` 0.1.5. On older versions, use HTTP: see [http.md](http.md).

## Monitors

The published SDK has no `client.monitors` yet. Copy the ~100-line stdlib client from
[recipes/news-to-slack/keenable_monitors.py](../../../recipes/news-to-slack/keenable_monitors.py) (`list`, `find`,
`create` with an idempotency key, `hits` with a stop-at bookmark, `update`, `trigger`), and its webhook verifier
from [webhook.py](../../../recipes/news-to-slack/webhook.py).
