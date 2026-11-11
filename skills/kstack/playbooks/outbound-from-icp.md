# Playbook: outbound from an ICP

Use when the user describes who they sell to and wants a qualified list with first drafts.

Inputs: a description of the product and buyer (or an existing `.kstack/icp.md`); N = number of
accounts to research and draft for (default 10).

1. `k-icp` - write product, ICP, signals, exclusions, do-not-contact and voice.
   Artifact: `.kstack/icp.md`. Skip if the file exists and the user has not asked to change it.
2. `k-find` - build the account list from the ICP.
   Artifact: `.kstack/accounts.csv` (key column `domain`, each column with its `_source`).
3. `k-qualify` - check each ICP signal per account with proof, compute `score` and `score_<criterion>`.
   Artifact: new columns in `.kstack/accounts.csv`.
4. GATE - show the top 20 rows (domain, score, strongest signal with its source URL) and the score
   distribution. Ask: "Keep these top N, change N, or change a criterion and rescore?" Wait.
5. `k-enrich` - add the columns the drafts need for the kept rows only (for example
   `hq_country`, `employee_range`, `recent_news`). Web columns only; no people or emails here.
   Artifact: same CSV.
6. `k-research` - one dossier per kept account. Run as parallel subagents when N > 5.
   Artifact: `.kstack/research/<domain>.md`.
7. `k-write` - opening line and one outreach draft per account, built only on cited signals.
   Artifact: `.kstack/drafts/<domain>.md`. Nothing is sent.
8. `k-verify` - re-check every claim in the drafts and the kept rows against its source.
   Artifact: `.kstack/verify/outbound.md`; failed CSV cells are blanked, failed draft lines are
   listed by line for a `k-write` rewrite.
9. GATE - show the verify counts and the drafts folder. Ask whether to look up contacts for these
   accounts with the `people`/`email` provider in `.kstack/config.md`. If yes, continue with
   `web-first-then-paid.md` from step 4. If the slot is `none`, export the handoff CSV instead.

Done when: N drafts exist, each claim in them has a verdict, and the user has the paths.
