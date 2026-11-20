# Playbook: signal watch

Use when the user wants to be told when something changes: target accounts, a competitor's
pricing or launches, a topic.

Inputs: what to watch (accounts from `.kstack/accounts.csv`, competitor files in
`.kstack/compete/`, or URLs and queries from the user); how often (default weekly); a name for
the watch.

1. `k-watch` (watchlist) - turn the request into concrete items, each one a URL to snapshot or a
   search query with a recency window. Cap the first version at 25 items. Say what counts as a
   material change for each item (new price, new exec, funding, launch, job post naming a tool).
   Artifact: `.kstack/watch/<name>/watch.md`.
2. GATE - show the watchlist and the change definitions. Ask: "Is this what you want watched, and
   how often?" (recommended: weekly). Wait.
3. `k-watch` (baseline) - take the first snapshot of every item. No diff yet.
   Artifact: `.kstack/watch/<name>/snapshots/<id>/<timestamp>.md` per item.
4. `k-watch` (dry run) - run once more to prove the diff works. Expected result: a brief saying
   `No material changes.`, with the count of items checked.
   Artifact: `.kstack/watch/<name>/briefs/<YYYY-MM-DD>.md`.
5. Schedule - read the `scheduler` slot in `.kstack/config.md`. `k-watch` explains how to
   register the run for that scheduler (claude routines, cron, github actions). Slot is `none`:
   give the one command the user runs by hand and stop. Do not create a schedule the user has
   not confirmed.
6. On each later run, `k-watch` diffs against the last snapshot and writes a brief. Material
   changes only; unchanged items are one line in total.
   Artifact: `.kstack/watch/<name>/briefs/<YYYY-MM-DD>.md`.
7. When a change hits a tracked account, name the follow-up without running it: `k-research` to
   refresh the dossier, `k-qualify` to rescore, `k-compete` to update a battlecard.

Done when: a baseline exists, the dry run reported cleanly, and the user knows how the next run
starts. Every change in a brief carries the URL and the before/after quote.
