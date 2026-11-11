# Playbook: account brief

Use when the user names one company and wants to know it, most often before a call.

Inputs: company name or domain; optionally who the meeting is with and what it is about.

1. Resolve the account - confirm the domain. If the name is ambiguous (several companies share
   it), show the candidates with their domains and ask which one. Otherwise do not ask anything.
2. `k-research` - one dossier: what they do, size and stage, recent events (last 90 days), stack
   and tooling hints, signals from `.kstack/icp.md` if it exists, open questions to ask on the
   call. Use meeting-prep mode when the user mentioned a call.
   Artifact: `.kstack/research/<domain>.md`.
3. `k-compete` - only if the dossier shows the account uses or evaluates a competitor. Pull that
   competitor's battlecard, or write it if `.kstack/compete/<name>.md` does not exist.
   Artifact: `.kstack/compete/<name>.md`.
4. `k-verify` - re-check every dated fact, number and named person in the dossier.
   Artifact: `.kstack/verify/research-<domain>.md`; failed claims are listed by line and struck
   from the dossier only when the user says so.
5. Print the brief in chat: five lines at most on who they are, three recent facts with URLs,
   three questions to ask, one risk. Give the dossier path for the rest.
6. GATE - ask: "Want an opening line or follow-up draft from this?" If yes, `k-write`.
   Artifact: `.kstack/drafts/<domain>.md`. Nothing is sent.

Done when: the dossier is verified and the short brief is on screen. No list building, no
scoring, no provider lookups in this playbook.
