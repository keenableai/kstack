---
name: k-find
description: Build an account list from the ICP and save it as .kstack/accounts.csv, one row per company keyed on domain with a source URL per cell. Runs one SELECT query over many search angles and ranks companies by how many independent pages mention them, or falls back to parallel web searches. Also finds lookalikes from seed domains by reading the seeds' own pages and searching for the traits they share. Use when the user says "find companies", "build a list", "find accounts", "prospect list", "companies like these", "lookalikes", "more like acme.com", or "who else fits our ICP". (kstack)
---

# k-find - list builder, find stage

Turn `.kstack/icp.md` (or a few seed domains) into `.kstack/accounts.csv`. Over-collect, dedupe by domain, verify the top rows, drop exclusions.

<!-- kstack:rules:start -->
<!-- kstack:rules:end -->

## Steps

1. **Choose the mode.** Seed domains given ("companies like a.com, b.com") means lookalike mode: follow [references/lookalikes.md](references/lookalikes.md) for steps 2-3, then rejoin at step 4. Otherwise ICP mode. Ask for the target count if not stated (default 50) and collect at least three times that.

2. **Write 6-8 search angles from the ICP.** Each angle must reach a different kind of page. Rewordings of one query do not count. Fill these from the ICP one-line, industry, geography and signals:

   | Angle | Shape |
   |---|---|
   | Category list | `list of <industry> companies in <geography>` |
   | Comparison | `<category> vendors compared` or `alternatives to <known player>` |
   | Funding or news | `<industry> startup raises <stage>` (add `published_after := '1y'` only in a separate query) |
   | Event | `exhibitors <industry trade fair> <geography>` |
   | Directory | `site:<directory or association domain> <category>` |
   | Customer proof | `case study <ICP type> chose <tool the ICP uses>` |
   | Signal | one phrasing per ICP signal, such as `<ICP type> hiring <role>` |
   | Community | `site:reddit.com <category> which company` |

3. **Run one `select` query** (primary route). Replace the angle-bracket parts; keep field descriptions free of example answers.

   ```sql
   SELECT SEM_NORM(company, 'merge legal suffixes, product names and regional subsidiaries into the parent company') AS company,
          MODE(domain) AS domain,
          COUNT(DISTINCT url) AS mentions,
          MIN(url) AS company_source,
          MODE(hq_country) AS hq_country,
          MODE(what) AS what
   FROM (
     SELECT url, UNNEST(SEM_EXTRACT_ALL(content,
         'a company that sells fleet telematics software to trucking or logistics operators',
         company := 'company name',
         domain := 'company website domain, bare host without scheme or path',
         hq_country := 'headquarters country',
         what := 'what the company sells, one short phrase'), recursive := true)
     FROM WEB_SEARCH(
       'list of fleet telematics software vendors in Europe',
       'European truck fleet management software companies comparison',
       'telematics startup for hauliers raises funding',
       'alternatives to the leading fleet tracking platform for trucking companies',
       'exhibitors telematics transport logistics trade fair Europe',
       'site:g2.com fleet management software for trucking',
       'case study haulage company chose telematics provider',
       'market map commercial vehicle telematics providers Europe')
   )
   GROUP BY SEM_NORM(company, 'merge legal suffixes, product names and regional subsidiaries into the parent company')
   ORDER BY mentions DESC
   ```

   - The positional description is the ICP one-line. It decides what gets extracted, so state industry and buyer in it.
   - No `LIMIT`. Keep the result-set id; later skills and follow-up filters read it instead of searching again.
   - For per-row sources, query the result set of the inner extraction: `hq_country_source` and `what_source` are the `url` of a page that states the value. `company_source` is the page that named the company.
   - Too few rows: run a second query with 6 new angles and merge. Timeout or error: split the angles across two smaller queries. `select` not connected: use the fallback.

   **Fallback, no `select`.** Issue the same angles as parallel `search_web_pages` calls (`max_results: 20`, `snippet_max_length: 500`, `exclude_domains` for the user's own site). Take company names from titles and snippets. For list pages, `fetch_page_content` with `prompt: "Every company named on this page as: company | website domain | country | what it sells"`. More than five fetches go to a subagent. Count `mentions` as the number of distinct result URLs naming the company.

4. **Save the raw rows** as CSV in `.kstack/tmp/found.csv` with the columns under Output, then merge:

   ```bash
   python3 <skill-dir>/scripts/merge_accounts.py .kstack/tmp/found.csv --into .kstack/accounts.csv --icp .kstack/icp.md
   ```

   The script normalizes domains (strips scheme, `www.`, path), dedupes on `domain`, keeps existing cells and fills only blanks, keeps the higher `mentions`, drops every domain listed under Exclusions and Do-not-contact in the ICP, and prints rows that have no domain.

5. **Resolve and verify domains.** For rows without a domain and for the top 20 rows by `mentions`: `fetch_page_content { "url": "https://<domain>", "prompt": "Company name and one sentence on what it sells" }`. If the name on the page is not the company, or the row has no domain, `search_web_pages { "query": "<company> official website", "max_results": 3 }` and take the domain only when the result is plainly the company's own site. Still unresolved: drop the row and list it in the reply. Never construct a domain from a company name. Hand this step to a subagent.

6. **Apply category exclusions.** Remove rows matching a `Category:` line under Exclusions (aggregators, agencies, the user's competitors if listed) and rows that are directories or publishers rather than companies. Re-run the merge script after edits; it is idempotent.

7. **Stop.** List building only. Do not score, enrich, look up people or draft messages.

## Output

`.kstack/accounts.csv`, one row per company:

```csv
domain,company,company_source,mentions,hq_country,hq_country_source,what,what_source,fit_reason,fit_reason_source,found_via
acme-telematics.example,Acme Telematics,https://example.org/telematics-vendors-europe,7,Netherlands,https://example.org/telematics-vendors-europe,fleet management platform,https://example.org/telematics-vendors-europe,,,icp
```

- `mentions` is the count of distinct pages naming the company. One mention is a lead, not a fact; flag those rows.
- `found_via` is `icp` or `lookalike:<seed domain>`. `fit_reason` is filled in lookalike mode and blank otherwise.
- Empty cell means unknown. No `score` columns yet.

Reply with the path, row count, how many were dropped (exclusions, no domain, failed verification), the result-set id, the ten top rows as a table, and the angles used.

## Next

`/k-qualify` checks each account for the ICP's buying signals and adds a transparent score. To add plain columns first (headcount, tech stack), use `/k-enrich`.
