# Playbook: web first, then paid

Use when the user has a paid people/email provider and wants to spend it only on accounts that
qualify. Public evidence filters the list; the provider gets the short list.

Inputs: an account list (`.kstack/accounts.csv`; `k-enrich` step 1 imports a user CSV there); the roles to find (for example
"VP Engineering, Head of Platform"); a cap on accounts sent to the provider (default 25).

1. `k-qualify` - score every account on public evidence only. Skip if `score` is already there
   and less than 30 days old.
   Artifact: `score` and `score_<criterion>` columns with proof.
2. `k-verify` - re-check the proof behind the rows above the cut line, so no paid lookup is spent
   on a wrong signal.
   Artifact: `.kstack/verify/shortlist.md`.
3. Pick the short list - rows above the cut, capped, minus Exclusions and Do-not-contact. Show
   them in chat with `domain`, `company`, `score` and the strongest signal with its source.
   Artifact: none yet; the rows stay in `.kstack/accounts.csv`.
4. GATE - read the `people` and `email` slots in `.kstack/config.md`. Show: the provider name, the
   number of accounts, the roles, and that this step may use paid credits. Ask: "Send these N
   accounts to <provider>?" Wait. This gate is never skipped.
5. `k-enrich` (provider handoff) - if the provider's MCP tools or CLI are connected, use them for
   the short list only. Otherwise export `.kstack/handoff/people-request.csv` with the columns in
   the kstack-setup providers reference and tell the user to import it, then bring the result back.
   Slot is `none`: export the same file as the deliverable and stop.
   Artifact: `.kstack/contacts.csv`, columns as in the kstack-setup providers reference. Every
   value comes from the provider. Nothing is guessed.
6. `k-write` - drafts per contact, built on the account's verified signals.
   Artifact: `.kstack/drafts/<domain>.md`. Nothing is sent.
7. GATE - `sending` slot set: ask before `k-write` exports `.kstack/handoff/sending.csv` for that
   tool (its `references/handoff.md`). kstack exports a file. It does not start a campaign.

Done when: the user knows how many accounts were screened on the web, how many reached the
provider, and where the contacts and drafts are.
