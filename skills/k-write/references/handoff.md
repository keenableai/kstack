# Handoff to a sending provider

k-write stops at a file. Sending, scheduling and sequence enrolment are the user's decision and run
through the `sending` provider in `.kstack/config.md` (`instantly`, `smartlead`, `apollo` or `none`).

## What to say

- **`sending: none`** - write `Sending provider: none. Nothing was sent.` in the Handoff section.
  The user copies the draft by hand.
- **`sending: <provider>`** - write in the Handoff section and tell the user:
  "Nothing was sent. After `k-verify` passes and you approve the drafts, I can export
  `.kstack/handoff/sending.csv` for you to import into <provider>, where you review and start the
  campaign."
  Do not call the provider's tools in this skill, even when they are connected. Do not describe
  endpoints, field names or limits of the provider from memory.

## Export CSV

Export only after the user approves the drafts. Write one row per approved draft to
`.kstack/handoff/sending.csv` with Python's `csv` module. This file owns the columns; the kstack-setup
providers reference points here:

| Column | From |
|---|---|
| `domain` | accounts.csv |
| `company` | accounts.csv or dossier title |
| `first_name`, `last_name`, `title` | `.kstack/contacts.csv`: names split from `full_name`, `title` as the `people` provider returned it |
| `email` | `.kstack/contacts.csv`, as the `email` provider returned it. Never constructed from a name pattern |
| `opening_line` | the first sentence of the Email section body |
| `subject` | the draft's `Subject:` line |
| `body` | the Email section body, placeholders left as written |
| `linkedin_note` | the LinkedIn note section |
| `signal_ids` | ids on the `Signals:` line |
| `signal_sources` | source URLs of those signals, separated by a space |
| `signal_dates` | their dates, same order |
| `verified` | `yes` only if `.kstack/verify/` holds a passing report for this draft, else blank |

Leave out rows without a provider-supplied `email` and anyone on Do-not-contact, and tell the user
how many were left out. Map the placeholder `{first_name}` to the provider's own merge-tag syntax
at import time, as that tool documents it.

## Before anything goes out

1. `k-verify` on `.kstack/drafts/<domain>.md` - a signal whose source no longer states it is removed
   and the draft rewritten.
2. Do-not-contact in `.kstack/icp.md` checked again against the final recipient list.
3. A person reads each message. Opt-out wording, sender identity and local rules on unsolicited
   email are the user's responsibility; mention this once, do not write legal text.
