# Playbook: displacement list

Use when the user wants companies that use competitor X, to offer them a switch.

Inputs: competitor name and domain; target count (default 50); N to research (default 10).

1. `k-compete` (customer proof) - mine public evidence of who uses X: the competitor's case
   studies and logo pages, customers' own engineering blogs and docs, job posts that name X,
   public reviews, integration and partner directories. Reuse the Customers section if
   `.kstack/compete/<name>.md` already has one from the last 90 days.
   Artifact: `.kstack/compete/<name>.md` with one line per customer: company, domain, proof URL,
   quote, proof date.
2. Load into the account list - one row per customer.
   Artifact: `.kstack/accounts.csv` with `uses_competitor`, `uses_competitor_source`,
   `uses_competitor_quote`, `proof_date`. Skip do-not-contact entries and current customers.
3. `k-qualify` - score on ICP fit plus displacement signals: proof age, complaints about X,
   a price change at X, a job post about migrating, contract-renewal hints. Proof per criterion.
   Artifact: `score` and `score_<criterion>` columns.
4. GATE - show the top 20 with the proof quote and its date. State how many rows rest on proof
   older than 18 months. Ask: "Keep the top N? Drop stale proof?" Wait.
5. `k-research` - dossier per kept account, focused on how they use X and what would make them
   switch.
   Artifact: `.kstack/research/<domain>.md`.
6. `k-write` - drafts that lead with the account's own situation. State only facts that are
   public and cited. Never claim knowledge of their contract, spend or satisfaction.
   Artifact: `.kstack/drafts/<domain>.md`. Nothing is sent.
7. `k-verify` - re-check that each kept account still shows evidence of using X, and every
   claim in the drafts.
   Artifact: `.kstack/verify/displacement-<name>.md`.

Done when: every kept row has dated public proof of using X and a verified draft.
Contacts: `web-first-then-paid.md` from step 4.
