---
name: keenable-select
description: Turn a question into a table from live web pages with Keenable SELECT, one read-only DuckDB SQL query that searches, fetches, extracts fields with an LLM, and deduplicates. Use when the user wants structured data from many pages, such as lists of companies, products, prices, people, events or rankings, comparison tables, counts across sources, or a CSV, and reading pages one at a time would be slow.
---

# Keenable SELECT

One `select` tool call runs many web searches, fetches the pages, extracts the fields you ask for, merges duplicates and returns rows. Use it instead of looping over search + fetch by hand whenever the answer is a **table**.

## Setup

SELECT is its own MCP server (separate from search/fetch) and needs a free Keenable account:

```bash
claude mcp add keenable-select --transport http https://select.keenable.ai/mcp --scope user
```

Then `/mcp` → **keenable-select** → **Authenticate**. Other clients: https://docs.keenable.ai/select.md. If the `select` tool isn't available, fall back to the `keenable-search` + `keenable-fetch` skills and build the table yourself.

The `select` tool's own description is the full dialect guide. **Read it**; this skill is a cheat sheet on top.

## Building blocks

| Piece | What it does |
| --- | --- |
| `WEB_SEARCH('q1', 'q2', ..., published_after := '30d')` | Table of merged, URL-deduplicated pages: `url, title, content, published_at, query` |
| `WEB_FETCH('https://a', 'https://b')` | One row per known URL |
| `SEM_EXTRACT(col, 'desc', name := 'desc', ...)` | One value/object per row; null when the page doesn't say |
| `SEM_EXTRACT_ALL(col, 'what one entity is', name := 'desc', ...)` | **All** matches per row as a list; pair with `UNNEST(..., recursive := true)` |
| `SEM_MATCH(col, 'predicate')` | LLM true/false filter for `WHERE` |
| `SEM_SCORE(col, 'query')` | Relevance for `ORDER BY` (only if more specific than the searches) |
| `SEM_NORM(col, 'guidance')` | Canonical key for `GROUP BY` ("Google LLC", "GOOGL" → "Google"). Repeat the call in `GROUP BY`, never a bare alias |
| `evidence := 'per_field'` | Adds verbatim quotes per field so you can spot-check |

## Rules that make queries work

1. **Start simple.** One `WEB_SEARCH` + one `SEM_EXTRACT_ALL` + `UNNEST`. Complex queries fail more often. Chain later queries off the result-set id instead.
2. Give `WEB_SEARCH` **6+ genuinely different phrasings** (angles, sources, `site:` variants), not rewordings of one query.
3. Field descriptions carry format hints (`'price in USD, number only'`, `'date, YYYY-MM-DD'`). **Never** put an example answer in a description; the extractor copies it.
4. Pin down ambiguous fields: announced vs effective date, net vs gross, company vs product.
5. Company facts belong to the company: extract `company` next to `product`, then search per company (`WEB_SEARCH(company || ' funding')`).
6. Use `LIMIT` only for top-k questions. "All X" means no `LIMIT`.
7. Extraction doesn't fact-check. Rank by `COUNT(DISTINCT url)` and cross-check precise numbers across independent pages.
8. Never replace an extracted value with a hedge like "varies".

## Result sets: reuse, don't re-search

Every call returns a result-set id (e.g. `ra84968f0532`), kept **30 days**. Follow-ups query it directly, in seconds, with no new searches:

```sql
SELECT model, range_km, price_eur FROM ra84968f0532
WHERE TRY_CAST(price_eur AS INTEGER) < 30000
ORDER BY TRY_CAST(range_km AS INTEGER) DESC
```

The searched pages are stored as their own result set too, so you can ask a new question of the same pages.

## Template

```sql
SELECT SEM_NORM(name, 'merge variants of the same product') AS name,
       COUNT(DISTINCT url) AS sources,
       MODE(price_usd) AS price_usd
FROM (
  SELECT url, UNNEST(SEM_EXTRACT_ALL(content, 'a <entity> mentioned on the page',
      name := '<entity> name',
      price_usd := 'starting price in USD per month, number only'), recursive := true)
  FROM WEB_SEARCH('<angle 1>', '<angle 2>', '<angle 3>', '<angle 4>', '<angle 5>', 'site:reddit.com <angle 6>')
)
GROUP BY SEM_NORM(name, 'merge variants of the same product')
ORDER BY sources DESC
```

More recipes: [references/patterns.md](references/patterns.md).

## Expect

- Seconds to minutes per query. A long wait is not a hang.
- Tables over ~50,000 chars come back as a sample; the full table stays under the result-set id.
- `show_preview: true` returns a few rows only (cheap sanity check before a big run).
- `generate_html_report` publishes result sets as a shareable page; build it from **aggregated** result sets so it finishes in time. `revoke_html_report` takes it down.

## Errors

`401` check credentials / sign in again · `429` too many concurrent queries, retry shortly.

## Output

Return the table (markdown, or CSV if asked), the result-set id for follow-ups, a Sources list of the top URLs, and Notes on conflicts or low-source rows.
