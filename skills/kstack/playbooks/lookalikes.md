# Playbook: lookalikes

Use when the user has closed-won customers and wants more companies like them.

Inputs: 3 to 20 seed domains (closed-won or best customers); target count (default 50).
With a `crm` provider connected, the seeds may come from its closed-won list instead.

1. Seed traits - for each seed domain collect, with a source per fact: what it sells, who it
   sells to, size band, geography, business model, and the trait that made it a good customer if
   the user knows it. Use `k-enrich` on a small CSV of the seeds.
   Artifact: `.kstack/lists/seeds.csv`.
2. GATE - show the traits the seeds share (and the ones they do not). Ask: "Which of these
   define a lookalike? Any to exclude?" Wait. Record the answer under ICP and Exclusions.
3. `k-icp` - create or update the ICP from the confirmed traits. Add the seed domains and all
   current customers to Exclusions so they are not returned.
   Artifact: `.kstack/icp.md`.
4. `k-find` in lookalike mode - seed domains in, similar companies out, each with the page that
   shows the similarity.
   Artifact: `.kstack/accounts.csv` with a `similar_to` column naming the closest seed.
5. `k-qualify` - score every candidate on the confirmed traits, with proof per criterion.
   Artifact: `score` and `score_<criterion>` columns in `.kstack/accounts.csv`.
6. GATE - show the top 20 with `similar_to`, score and the proof URL. Ask: "Does this look like
   your customers? Keep, tighten a trait, or add seeds?" Wait.
7. `k-verify` - re-check the similarity proof for the kept rows.
   Artifact: `.kstack/verify/lookalikes.md`.

Done when: the user has a scored list where every row says which seed it resembles and why.
To continue to drafts, run `outbound-from-icp.md` from step 5.
