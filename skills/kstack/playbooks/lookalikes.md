# Playbook: lookalikes

Use when the user has closed-won customers and wants more companies like them.

Inputs: 3 to 10 seed domains (closed-won or best customers); target count (default 50).
With a `crm` provider connected, the seeds may come from its closed-won list instead.

1. `k-find` (lookalike mode, traits only) - read each seed's own pages and write the traits at
   least two thirds of them share, each with its source (steps 1-2 of k-find's
   `references/lookalikes.md`). Do not search for candidates yet.
   Artifact: none yet; the traits are shown in chat.
2. GATE - show the traits the seeds share (and the ones they do not). Ask: "Which of these
   define a lookalike? Any to exclude?" Wait. Record the answer under ICP and Exclusions.
3. `k-icp` - create or update the ICP from the confirmed traits. Add the seed domains and all
   current customers to Exclusions so they are not returned.
   Artifact: `.kstack/icp.md`.
4. `k-find` in lookalike mode - search for the confirmed traits, similar companies out, each with
   the page that shows the similarity.
   Artifact: `.kstack/accounts.csv` with `fit_reason`, `fit_reason_source` and
   `found_via` (`lookalike:<seed>` or `lookalike:traits`).
5. `k-qualify` - score every candidate on the confirmed traits, with proof per criterion.
   Artifact: `score` and `score_<criterion>` columns in `.kstack/accounts.csv`.
6. GATE - show the top 20 with `found_via`, `fit_reason`, score and the proof URL. Ask: "Does
   this look like your customers? Keep, tighten a trait, or add seeds?" Wait.
7. `k-verify` - re-check the similarity proof for the kept rows.
   Artifact: `.kstack/verify/lookalikes.md`; cells that fail are blanked.

Done when: the user has a scored list where every row says which seed or trait it matches and why.
To continue to drafts, run `outbound-from-icp.md` from step 5.
