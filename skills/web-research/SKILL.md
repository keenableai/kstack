---
name: web-research
description: Multi-source web research with Keenable that plans sub-questions, runs parallel searches, reads only the pages that matter, and writes a cited report with conflicts and confidence called out. Use for research questions, market or technology overviews, "what's the state of X", comparisons, literature scans, due diligence, or any question that needs more than one or two searches to answer well.
context: fork
---

# Web Research

Answer a research question from the live web with traceable citations, without flooding the context with raw pages.

## Tools

Use, in order of preference:

1. **Keenable MCP**: `search_web_pages`, `fetch_page_content`.
2. **Shell fallback**: `../keenable-search/scripts/search.sh`, `../keenable-fetch/scripts/fetch.sh` (keyless).
3. **Keenable SELECT** (`select` tool), when part of the answer is a table across many pages (see the `keenable-select` skill).

Don't mix in other web search tools in the same task. Mixed sources make ranking and citation inconsistent.

## Method

### 1. Frame (no tool calls)
Restate the question. Split it into 3–7 sub-questions that together answer it. Note the time window that matters (for example "since 2025", or "latest").

### 2. Search wide, in parallel
For each sub-question, issue **2–3 differently-angled searches in the same turn** (each takes well under a second):
- Describe the ideal page: `independent benchmark comparing X and Y latency`, not `X vs Y`.
- Vary the angle: primary source (`site:` the vendor/agency/journal), independent analysis, practitioner discussion (`site:reddit.com`, `site:news.ycombinator.com`), recent news (`published_after: "30d"`).
- Use `snippet_max_length: 400–600` and `max_results: 8–15` to keep results compact.
- Use `exclude_domains` to drop the subject's own site when you need independent views.

### 3. Triage on snippets
Snippets usually answer. Keep a running scratch list: claim → source numbers. Mark gaps and contradictions.

### 4. Read deep, selectively
Fetch only pages that are primary sources, hold the key number or quote, or resolve a contradiction. Prefer `fetch_page_content` with a `prompt` ("Extract the benchmark table with methodology notes") over reading whole pages. Use `live: true` for fast-changing pages.

If you need more than ~5 fetches, delegate batches to subagents and bring back findings only.

### 5. Verify
- Every precise figure (number, date, price, ranking) is backed by at least 2 independent sources, or flagged as single-source.
- Prefer the primary publisher over aggregators restating it.
- Check dates: `published_at` is an ISO 8601 string on both search and fetch, and is missing when unknown. Flag stale sources.

### 6. Write

```
## Answer
2–4 sentence direct answer.

## Findings
- Finding with inline citations [1][3]
- ...

## Disagreements & gaps
- Where sources conflict, which you trust more and why. What couldn't be verified.

## Sources
[1] Title (url) - publisher, date - one line on why it matters
...
```

Cite only pages you actually saw. Never invent a URL. Card URLs (`cards.keenable.ai/w/...`) expire after a day, so prefer a durable source for the same fact.

## Budget

Keyless allows 1,000 requests/hour per IP. A thorough report is typically 15–40 searches + 3–10 fetches. On 429, wait `Retry-After`. On 402, stop and tell the user.
