---
name: company-research
description: Research companies with Keenable, covering profiles, products, funding, leadership, competitors, recent news and market maps, plus lists of companies that match criteria. Use for competitor analysis, market research, due diligence, building a company list or landscape, account research before a sales call, or "who are the players in X".
context: fork
---

# Company Research

## Pick the tool for the job

| Job | Tool |
| --- | --- |
| **List / landscape** ("AI infra startups in Berlin", "all vendors of X") | **Keenable SELECT** (`select`): one query extracts and dedupes across dozens of pages |
| **Deep dive on one company** | `search_web_pages` (parallel, many angles) + `fetch_page_content` with `prompt` |
| **Quick fact** (HQ, CEO, homepage) | One `search_web_pages`. Cards may answer directly |
| **Latest news** | `search_web_pages` with `published_after: "30d"` (or `"7d"`) |

No SELECT access? Build lists with parallel searches + extraction from snippets (see "Without SELECT").

## Deep dive: one company

Run these searches **in parallel** (`snippet_max_length: 500`):

| Angle | Query pattern | Filters |
| --- | --- | --- |
| Overview | `<Company> company overview what they do` | — |
| Product | `<Company> product features pricing` | `site: <company domain>` |
| Funding | `<Company> funding round raised investors` | — |
| People | `<Company> CEO founders leadership team` | — |
| Competitors | `<Company> competitors alternatives comparison` | `exclude_domains: [<company domain>]` |
| News | `<Company> news announcement` | `published_after: "90d"` |
| Customers/voice | `<Company> review experience` | `site: reddit.com` / `news.ycombinator.com` |

Then fetch with prompts only where snippets fall short, for example the pricing page (`live: true`, prompt "every plan and price") or the funding announcement (prompt "round, amount, date, lead investors").

Disambiguate early: same-name companies are common. Pin the domain in step one and use it in `site:` / `exclude_domains` afterwards.

## List / landscape with SELECT

```sql
SELECT SEM_NORM(company, 'merge a subsidiary into its parent; one row per company') AS company,
       COUNT(DISTINCT url) AS sources,
       MODE(website) AS website,
       MODE(what_they_do) AS what_they_do,
       MODE(hq_city) AS hq_city
FROM (
  SELECT url, UNNEST(SEM_EXTRACT_ALL(content, 'a startup building AI inference infrastructure',
      company := 'company name',
      website := 'company homepage URL',
      what_they_do := 'what the company builds, 12 words or fewer',
      hq_city := 'headquarters city'), recursive := true)
  FROM WEB_SEARCH(
    'AI inference infrastructure startups list',
    'companies building GPU inference platforms',
    'LLM serving startup raises funding',
    'market map AI infrastructure inference layer',
    'site:news.ycombinator.com inference provider launch',
    'alternatives for hosted model inference')
)
GROUP BY SEM_NORM(company, 'merge a subsidiary into its parent; one row per company')
ORDER BY sources DESC
```

Then enrich company facts (funding, headcount) **keyed on company** in a follow-up query over the result-set id. See `keenable-select/references/patterns.md`.

## Without SELECT

Run 6+ parallel searches with different angles, extract `name | site | one-liner` from snippets into a scratch table, dedupe by domain, then verify the top rows with one search each.

## Accuracy rules

- Funding amounts, valuations and headcounts: two independent sources, or mark as single-source. Prefer the company's or lead investor's announcement.
- Always show **as-of dates** for funding and leadership. Both go stale fast.
- Don't key company facts on product names.

## Output

1. **Results**: a table (one row per company) or a profile with sections: Overview · Product · Funding · People · Competitors · Recent news.
2. **Sources**: `[n] Title (url) - date`, one line on what each supports.
3. **Notes**: conflicts, uncertainty, as-of dates. Include the SELECT result-set id for follow-ups.
