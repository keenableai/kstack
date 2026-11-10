# Provider slots

`.kstack/config.md` has six slots. Each slot names one provider or `none`. A skill uses a provider
only for the job its slot assigns.

One rule covers every paid slot: if the provider's MCP tools or CLI are connected in this agent, use
them. Otherwise export a CSV with the columns below for the user to import, and read the provider's
export back in. Never write code against a provider API from memory, and never ask for a key in chat.

| Slot | Values | Used for | Used by |
|---|---|---|---|
| `web` | keenable | Search, page fetch, tables over live pages. Everything that is public | every skill |
| `people` | apollo, clay, crustdata, pdl, none | Named contacts at an account: name, title, profile URL | `k-enrich` |
| `email` | apollo, clay, crustdata, pdl, none | Work email and phone for a named contact, with the provider's verification status | `k-enrich` |
| `crm` | hubspot, salesforce, none | Read closed-won and existing accounts (seeds, exclusions). Write only by CSV import the user runs | `k-icp`, `k-find` |
| `sending` | instantly, smartlead, apollo, none | Receives approved drafts as an import file. kstack never sends | `k-write` |
| `scheduler` | claude routines, cron, github actions, none | Runs `k-watch` on a schedule | `k-watch` |

## web (keenable)

Always on, keyless. Surfaces in order: MCP tools `search_web_pages`, `fetch_page_content`, `select`;
the `keenable` CLI; keyless HTTP. `select` needs a free account. Without it, tables are built from
parallel searches. Never used for emails, phone numbers or LinkedIn data.

## people and email

Emails, phone numbers and LinkedIn data come only from these slots. With `none`, those columns stay
blank and the short list is the deliverable. Send the short list only (after `k-qualify`), and only
after the user confirms the count.

Request file `.kstack/handoff/people-request.csv`, one row per account and role:

| Column | Content |
|---|---|
| `domain` | Company domain, the join key |
| `company` | Company name |
| `target_role` | One role or title keyword per row, from the ICP |
| `seniority` | Optional: c-level, vp, director, manager, ic |
| `country` | Optional, when the ICP limits geography |
| `score` | From `k-qualify`, so the user can cut the list further |
| `top_signal` | The reason this account is on the list |
| `top_signal_source` | URL for that signal |

Result file `.kstack/contacts.csv` (map the provider's export to these names, drop the rest):

| Column | Content |
|---|---|
| `domain` | Join key back to `accounts.csv` |
| `full_name`, `title` | As the provider returns them |
| `email`, `email_status` | Address and the provider's own status (verified, risky, unknown). Blank if none |
| `phone` | Only if the provider returns it |
| `linkedin_url` | Only if the provider returns it |
| `provider` | Slot value that produced the row |
| `retrieved_at` | Date, YYYY-MM-DD |

A provider row is cited as `provider` plus `retrieved_at` instead of a URL and quote. Do not fill a
missing email from a pattern such as first.last@domain.

## crm

Read: closed-won accounts as lookalike seeds, and all existing customers and open opportunities as
Exclusions in `.kstack/icp.md`. Not connected: ask the user for an export with `domain`, `company`,
`stage`, `owner`, `closed_date`, saved as `.kstack/handoff/crm-export.csv`.

Write: kstack does not write to a CRM. It exports `.kstack/handoff/crm-import.csv` for the user to
import: `domain`, `company`, `score`, `top_signal`, `top_signal_source`, `research_path`, plus
`full_name`, `title`, `email` when `contacts.csv` exists.

## sending

kstack drafts and exports. The user reviews and starts the campaign in the tool. Export
`.kstack/handoff/sending.csv` only after the user approves the drafts:

| Column | Content |
|---|---|
| `email`, `first_name`, `last_name`, `title` | From `contacts.csv` |
| `company`, `domain` | From `accounts.csv` |
| `opening_line` | From `.kstack/drafts/<domain>.md` |
| `subject`, `body` | The approved draft |
| `signal_source` | URL the opening line rests on |

Rows without a provider-supplied email are left out. So is anyone on the do-not-contact list.

## scheduler

| Value | How `k-watch` runs |
|---|---|
| claude routines | A scheduled task in Claude Code that runs the `k-watch` prompt for a named watch |
| cron | A crontab line on the user's machine that starts the agent CLI headless with that prompt |
| github actions | A workflow with a `schedule:` trigger in the user's repo; snapshots are committed or stored as artifacts |
| none | The user runs `/k-watch <name>` by hand |

`k-watch` holds the exact setup for each. Setup only records the choice.
