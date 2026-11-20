# Banned opener and filler patterns

`scripts/check_draft.py` reads the fenced block below: one case-insensitive regular expression per
line, matched against the draft sections only (not the signal table). Add a line when the user
rejects a phrase, and record the correction in `.kstack/learnings.md`.

```patterns
hope (this|you|all|your)\b.{0,40}\b(well|great|good)
came across (your|the)
(was|been) (browsing|looking at|checking out) your
\bI (noticed|saw|see) that\b
\b(love|loved|loving|admire|impressed (by|with)) (what|your|the work)
\bquick question\b
\bjust (checking in|following up|wanted to|reaching out)\b
\b(reaching out|writing to you) (because|to)\b
\btouch(ing)? base\b
\bas (a|an|the) [a-z ]{2,30}, you (know|understand|must)\b
\bcompanies like yours\b
\bpick your brain\b
\b(15|fifteen|30|thirty)[- ]?(min|minute)s?\b
\b(impressive|amazing|incredible|innovative|awesome|game[- ]chang\w+|cutting[- ]edge|world[- ]class)\b
\bhope(fully)? this (helps|resonates)\b
\bI know you('re| are) busy\b
\bsynerg\w+\b
\b(circle|circling) back\b
\byou must be (struggling|dealing|facing)\b
\bcongrat(s|ulations) on (the|your) [a-z ]{2,30}[.!]\s*$
```

## Why these fail

- They could be sent to any company, so they prove no research was done.
- Flattery is not a signal. The dossier records events; praise adds nothing a source states.
- "Congrats on X." followed by an unrelated pitch uses the fact as decoration. Naming the event is
  fine when the next sentence depends on it.
- Claims about the reader's pain ("you must be struggling with") state something no source says.

## What to write instead

State the event as the source states it, with its timing, then say why it matters for the problem
your product removes.

| Banned | Acceptable (signal cited below the draft) |
|---|---|
| "Congrats on the new warehouse!" | "Northwind opened its second cross-dock in Rotterdam in October." |
| "I noticed that you're hiring." | "Your dispatch systems lead posting asks for a rollout across both sites." |
| "Impressive growth lately." | Cut it. No source states it. |
