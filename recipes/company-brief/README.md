# company-brief

Give it a domain and get a one-page, cited brief: what the company sells, its pricing, recent news, funding and people. **Keyless.**

| Section | Uses |
| --- | --- |
| What they do, Pricing | Fetch the company's own `/` and `/pricing` with `live=true` and a `prompt` |
| News, Funding, People | Three searches in parallel, each with `published_after` and `-site:<domain>` so the coverage comes from other sites. Reposts of the same story are collapsed |

## Run

```bash
npm install
npm start -- linear.app
npm start -- vercel.com --days 90 > vercel.md
```

```markdown
# Company brief: linear.app

## What they do
- What it sells: A product tool for planning and building products ...
[1]

## Pricing
- Free: $0 (2 teams, 250 issues)
- Basic: price not listed (5 teams, Unlimited issues)
...
## Recent news
- 2026-08-28: **Linear Completes $99 Million Tender At $2.5 Billion Valuation As ARR Tops $100 Million ...** [4]
- 2026-11-05: **Introducing Mobile Diffs in Linear**. approvals and comments show up in the home screen ... [7]

## People
- 2026-10-01: **Linear CEO History: Karri Saarinen Since 2019**. ... [12]

## Sources
[1] Linear – The system for product development (https://linear.app/)
...
```

Takes about 3 seconds. To turn it into a tracker, wrap it with [topic-radar](../topic-radar/README.md) or a monitor on `"news about <company>"`.
