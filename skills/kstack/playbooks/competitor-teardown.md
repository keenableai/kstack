# Playbook: competitor teardown

Use when the user wants to understand one or more competitors: profile, pricing, positioning,
battlecard.

Inputs: competitor name(s) or domain(s), at most 5 per run; the user's own product (from
`.kstack/icp.md`, or one sentence from the user).

1. Scope - confirm each competitor's domain and which product line is in scope. If
   `.kstack/icp.md` is missing, ask for one sentence on the user's product and buyer. Do not run
   the full `k-icp` for this.
2. `k-compete` (profile) - positioning, target buyer, product lines, recent launches (last 6
   months), funding and headcount if published. Every fact with URL and quote.
   Artifact: `.kstack/compete/<name>.md`.
3. `k-compete` (pricing and packaging) - plans, list prices, limits, what is gated behind "contact
   sales". Fetch pricing pages with `live: true`. Blank beats an estimate.
   Artifact: a Pricing section in `.kstack/compete/<name>.md`; with several competitors also
   `.kstack/compete/pricing-<category>.md`.
4. `k-compete` (customer proof) - named customers from case studies, logo walls and public
   reviews, with the page that names them.
   Artifact: `.kstack/compete/<name>-customers.csv` and a Customers section in
   `.kstack/compete/<name>.md`.
5. `k-verify` - re-check every price, date and customer name against its source.
   Artifact: `.kstack/verify/compete-<name>.md`; failed lines are listed, and step 6 uses only
   Supported facts.
6. `k-compete` (battlecard) - where they win, where the user wins, objections with answers, each
   line tied to a verified fact from steps 2 to 4. No claim without a source.
   Artifact: a Battlecard section in `.kstack/compete/<name>.md`.
7. GATE - show the battlecard and the pricing table. Ask: "Watch this competitor for pricing and
   launch changes?" If yes, continue with `signal-watch.md`.

Done when: one verified file per competitor exists. For a prospect list of the competitor's
customers, run `displacement-list.md`, which reuses step 4.
