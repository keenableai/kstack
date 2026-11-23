---
name: keenable-search
description: Search the live web with Keenable and get ranked pages with extracted text, ready to cite. Works with no API key. Use when the user needs current facts, news, documentation, prices, comparisons, or anything past the model's training cutoff, or asks to "search the web", "look up", "find sources", or "what's the latest on".
---

# Keenable Search

Ranked web pages with their text already extracted, from Keenable's own index. **No account or API key needed** to start.

## Pick the surface

| You have | Use |
| --- | --- |
| Keenable MCP connected (`search_web_pages` tool visible) | Call `search_web_pages`. Done. |
| A shell, no MCP | `scripts/search.sh "<query>" [max_results]` (curl, keyless, uses `KEENABLE_API_KEY` if set) |
| Writing code | SDK: `pip install keenable` / `npm install keenable` — see the `build-with-keenable` skill |
| The Keenable CLI installed | `keenable search "<query>" -p` |

Check for the MCP tool first: it is the cheapest path and needs no setup. To add it: `claude mcp add keenable --transport http https://api.keenable.ai/mcp --scope user`.

## Write good queries

The index is **semantic**. Describe the page you want, not keywords.

- Good: `blog post comparing Postgres and MySQL replication performance`
- Weak: `postgres mysql replication`

For a broad question, **run several narrow searches in parallel** with different phrasings (each answers in well under a second) instead of one wide query. Results are already ranked, so do not re-rank them yourself.

## Parameters

| Param | Values | Use it for |
| --- | --- | --- |
| `query` | string, required | Plain-language description of the ideal page |
| `max_results` | 1–50, default 10 | 3–5 for a quick fact, 10–20 for research, up to 50 for surveys |
| `snippet_max_length` | 180–10000 | Set ~300–600 to save context when you only need to rank/cite. Default snippets can run to thousands of chars |
| `site` | domain or domain/path | `arxiv.org`, `github.com/microsoft`. Subdomains included |
| `exclude_domains` | list of domains (MCP tool) | Drop SEO farms, aggregators, or the vendor's own site when you want independent sources |
| `published_after` / `published_before` | `YYYY-MM-DD`, ISO timestamp, or `30min` `2h` `7d` `1w` `1mo` `1y` | **The recency filter.** Drops pages with unknown publish date |
| `acquired_after` / `acquired_before` | same formats | Pages new to Keenable's index, whatever their publish date |
| `query_time` | timestamp or date | Point-in-time search (index as it stood then). **Not** a recency filter |
| `objective` | string, up to 1,000 chars | Only for multi-step or ambiguous searches. One to three sentences: what the query leaves out and what earlier searches found, not a restatement of the question. No personal or confidential information (it is sent to Keenable with the query). Helps the ranker pick pages for the task; costs nothing extra |
| `mode` | `pro` (default) / `realtime` | `realtime` for latency-critical loops |
| `disable_cards` | bool | Drop Keenable-written cards (prices, FX, company facts) in favour of web pages |

## Read the results

Each result has `title`, `url`, `snippet` (markdown, may start mid-sentence), `published_at` (ISO 8601), `acquired_at`.

- Snippets usually answer the question. Fetch the full page (`keenable-fetch` skill) only when they fall short or you need exact wording.
- Search is semantic and **always returns something**. Judge relevance from title and snippet; an off-topic list means rephrase, not "no results".
- URLs starting `https://cards.keenable.ai/w/` are cards and **expire after one day**. Don't store them as permanent citations.
- A `warning` field means the query was a URL (Keenable fetched it) or only `site:` operators.

## Errors

| Status / code | Do |
| --- | --- |
| 400 `missing_app_title` | Raw HTTP keyless calls need header `X-Keenable-Title: <app name>` |
| 400 other | Fix the parameter named in `message`/`param`. Don't retry unchanged |
| 402 `insufficient_credits` | **Stop.** Tell the user to add credits. Do not retry |
| 429 | Wait `Retry-After` seconds, retry. Keyless is 1,000 req/h + 10 req/s per IP; an API key removes the hourly cap |
| 5xx / 529 | Retry up to 3× with backoff, honouring `Retry-After` |

Never ask the user to paste an API key into chat. Point them to https://docs.keenable.ai/api-keys and have them set `KEENABLE_API_KEY`.

## Cite

Answer with numbered sources: `[1] Title (url)`. Mention the publish date when freshness matters.

## Examples

```bash
scripts/search.sh "release notes for the latest stable Rust version" 5
```

MCP:
```
search_web_pages { "query": "analysis of EU AI Act enforcement timeline", "published_after": "30d", "max_results": 10, "snippet_max_length": 500 }
search_web_pages { "query": "post-training quantization methods for LLMs", "site": "arxiv.org", "published_after": "2026-01-01" }
```

## References

- Search guide: https://docs.keenable.ai/products/search.md
- API reference: https://docs.keenable.ai/api-reference/search.md
- Errors: https://docs.keenable.ai/errors.md
