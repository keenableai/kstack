# k-compete modes in detail

Queries, prompts and file templates for each mode. Angle-bracket parts are placeholders. Tool
parameter names are those of `search_web_pages`, `fetch_page_content` and `select`.

## Mode 1: competitor profile

### Sources per section

| Section | Tool call | Notes |
|---|---|---|
| Positioning | `fetch_page_content { url: "https://<domain>/", prompt: "The headline, subheadline and the one-sentence description of what the product is and who it is for. Verbatim." }` | Label "vendor says" |
| Product | `fetch_page_content` on the product or features page, `prompt: "List each product or module with its one-line description as written."` | Find the URL with `search_web_pages { query: "<competitor> product features overview", site: "<domain>", max_results: 5 }` |
| Target customer | `fetch_page_content` on the customers page, `prompt: "Which industries, company sizes and job titles does this page say the product is for? Quote the sentences."` | Cross-check with who actually appears in mode 4 |
| Pricing | Mode 3 on the one pricing page | Record "no public pricing" with the pricing page URL when that is the case |
| Recent moves | `search_web_pages { query: "<competitor> announces", published_after: "180d", max_results: 15, snippet_max_length: 400 }`, plus queries for "launches", "raises funding", "acquires", "names new chief", "pricing change". Then the changelog or blog with `live: true` | One line per move: date, what, source |
| Strengths, weaknesses | `search_web_pages` with `exclude_domains: ["<domain>"]`: "<competitor> review after a year of use", "switched from <competitor> to", "switched to <competitor> from", "<competitor> limitations", "<competitor> vs alternatives comparison", "problems with <competitor>" | Independent pages only |

### Independence rules

- The vendor's site, its press releases and paid placements are "vendor says". They can support
  positioning, product and price. They cannot support a strength.
- Review aggregators and affiliate comparison pages count as one source each, however many reviews
  they hold. Quote the individual review sentence, not the star rating summary.
- A competitor's page about this vendor (an "alternative to" page) is biased. It may support a
  weakness only together with an unrelated page that states the same thing.
- Two pages that quote the same original text are one source. Cite the original.

### With `select`

One call gathers independent opinions with counts. Run it, then keep points with `sources >= 2`.

```sql
SELECT SEM_NORM(point, 'merge statements that describe the same strength or weakness') AS point,
       MODE(kind) AS kind,
       COUNT(DISTINCT url) AS sources
FROM (
  SELECT url, UNNEST(SEM_EXTRACT_ALL(content,
      'one specific strength or weakness of <competitor> stated by the author of this page',
      point := 'the strength or weakness in one short phrase',
      kind := 'strength or weakness',
      evidence := 'per_field'), recursive := true)
  FROM WEB_SEARCH(
    '<competitor> review after a year of use',
    'why we switched from <competitor>',
    'why we switched to <competitor>',
    '<competitor> limitations and problems',
    '<competitor> compared with alternatives hands-on',
    'site:reddit.com <competitor> experience',
    published_after := '2y')
  WHERE url NOT LIKE '%<domain>%'
)
GROUP BY SEM_NORM(point, 'merge statements that describe the same strength or weakness')
ORDER BY sources DESC
```

If this call runs long, split it the way mode 4 does: a search-only call first, then the extraction
over slices of the stored pages id.

### Profile template

```markdown
# <Competitor> - competitor profile
competitor: <name> | domain: <domain> | date: <YYYY-MM-DD> | modes run: 1 | result sets: <ids>

## Positioning (vendor says)
- "<verbatim headline>" [1]

## Product
- <module>: <one line> [2]

## Pricing
<mode 3 table, or "No public pricing" [3]>

## Target customer
- Stated: <industries, sizes, titles> [4]
- Observed: <what the named customers have in common> [5][6]

## Recent moves (last 180 days)
- <YYYY-MM-DD> <what happened> [7]

## Strengths (independent sources)
- <point> [8][9]

## Weaknesses (independent sources)
- <point> [10][11]
- <point> (single source) [12]

## Not found
- <section or fact searched for and not found, with the queries used>

## Sources
[1] <url> | fetched <date> | "<quote>"
```

## Mode 2: battlecard

Inputs: the mode 1 profile, `.kstack/icp.md` (Product, ICP, Voice), and our own public pages
(pricing, docs, customers) fetched the same way as the competitor's.

Rules:

1. Fill "where they win" before "where we win". An empty "where they win" block means the research
   is not done; go back to the independent sources.
2. Each row compares the same dimension on both sides (price per seat against price per seat, not
   our price against their feature gap).
3. `their_source` is a page about them. `our_source` is our public page or a line in `icp.md`. A row
   with one side unsourced is moved to "Open questions", not kept as a claim.
4. Objections come from what buyers and reviewers actually wrote about choosing them. Quote the
   objection. The answer uses only facts cited elsewhere in the card.
5. Landmines are questions for the rep to ask the buyer, each built on a sourced weakness. They are
   questions, not claims about the competitor.
6. No superlatives and no claims about the competitor's intent, finances or future.

Template:

```markdown
## Battlecard: us vs <Competitor>
date: <YYYY-MM-DD> | profile date: <YYYY-MM-DD>

### Where they win
| Dimension | Them | Us | their_source | our_source |
|---|---|---|---|---|

### Where we win
| Dimension | Us | Them | our_source | their_source |
|---|---|---|---|---|

### Objections and answers
| Objection (as buyers put it) | objection_source | Answer | answer_sources |
|---|---|---|---|

### Landmines to set
| Question to ask the buyer | Why it matters | source |
|---|---|---|

### Open questions
- <claim that could not be sourced on both sides>
```

## Mode 3: pricing and packaging table

1. Find each pricing URL: `search_web_pages { query: "<vendor> pricing plans", site: "<vendor-domain>", max_results: 3 }`.
   Some vendors split pricing across pages (per product, or a separate add-ons page). Include each.
2. Run the worked SQL in `SKILL.md`. Columns returned: `vendor, plan, price, currency, unit, limits`
   plus `<field>_evidence` lists, and `url`.
3. Map to the output table: `domain` = the vendor's bare domain, `price_source` = `url`,
   `price_quote` = the shortest `price_evidence` item that contains the number.
4. Checks before writing:
   - **Billing basis.** A page showing monthly and annual prices yields one number. Read
     `price_evidence`, state the basis in `unit`, and add a second row for the other basis when the
     quote shows it.
   - **Currency and region.** Pricing pages localise. Record the currency the page showed and do
     not convert.
   - **Contact sales.** `price` blank, quote the phrase the page uses.
   - **Free tier and trial.** A free plan is a row with price 0. A trial is not a plan; put it in `limits`.
   - **Add-ons and overages.** Extra rows with `plan` = "<plan> add-on: <name>".
   - **Stale page.** `WEB_FETCH` has no live argument and may return a stored copy. For a price that
     will be quoted to a buyer, re-read with `fetch_page_content { url, live: true, prompt: "The price of the <plan> plan with its unit, verbatim." }` and prefer the live value. Record the fetch date.
   - **Rendered pricing.** If a page returns no plans, the prices may load with scripts. Say so, leave
     the vendor's rows blank and list the URL under "could not read".
5. Follow-ups reuse the result-set id, for example a normalised comparison:

```sql
SELECT vendor, plan, TRY_CAST(price AS DOUBLE) AS price, currency, unit
FROM <result_set_id>
WHERE TRY_CAST(price AS DOUBLE) IS NOT NULL
ORDER BY vendor, price
```

Do not compute a "price per unit" across vendors unless the units are the same as written.

## Mode 4: customer-proof mining

### Search angles (call 1)

Give `WEB_SEARCH` at least six, covering each evidence type:

| Evidence type | Angle |
|---|---|
| case_study | `site:<competitor-domain> case study customer results`; `<competitor> customer story` |
| logo_wall | `<competitor> customers trusted by companies`; then `WEB_FETCH` the customers page directly |
| testimonial | `companies using <competitor> testimonial from a named customer` |
| job_post | `job posting requires experience with <competitor>`; add `published_after := '1y'` in a separate call |
| docs_mention | `integration guide connect your <competitor> account docs`; `<competitor> integration setup help center` |
| migration | `we migrated to <competitor> engineering blog`; `why we chose <competitor>` |

The customers page and the case-study index are known URLs, so also read them directly:

```sql
SELECT url, UNNEST(SEM_EXTRACT_ALL(content, 'a customer company named on this page',
    company := 'customer company name only',
    domain := 'customer company website domain, only when the page shows it',
    usage := 'how the page shows that this company uses <competitor>, one short phrase',
    evidence := 'per_field'), recursive := true)
FROM WEB_FETCH('https://<competitor-domain>/customers', 'https://<competitor-domain>/case-studies')
```

### Extraction (call 2) slices

Run the call 2 query from `SKILL.md` once per slice of the pages result set:

| Slice | WHERE |
|---|---|
| Vendor case studies | `url LIKE '%<competitor-domain>%' AND (url LIKE '%case-stud%' OR url LIKE '%customer%')` |
| Job posts | `url LIKE '%career%' OR url LIKE '%job%'` |
| Docs and help centers | `url LIKE '%docs%' OR url LIKE '%help%' OR url LIKE '%integration%'` |
| Everything else off the vendor's domain | `url NOT LIKE '%<competitor-domain>%'` with `ORDER BY url LIMIT 25 OFFSET <n>` |

Keep slices at about 25 pages per call. A slow call is not a failure, but a call that covers the
whole page set at once does not return.

### From rows to the CSV

| CSV column | From |
|---|---|
| `domain` | `domain`, bare host, lowercase, no `www`. Blank when the page did not show it and one `search_web_pages` for the company name did not confirm it |
| `company`, `company_source` | `company`, and the `url` that names it |
| `uses_<name>` | `yes` |
| `uses_<name>_date` | date stated on the page, else `published_at`, YYYY-MM-DD. Blank when neither exists |
| `uses_<name>_source` | `url` |
| `uses_<name>_quote` | the shortest `company_evidence` item that states usage, under 200 chars |
| `evidence_type` | set by you from the slice, the URL and the extracted `usage`, using the evidence types in `SKILL.md` step 6 |
| `evidence_count` | number of distinct pages that show this company using the competitor |
| `note` | `stale`, `domain not shown`, `single source`, or blank |

Then:

1. Drop rows per step 7 of `SKILL.md` (the competitor itself, resellers, agencies listing clients,
   partners, quotes that do not state usage).
2. Drop companies on the Do-not-contact list in `.kstack/icp.md`.
3. One row per company. Keep the strongest evidence type (the order of the table in `SKILL.md`
   step 6) in the `uses_<name>` columns and the number of pages in `evidence_count`, which
   `k-qualify` can score.
4. A job post or docs mention shows the tool is in use; it does not show a contract. Keep the
   evidence type honest and let the reader weigh it.
5. Write with Python's `csv` module so quotes containing commas survive.
6. Add a `Customers` section to `.kstack/compete/<name>.md` with the count per evidence type and the
   ten rows with the most recent dates.

### Handoff to k-qualify

`k-find`'s merge script loads `<name>-customers.csv` into `.kstack/accounts.csv`. The `domain`
column is the key; the script prints rows with a blank domain, which need one to be found first.
The `uses_<name>` columns already have the shape `k-qualify` writes for a signal.

## Without `select`

- Mode 3: one `fetch_page_content` per pricing page with `live: true` and the prompt from step 5.
- Mode 4: run the call 1 angles as parallel `search_web_pages` calls (`max_results: 20`,
  `snippet_max_length: 400`), judge from snippets, and confirm each kept page with
  `fetch_page_content { url, prompt: "Which companies does this page state are customers or users of <competitor>? For each: name, website if shown, and the sentence that states it. NONE if none." }`.
  More than five fetches go to a subagent that returns only CSV rows.
