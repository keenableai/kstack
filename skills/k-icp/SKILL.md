---
name: k-icp
description: Define who the user sells to and write it to .kstack/icp.md as product, ICP criteria, buying signals, exclusions, do-not-contact list and voice. Builds it from an interview, from the user's own website, or from a list of existing customers, and only keeps criteria that can be filtered on or read off a public page. Use when the user says "define my ICP", "who should we target", "ideal customer profile", "set up targeting", "positioning", "add an exclusion", "do not contact", or when another kstack skill needs an ICP and none exists. (kstack)
---

# k-icp - strategist, context stage

Turn what the user knows about their buyers into `.kstack/icp.md`, the file every later kstack skill reads. Keep only criteria a search or a page read can test.

<!-- kstack:rules:start -->
<!-- kstack:rules:end -->

## Steps

1. **Check for an existing file.** If `.kstack/icp.md` exists, show it, ask what changed, and edit those sections in place. Do not start over unless the user says so.

2. **Pick the input route.** Use every route the user can supply; skip the rest.

   | The user gives | Do |
   |---|---|
   | Their site URL | `fetch_page_content` on the homepage, then `/pricing` and `/customers` (or `/case-studies`), each with a `prompt` such as `What the product does, who it is sold to, named customers and their industries, pricing model. Quote the sentences.` Use `live: true` for pricing. Keep the URL and quote for each fact. |
   | A customer list (names, domains or a CSV) | Take up to 15. With `select` connected, run the query below; otherwise fetch each homepage with the prompt `Industry, headquarters country, employee count if stated, what they sell and to whom`. Then tabulate what at least two thirds of them share. Those shared traits are the draft ICP. |
   | Neither | Interview (step 3). |

   ```sql
   SELECT url, SEM_EXTRACT(content, 'the company that owns this site',
            industry := 'industry the company operates in',
            hq_country := 'headquarters country',
            employees := 'number of employees, number only',
            sells_to := 'type of customer the company sells to',
            evidence := 'per_field') AS c
   FROM WEB_FETCH('https://<customer-1>', 'https://<customer-2>', 'https://<customer-3>')
   ```

3. **Interview for the gaps.** Ask only what the pages did not answer, at most five questions in one message:
   - What do you sell, in one sentence, and what does a buyer stop doing once they have it?
   - Name three customers you would clone. What do they have in common?
   - Which industries, countries and company sizes or funding stages buy? Which never do?
   - What is visibly true of a company just before it buys (hiring, a tool they use, a launch, a funding round)?
   - Who must never be contacted (customers, competitors, partners, open deals, legal holds)?

   If the user answers only three, carry on with those and mark the rest `unknown`.

4. **Make every criterion testable.** Each line in ICP and Signals must be one of:
   - **filterable**: a value with a closed set or a range (industry, country, employee band, funding stage, business model);
   - **extractable**: a yes/no or a value that a public page states (careers page, pricing page, docs, changelog, press, job posts).

   Rewrite or drop anything else. Do not write a vague criterion into the file.

   | Rejected | Rewritten |
   |---|---|
   | "innovative, fast-growing companies" | "raised a round in the last 12 months" (extractable, press) or "headcount 50-500" (filterable) |
   | "cares about data quality" | "has an open job post that names data quality or data governance" |
   | "mid-market" | "200-2000 employees" |
   | "tech-forward logistics firms" | "freight or haulage operator with a public API or developer docs page" |
   | "good culture fit" | drop |

   For each signal write three things: the signal, where it shows up (page type or search phrasing), and what counts as a hit.

5. **Collect exclusions and do-not-contact as domains.** One bare domain per bullet (`acme.com`), optional reason after ` - `. Exclusions are companies or categories to leave out of lists (competitors, existing customers, agencies). Do-not-contact is absolute and applies to every later stage. If the user has a CRM in `.kstack/config.md` and its tools are connected, offer to pull current customers and open deals into these lists; otherwise ask for a CSV export with a `domain` column.

6. **Confirm, then write.** Show the full draft. Mark every `unknown`. After the user confirms or edits, write `.kstack/icp.md` using the template. Facts read from the site carry their URL in parentheses.

7. **Stop.** Do not build a list or search for accounts in this skill.

## Output

`.kstack/icp.md`, exactly these headings (other skills parse them):

```markdown
# ICP
Updated: <YYYY-MM-DD>

## Product
- What it is: <one sentence> (<source URL>)
- Problem it removes: <one sentence>
- Proof: <named customer or number, with URL; blank if none>

## ICP
One line: <industry> companies in <geography> with <size/stage> that <defining trait>.
- Industry: <closed list> [filterable]
- Geography: <countries or regions> [filterable]
- Size/stage: <employee band and/or funding stage> [filterable]
- Must have: <trait a public page states> [extractable: <page type>]
- Buyer: <job titles that own the problem>

## Signals
| Signal | Where it shows | Counts as a hit | Weight |
|---|---|---|---|
| <name> | <page type or search phrasing> | <observable condition> | <1-3> |

## Exclusions
- <domain> - <reason>
- Category: <testable description of a company type to leave out>

## Do-not-contact
- <domain> - <reason>

## Voice
- Tone: <three adjectives>
- Always: <phrases or claims to use>
- Never: <words, claims, competitors not to name>
- Sample line the user approved: "<sentence>"
```

Then reply with the path, the one-line ICP, the number of signals, and any section left `unknown`.

## Next

`/k-find` turns this ICP into `.kstack/accounts.csv`. If providers are not configured yet, `/kstack-setup` first.
