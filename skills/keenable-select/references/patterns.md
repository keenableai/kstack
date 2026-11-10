# SELECT patterns

Copy, then replace the angle-bracket parts. Each pattern is one `select` call.

## 1. Entity list with consensus ranking

Most-mentioned entities across many pages, with the most common value per field.

```sql
SELECT SEM_NORM(tool, 'merge editions and plans of the same tool') AS tool,
       COUNT(DISTINCT url) AS sources,
       MODE(license) AS license
FROM (
  SELECT url, UNNEST(SEM_EXTRACT_ALL(content, 'an open-source vector database',
      tool := 'product name',
      license := 'software license name'), recursive := true)
  FROM WEB_SEARCH(
    'best open source vector databases comparison',
    'vector database benchmark self-hosted',
    'alternatives to managed vector databases',
    'site:github.com vector database',
    'site:news.ycombinator.com which vector database',
    'vector search engine for RAG production experience')
)
GROUP BY SEM_NORM(tool, 'merge editions and plans of the same tool')
ORDER BY sources DESC
```

## 2. Recent events with dates

```sql
SELECT url, title, published_at,
       SEM_EXTRACT(content, 'a funding round announced on this page',
         company := 'company that raised money',
         amount_usd := 'amount raised in USD, number only',
         round := 'round name such as Seed or Series B',
         evidence := 'per_field') AS r
FROM WEB_SEARCH(
  'AI infrastructure startup raises Series A',
  'seed round AI developer tools announced',
  'funding announcement inference startup',
  'site:techcrunch.com AI startup funding',
  'venture round machine learning platform',
  'raises million to build AI agents',
  published_after := '30d')
WHERE SEM_MATCH(content, 'the page announces a specific funding round')
```

## 3. Company facts keyed on company (two steps)

Step 1, products with their company:

```sql
SELECT DISTINCT SEM_NORM(company, 'merge a subsidiary into its parent') AS company
FROM (
  SELECT UNNEST(SEM_EXTRACT_ALL(content, 'a web search API product',
      product := 'product name', company := 'company that makes it'), recursive := true)
  FROM WEB_SEARCH('<angle 1>', '<angle 2>', '<angle 3>', '<angle 4>', '<angle 5>', '<angle 6>')
)
GROUP BY SEM_NORM(company, 'merge a subsidiary into its parent')
```

Step 2: one search per company, read from the step-1 result-set id. To search once per row, put
`WEB_SEARCH` **in the SELECT list** as an expression built from a column. Putting it in `FROM` with a
column (for example `LATERAL WEB_SEARCH(c.company ...)`) is rejected, because a `WEB_SEARCH` in `FROM`
takes only string literals.

```sql
SELECT company,
       WEB_SEARCH(company || ' total funding raised') AS pages
FROM <result_set_id>
```

Then extract the facts from the stored pages of that run, still keyed on `company`. The `select` tool
description (Example 3) shows the exact current shape. Check it before a large run.

## 4. Read known pages

```sql
SELECT url,
       SEM_EXTRACT(content, 'pricing plan',
         plan := 'plan name', monthly_usd := 'monthly price in USD, number only') AS p
FROM WEB_FETCH('https://<vendor-a>/pricing', 'https://<vendor-b>/pricing')
```

## 5. Follow-up on a stored result set

```sql
SELECT * FROM <result_set_id>
WHERE TRY_CAST(sources AS INTEGER) >= 3
ORDER BY sources DESC
```

## Pitfalls

- An example value in a description (`'e.g. Series B'`) leaks into every row. Describe the value's shape instead.
- `GROUP BY name_alias` after `SEM_NORM` does not merge. Repeat the full `SEM_NORM(...)` call.
- One page = one opinion. Use `COUNT(DISTINCT url)` to weight, and `evidence` to audit.
