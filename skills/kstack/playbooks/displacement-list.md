# Playbook: displacement list

Use when the user wants companies that use competitor X, to offer them a switch.

Inputs: competitor name and domain; target count (default 50); N to research (default 10).

1. `k-compete` (customer proof) - mine public evidence of who uses X: the competitor's case
   studies and logo pages, customers' own engineering blogs and docs, job posts that name X,
   public reviews, integration and partner directories. Reuse
   `.kstack/compete/<name>-customers.csv` if it is under 90 days old.
   Artifact: `.kstack/compete/<name>-customers.csv` (one row per company: `domain`, `company`,
   `uses_<name>` with its `_date`, `_source` and `_quote`, `evidence_type`) and a Customers
   section in `.kstack/compete/<name>.md`.
2. `k-find` (merge only) - load the customers CSV into the account list with k-find's merge
   script (step 4 of that skill). It drops Exclusions and Do-not-contact, which hold current
   customers, and prints rows without a domain.
   Artifact: `.kstack/accounts.csv` with the `uses_<name>` columns.
3. `k-qualify` - score on ICP fit plus displacement signals: proof age, complaints about X,
   a price change at X, a job post about migrating, contract-renewal hints. Proof per criterion.
   Artifact: `score` and `score_<criterion>` columns.
4. GATE - show the top 20 with the proof quote and its date. State how many rows rest on proof
   tagged `stale` (older than 24 months). Ask: "Keep the top N? Drop stale proof?" Wait.
5. `k-research` - dossier per kept account, focused on how they use X and what would make them
   switch.
   Artifact: `.kstack/research/<domain>.md`.
6. `k-write` - drafts that lead with the account's own situation. State only facts that are
   public and cited. Never claim knowledge of their contract, spend or satisfaction.
   Artifact: `.kstack/drafts/<domain>.md`. Nothing is sent.
7. `k-verify` - re-check that each kept account still shows evidence of using X, and every
   claim in the drafts.
   Artifact: `.kstack/verify/displacement-<name>.md`; failed CSV cells are blanked, failed draft
   lines are listed for a `k-write` rewrite.

Done when: every kept row has dated public proof of using X and a verified draft.
Contacts: `web-first-then-paid.md` from step 4.
