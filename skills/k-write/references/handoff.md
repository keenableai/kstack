# Handoff to a sending provider

k-write stops at a file. Sending, scheduling and sequence enrolment are the user's decision and run
through the `sending` provider in `.kstack/config.md` (`instantly`, `smartlead`, `apollo` or `none`).

## What to say

- **`sending: none`** - write `Sending provider: none. Nothing was sent.` in the Handoff section.
  The user copies the draft by hand.
- **`sending: <provider>`** - write in the Handoff section and tell the user:
  "Nothing was sent. If <provider>'s MCP tools or CLI are connected, you can ask me to load this
  draft there as an unsent draft or a paused campaign step, after `k-verify` has passed. Otherwise
  import the CSV at `.kstack/drafts/handoff.csv`."
  Do not call the provider's tools in this skill. Do not describe endpoints, field names or limits
  of the provider from memory; read them from the connected tool's own description when the user
  asks for the load.

## Export CSV

Offer it when the user wants to import by hand. Append one row per drafted account to
`.kstack/drafts/handoff.csv` with Python's `csv` module:

| Column | From |
|---|---|
| `domain` | accounts.csv |
| `company` | accounts.csv or dossier title |
| `first_name`, `last_name`, `title` | `people` provider columns in accounts.csv; blank if absent |
| `email` | `email` provider column in accounts.csv; blank if absent. Never constructed from a name pattern |
| `subject` | the draft's `Subject:` line |
| `body` | the Email section body, placeholders left as written |
| `linkedin_note` | the LinkedIn note section |
| `signal_ids` | ids on the `Signals:` line |
| `signal_sources` | source URLs of those signals, separated by a space |
| `signal_dates` | their dates, same order |
| `verified` | `yes` only if `.kstack/verify/` holds a passing report for this draft, else blank |

Rows with a blank `email` stay in the file; the user's `email` provider fills them. Map the
placeholder `{first_name}` to the provider's own merge-tag syntax at import time, as that tool
documents it.

## Before anything goes out

1. `k-verify` on `.kstack/drafts/<domain>.md` - a signal whose source no longer states it is removed
   and the draft rewritten.
2. Do-not-contact in `.kstack/icp.md` checked again against the final recipient list.
3. A person reads each message. Opt-out wording, sender identity and local rules on unsolicited
   email are the user's responsibility; mention this once, do not write legal text.
