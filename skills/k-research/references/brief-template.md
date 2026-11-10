# Meeting brief template

Save as `.kstack/research/<domain>-brief.md`. One page: under 350 words, no new facts. Every line
points back to a line in `.kstack/research/<domain>.md`; if the dossier does not support it, it does
not go in the brief.

```markdown
# Brief: <Company> (<domain>)
Meeting: <YYYY-MM-DD>, <purpose in a few words> | Prepared: <YYYY-MM-DD>
Dossier: .kstack/research/<domain>.md

## In one line
<what they do and the single most relevant recent event, with its date> (<url>)

## Who is in the room
- <name>, <title> (as of <date>, <url>)
- <name the user gave>: title not found on public pages

## Three talking points
1. <point> - because <dated fact> (S<n>, <url>)
2. <point> - because <dated fact> (S<n>, <url>)
3. <point> - because <dated fact> (<url>)

## Three questions to ask
1. <question> (closes open question: <which>)
2. <question>
3. <question>

## Watch out for
- <conflict, stale number or unknown that could embarrass the user> (<url>)
```

## Rules

- **Talking points.** Each one links a fact about them to something in `Product` or `Signals` of
  `.kstack/icp.md`. Order by recency of the fact. A point with no dated fact behind it is cut, even
  if that leaves two. Say "only two supported talking points" in the report.
- **Questions.** Take them from the dossier's Open questions first: things the web did not answer
  and the person in the room can. Never ask something the dossier already answers.
- **Who is in the room.** Use the names the user gave. Add a title only when a company page, press
  release or bylined company post states it. Do not add profile links, contact details or anything
  about a person outside their job.
- **Stale dossier.** If the dossier is older than 14 days, refresh News, Hiring and Why now before
  writing the brief, and put the refresh date on the `Prepared` line.
- **No scripts.** The brief holds points and questions, not sentences to say. Wording is `k-write`'s job.
