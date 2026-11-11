# Playbook: enrich a list

Use when the user brings a CSV (or pasted table) and wants columns added.

Inputs: path to the CSV; the columns wanted, in the user's words.

1. Inspect the file - read the header and the first 5 rows, count rows, find the key column
   (`domain`, or a website/URL column to normalise into `domain`; company name only as a last
   resort). Do not modify the user's file. `k-enrich` imports it into `.kstack/accounts.csv`
   (step 1 of that skill) and works there.
2. GATE - restate each requested column as a definition plus a format ("`employee_range`:
   headcount band as stated on the company's own site or a recent profile, text"). Show the row
   count and which requested columns need the `people`/`email` provider. Ask: "Are these the
   columns, and should I run a 5-row pilot first?" (recommended: yes when rows > 25). Wait.
3. `k-enrich` (pilot) - run the first 5 rows. Show the result with fill rate per column.
   Artifact: `.kstack/accounts.csv`, 5 rows filled.
4. GATE - ask: "Definitions right? Run the remaining rows?" Fix definitions first if not. Wait.
5. `k-enrich` (full) - all rows. Every column `x` gets `x_source`, plus `x_quote` for numbers,
   names and dates. Unknown stays blank.
   Artifact: `.kstack/accounts.csv`.
6. `k-verify` - sample 20 rows (all rows if fewer than 20) and re-check each filled cell.
   Artifact: `.kstack/verify/accounts.md`; cells that fail are blanked.
7. People or email columns requested - follow `web-first-then-paid.md` from step 4. They land in
   `.kstack/contacts.csv`, never filled from the web or by pattern-guessing.

Done when: the user has the enriched CSV path, the fill rate per column, and the verify verdicts.
If the user wants scoring next, run `k-qualify` on `.kstack/accounts.csv` (needs `.kstack/icp.md`).
