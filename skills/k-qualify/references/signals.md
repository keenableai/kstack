# Signal checks

One row per common signal. Every check is about the company. Replace the angle-bracket parts.
Field descriptions say what shape the value has and never contain a sample answer.

| Signal | Definition | Window | Search phrasings (per company) | Fields to extract | Proof that counts |
|---|---|---|---|---|---|
| Hiring for a role | Open posting for `<role>` at the company | 90d | `<company> hiring <role> job posting`; `<company> careers <role>`; `site:<domain> careers <role>` | `employer`, `job_title`, `posted` | Company careers page or its job board; an aggregator only when it names the employer |
| Raised funding | A priced round announced | 180d | `<company> raises funding round`; `<company> Series announcement`; `<company> investors led by` | `company`, `amount_usd` (number only), `round`, `announced` (YYYY-MM-DD) | Company press release or blog, or a news article naming the company |
| Launched a public API | Public API docs or an API launch post exist | 180d for "launched", none for "has" | `<company> API documentation`; `<company> launches public API`; `site:<domain> developers API reference` | `company`, `launched` (YYYY-MM-DD), `docs_url` | The docs page itself or the launch post on the company's domain |
| New executive | A named person started in `<role>` | 180d | `<company> appoints <role>`; `<company> names new <role>`; `<company> welcomes <role>` | `company`, `role`, `announced` | Press release or company blog. Record the role and date, not contact details |
| Uses a tool | The company states it uses `<tool>` | none | `<company> <tool> case study`; `site:<tool-vendor-domain> customers <company>`; `<company> engineering blog <tool>` | `company`, `tool`, `how_used` | Vendor case study naming the company, or the company's own blog, docs or job posting |
| Expanding to a region | New office, entity or team in `<region>` | 180d | `<company> opens office <region>`; `<company> expands to <region>`; `<company> hiring in <region>` | `company`, `region`, `announced` | Company announcement or local press naming the company |
| Pricing or packaging change | Pricing page changed or a new plan announced | 90d | `<company> new pricing announcement`; `<company> introduces plan`; fetch `https://<domain>/pricing` with `live` true | `company`, `change`, `effective` | The pricing page (live fetch) plus an announcement with a date |

## Two-step shape for a signal searched once for the whole list

When the signal is rare, search for the event first and join to the list after. This costs one
`select` call instead of one search per company.

```sql
SELECT SEM_NORM(company, 'merge a subsidiary into its parent') AS company,
       MAX(announced) AS announced, MODE(amount_usd) AS amount_usd,
       COUNT(DISTINCT url) AS sources, MIN(url) AS source
FROM (
  SELECT url, UNNEST(SEM_EXTRACT_ALL(content, 'a funding round announced on the page',
      company := 'company that raised money',
      amount_usd := 'amount raised in USD, number only',
      announced := 'date the round was announced, YYYY-MM-DD'), recursive := true)
  FROM WEB_SEARCH('<industry> startup raises Series A', '<industry> company announces funding round',
    '<industry> seed round announced', 'raises million <industry> platform',
    'venture funding <industry> software', 'site:techcrunch.com <industry> funding',
    published_after := '180d')
)
GROUP BY SEM_NORM(company, 'merge a subsidiary into its parent')
```

Match `company` to the accounts by name and domain yourself, then fetch the `source` with a
`prompt` to pull the verbatim quote for each matched account. Accounts with no match stay blank:
this route proves presence, never absence.

## Rules for every check

- Window by the event date on the page, not by when the page was indexed.
- One source is enough for `yes` when it is the company's own page. A third-party page needs the company named as the actor in the quote.
- Amounts, dates and names always carry `x_quote`.
- A signal that needs a login-walled page (private profiles, gated databases) is not checkable here. Leave it blank and name the `people` provider from `.kstack/config.md` as the route.
