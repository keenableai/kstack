# Lookalike mode

Input: 1-10 seed domains. Output: the same `.kstack/accounts.csv`, with `fit_reason`, `fit_reason_source` and `found_via = lookalike:<seed>` filled.

## 1. Read the seeds' own pages

Derive traits from what the seeds say about themselves, not from memory. One `select` call:

```sql
SELECT url, SEM_EXTRACT(content, 'the company that owns this site',
         company := 'company name',
         sells := 'product or service the company sells',
         buyer := 'type of customer the company sells to',
         industry := 'industry the company operates in',
         model := 'how the company charges its customers, one short phrase',
         hq_country := 'headquarters country',
         evidence := 'per_field') AS s
FROM WEB_FETCH('https://<seed-1>', 'https://<seed-1>/about', 'https://<seed-2>', 'https://<seed-2>/about')
```

Without `select`: `fetch_page_content` each seed homepage and `/about` with
`prompt: "What the company sells, who buys it, industry, business model, headquarters country. Quote the sentences."`

## 2. Write the shared traits

List the traits that hold for at least two thirds of the seeds (for one seed, all of its traits). Write
them as 3-5 testable statements, the same standard as ICP criteria:

- sells `<product type>` to `<buyer type>`
- `<industry>`, `<business model>`
- `<geography>` if the seeds share it

Show the traits to the user in one message before searching. If the seeds share nothing, say so and
ask which seed to follow. If `.kstack/icp.md` exists, drop any trait that contradicts it and say which.

## 3. Search for the traits

Angles: two built from the trait statements, one `alternatives to <seed company>` per seed (up to
three), one `companies like <seed company>`, one comparison or market-map angle, one directory `site:`
angle. At least six in total.

```sql
SELECT SEM_NORM(company, 'merge legal suffixes, product names and regional subsidiaries into the parent company') AS company,
       MODE(domain) AS domain,
       COUNT(DISTINCT url) AS mentions,
       MIN(url) AS company_source,
       MODE(fit_reason) AS fit_reason,
       list_filter(LIST({v: fit_reason, u: url}), x -> x.v = MODE(fit_reason))[1].u AS fit_reason_source,
       list_filter(LIST({v: fit_reason, q: query}), x -> x.v = MODE(fit_reason))[1].q AS found_by_query
FROM (
  SELECT url, query, UNNEST(SEM_EXTRACT_ALL(content,
      'a company that <trait statement 1> and <trait statement 2>',
      company := 'company name',
      domain := 'company website domain, bare host without scheme or path',
      fit_reason := 'what the page says this company sells and to whom, one short phrase'), recursive := true)
  FROM WEB_SEARCH(
    '<trait angle 1>', '<trait angle 2>',
    'alternatives to <seed company 1>', 'alternatives to <seed company 2>',
    'companies like <seed company 1>', '<category> market map',
    'site:<directory domain> <category>')
)
GROUP BY SEM_NORM(company, 'merge legal suffixes, product names and regional subsidiaries into the parent company')
ORDER BY mentions DESC
```

## 4. Fill the lookalike columns

- `fit_reason`: the trait the page states, in the page's terms. Not your opinion of the match.
- `fit_reason_source`: the page whose extracted phrase is the chosen `fit_reason` (the `list_filter`
  line). Fetch it with a `prompt` before you keep the row if the phrase looks generic.
- `found_via`: `lookalike:<seed>` when `found_by_query` is that seed's "alternatives to" or
  "companies like" angle; `lookalike:traits` when it is a trait angle. `found_by_query` is a helper:
  do not write it to the CSV.
- Remove the seeds themselves from the rows, then continue at step 4 of the skill (save, merge,
  verify domains, exclusions).

A company that appears only on pages comparing it with a seed is a competitor of the seed. That is
what a lookalike is, but if the seeds are the user's customers, the user may want them; if the seeds
are the user's own competitors, check the Exclusions section before keeping them.
