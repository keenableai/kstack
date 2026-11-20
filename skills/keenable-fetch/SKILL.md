---
name: keenable-fetch
description: Read any web page as clean markdown with Keenable Fetch, or extract only the part you need with a prompt. Works with no API key. Use when the user gives a URL, when search snippets aren't enough, when you need exact wording, tables, code samples or pricing from a specific page, or when a page changes often and you need the live version.
---

# Keenable Fetch

Turn a URL into the page's main text as markdown, with navigation and boilerplate removed. Headings, lists, links, tables and code blocks are kept. **No API key needed.**

## Pick the surface

| You have | Use |
| --- | --- |
| Keenable MCP (`fetch_page_content` tool) | Call it with `url`, plus `prompt` / `max_chars` / `live` as needed |
| A shell | `scripts/fetch.sh <url> [max_chars] [prompt]` (`KEENABLE_LIVE=1` for live) |
| Writing code | SDK `client.fetch(url)` — URL only in SDK 0.1.x. For `live`, `prompt`, `max_chars`, call HTTP (`GET /v1/fetch`) |

## Parameters

| Param | Default | Use it for |
| --- | --- | --- |
| `url` | required | Absolute http(s) URL. URL-encode it if it has its own query string |
| `prompt` | — | ≤2000 chars. A model reads the page and returns **only** the answer. Biggest context saver: prefer it whenever you need one detail from a long page |
| `max_chars` | 50000 | Cap the content. Cut content ends with `...`, and the response has `truncated: true` plus `total_chars` (the full length), so you know how much you are missing |
| `live` | false | Fetch from the source now. Use for pages that change often (status pages, pricing, changelogs) or that aren't indexed |

## Token discipline

1. Search first; snippets often answer the question.
2. When you need one fact from a long page, pass a `prompt` ("List every plan with its monthly price") instead of reading the whole page.
3. Otherwise set `max_chars` to what you need (8000–20000 is plenty for most articles).
4. Fetching many pages? Delegate to a subagent and bring back only the findings.

## Read the response

`url` (final URL after redirects — **cite this one**), `content`, `title`, `author`, `published_at`, `truncated`, `total_chars`.

`published_at` is an ISO 8601 UTC string, the same format as on search results, and is left out when the publish date is unknown. Older versions of the API sent Unix seconds, so code that reads stored older responses should accept both.

## Errors

| Status / code | Do |
| --- | --- |
| 404 `page_not_found` | Check the URL; search for the page instead |
| 403 / 422 `target_blocked`, paywall, login | **Skip the URL**, fetch another source. Don't retry the same call |
| 429 `target_rate_limited` | The site throttled us. Wait `Retry-After`, or use another source |
| 429 (your limit) | Wait `Retry-After`. Keyless: 1,000 req/h + 10 req/s per IP |
| 502 / 504 | Retry up to 3× with backoff, then try another URL |
| 402 | **Stop.** Out of credits; tell the user |
| 400 `missing_app_title` | Raw keyless HTTP needs `X-Keenable-Title` |

If a page needs JavaScript rendering or a login that Fetch can't get past, say so and fall back to a browser tool if one is available.

## Examples

```bash
scripts/fetch.sh https://docs.keenable.ai/llms.txt
scripts/fetch.sh https://www.typescriptlang.org/docs/handbook/2/everyday-types.html 20000 "List the primitive types, one per line"
KEENABLE_LIVE=1 scripts/fetch.sh https://status.example.com/
```

MCP:
```
fetch_page_content { "url": "https://example.com/pricing", "prompt": "Every plan with monthly price and request limit, as a markdown table", "live": true }
```

## References

- Fetch guide: https://docs.keenable.ai/products/fetch.md
- API reference: https://docs.keenable.ai/api-reference/fetch.md
- Errors: https://docs.keenable.ai/errors.md
