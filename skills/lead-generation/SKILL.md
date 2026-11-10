---
name: lead-generation
description: Build enriched, scored lead lists from the live web with Keenable SELECT and search. It defines an ideal customer profile, finds matching companies, enriches them with firmographics and buying signals, scores fit, and exports CSV. Use for prospecting, ICP-based account lists, finding companies hiring for a role or using a technology, outbound target lists, or "find me companies like X".
---

# Lead Generation

Turn an ideal customer profile (ICP) into a deduplicated, evidence-backed account list.

Requires the Keenable SELECT MCP (`select`) for anything beyond ~20 rows. Setup is in the `keenable-select` skill. Without it, use parallel `search_web_pages` and build the table from snippets.

## 1. Pin the ICP (ask if missing)

| Field | Example |
| --- | --- |
| Industry / product category | B2B developer tools |
| Geography | EU, or US + Canada |
| Size / stage | Seed–Series B, 10–200 employees |
| Signals | Hiring ML engineers, recently raised, launched an API, uses technology Y |
| Exclusions | Existing customers, competitors, named domains |
| Count | 50 |

Turn each criterion into something extractable or filterable. Vague criteria ("innovative") are not usable; ask the user to make them concrete.

## 2. Discover candidates (one SELECT)

```sql
SELECT SEM_NORM(company, 'one row per company; merge subsidiaries into the parent') AS company,
       COUNT(DISTINCT url) AS mentions,
       MODE(website) AS website,
       MODE(category) AS category,
       MODE(country) AS country
FROM (
  SELECT url, UNNEST(SEM_EXTRACT_ALL(content, 'a B2B developer tools company',
      company := 'company name',
      website := 'company homepage URL',
      category := 'what the company sells, 8 words or fewer',
      country := 'country of headquarters'), recursive := true)
  FROM WEB_SEARCH(
    '<ICP angle 1: category list / market map>',
    '<ICP angle 2: recent funding in category>',
    '<ICP angle 3: launch announcements>',
    '<ICP angle 4: alternatives to a known company>',
    'site:news.ycombinator.com <launch angle>',
    '<ICP angle 6: regional ecosystem list>')
)
GROUP BY SEM_NORM(company, 'one row per company; merge subsidiaries into the parent')
ORDER BY mentions DESC
```

No `LIMIT` when the user wants "all". Over-collect (about 2× the target count) because filtering removes rows.

## 3. Enrich and check signals

Query the result-set id. Per company, search for the signals (funding, hiring, tech) **keyed on company**, and extract with `evidence := 'per_field'` so every signal carries a quote. Use `published_after` so signals are recent (`"180d"` for funding, `"60d"` for hiring).

## 4. Score

Score transparently, for example:

| Criterion | Points |
| --- | --- |
| Category match | 0–3 |
| Geography match | 0–2 |
| Stage/size match | 0–2 |
| Each recent buying signal | +1 (max 3) |

Drop exclusions. Keep the score breakdown as columns so the user can re-weight.

## 5. Deliver

- A table sorted by score, plus a CSV file when asked: `company,website,country,category,stage,signal,signal_source_url,signal_date,score,notes`.
- The SELECT result-set ids, so the user can refine without re-searching ("only Germany", "add headcount").
- Notes: rows with a single source, stale signals, possible duplicates.

## Rules

- Public company information only. Do not scrape or guess personal emails or phone numbers. For people, give public role and profile URLs only, and only when the user asks for them.
- Every signal needs a source URL and date. No unsourced claims in the CSV.
- Verify the homepage domain for the top rows, since name collisions are common.
