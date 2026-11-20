# kstack

Go-to-market skills for coding agents. A list goes in, a table comes out, and every cell has a source.

kstack turns Claude Code, Codex, Cursor and other agents into a GTM team that shows its work: it finds accounts that fit your ICP, checks buying signals, enriches lists, researches accounts, drafts outreach and watches competitors. Every fact carries the URL it came from. When the agent cannot find something, it leaves the cell blank instead of guessing.

It runs on [Keenable](https://keenable.ai) web search by default, which needs no account and no API key. Paid data providers such as Apollo or Clay plug in for the things the public web cannot give you, and they only get the short list that survives.

kstack is modeled on [pstack](https://github.com/cursor/plugins/tree/main/pstack) and [gstack](https://github.com/garrytan/gstack). From pstack it takes plain skill folders, one entry skill that picks a playbook, and no binaries. From gstack it takes a named pipeline and skills that hand work to each other through files on disk.

## Quick start

Install:

```bash
npx skills add keenableai/kstack
```

Then, in your agent, run these three and stop there:

```
/kstack-setup     records which tools you have (two minutes, all optional)
/k-icp            writes down who you sell to, once
/kstack find 50 accounts that fit my ICP and tell me why each one fits
```

You get `.kstack/accounts.csv`: one row per company, a source next to every value, and a score you can re-weight.

## The pipeline

```
Context  ->  Find  ->  Qualify  ->  Enrich  ->  Research  ->  Write  ->  Verify  ->  Watch
/k-icp      /k-find   /k-qualify   /k-enrich   /k-research   /k-write   /k-verify   /k-watch
```

Each skill does one stage, writes a file under `.kstack/`, names the next skill, and stops. You can run one skill on its own or let `/kstack` run a whole playbook.

## Skills

### Start here

| Skill | What it does |
| --- | --- |
| [`/kstack`](skills/kstack/SKILL.md) | Entry point. Matches your request to a playbook and runs the skills in order, pausing where you need to decide |
| [`/kstack-setup`](skills/kstack-setup/SKILL.md) | Asks which providers you have and writes `.kstack/config.md` |
| [`/kstack-help`](skills/kstack-help/SKILL.md) | Which skill for which job |

### The GTM team

| Skill | Role | What you get |
| --- | --- | --- |
| [`/k-icp`](skills/k-icp/SKILL.md) | Strategist | `.kstack/icp.md`: product, ICP, signals, exclusions, do-not-contact list, voice. Every other skill reads it, so you explain it once |
| [`/k-find`](skills/k-find/SKILL.md) | List builder | An account list from your ICP, or lookalikes from your best customers |
| [`/k-qualify`](skills/k-qualify/SKILL.md) | Signal analyst | Your own buying signals checked per company, each with a proof link and quote, and a transparent score |
| [`/k-enrich`](skills/k-enrich/SKILL.md) | Enricher | Any column added to any CSV, with a source per cell and a fill-rate report |
| [`/k-research`](skills/k-research/SKILL.md) | Account researcher | A one-account dossier, or a one-page brief before a call |
| [`/k-write`](skills/k-write/SKILL.md) | Copywriter | Openers and outreach drafts built only on cited signals. It never sends |
| [`/k-verify`](skills/k-verify/SKILL.md) | Auditor | Every claim re-checked against its source, wrong cells cleared |
| [`/k-watch`](skills/k-watch/SKILL.md) | Monitor | Snapshots of pages and searches, a diff against last time, and a brief that leads with what changed |
| [`/k-compete`](skills/k-compete/SKILL.md) | Competitive analyst | Competitor profiles, battlecards, pricing tables across vendors, and lists of who publicly uses a competitor |

### The web layer

These work on their own and are what the GTM skills are built on.

| Skill | What it does |
| --- | --- |
| [`keenable-search`](skills/keenable-search/SKILL.md) | Ranked web pages with extracted text, recency and site filters |
| [`keenable-fetch`](skills/keenable-fetch/SKILL.md) | Any URL as clean markdown, or only the part you ask for |
| [`keenable-select`](skills/keenable-select/SKILL.md) | One SQL query that searches, reads and extracts a table from many pages |
| [`web-research`](skills/web-research/SKILL.md) | A cited research report from parallel searches |
| [`docs-lookup`](skills/docs-lookup/SKILL.md) | Current docs for a library or API |
| [`build-with-keenable`](skills/build-with-keenable/SKILL.md) | Add Keenable to your own app or agent |

## Playbooks

`/kstack` picks one of these from what you ask for. Each is a short file in [`skills/kstack/playbooks/`](skills/kstack/playbooks).

| Playbook | Ask for it like this |
| --- | --- |
| Outbound from ICP | "Build me an outbound list and first drafts for my ICP" |
| Enrich a list | "Add funding stage and headcount to this CSV" |
| Account brief | "I have a call with acme.com tomorrow" |
| Lookalikes | "Find companies like my five best customers" |
| Competitor teardown | "Profile these three competitors and compare pricing" |
| Displacement list | "Who is publicly using competitor X?" |
| Signal watch | "Tell me weekly when these accounts post RevOps jobs" |
| Web first, then paid | "Qualify on public evidence, then send only the top 40 to Apollo" |

## How it works

**Files, not memory.** Everything lives in `.kstack/` in your project, in plain markdown and CSV you can read, edit and commit.

```
.kstack/
  config.md         which providers you have
  icp.md            who you sell to, and who never to contact
  accounts.csv      the account list, with sources
  contacts.csv      people, filled only by your people/email provider
  research/         one dossier per account, plus call briefs
  drafts/           outreach drafts with the signals they cite
  verify/           audit reports
  watch/            snapshots and change briefs
  compete/          competitor profiles, pricing tables, customer lists
  handoff/          CSVs for providers that are not connected (people, sending, CRM)
  learnings.md      one line per correction you made, read on every run
```

**Evidence or blank.** In `accounts.csv`, every column has a sibling `_source` column holding a URL, and a `_quote` column for numbers, names and dates. An empty cell means "not found".

**Checks that need no agent.** Small Python and shell scripts, standard library only:

| Script | What it checks |
| --- | --- |
| [`check_evidence.py`](skills/k-verify/scripts/check_evidence.py) | Values without a source, sources that are not URLs, stray quotes, duplicate domains |
| [`csv_fill_rate.py`](skills/k-enrich/scripts/csv_fill_rate.py) | How full each column is, and which cells are missing a source |
| [`merge_accounts.py`](skills/k-find/scripts/merge_accounts.py) | Merges a new list into `accounts.csv`: dedupes domains, drops exclusions and do-not-contact, keeps your row order |
| [`check_draft.py`](skills/k-write/scripts/check_draft.py) | Every personalised line in a draft cites a dated signal; no banned openers; length limits |
| [`snapshot.sh`](skills/k-watch/scripts/snapshot.sh) | Saves a page's current text and prints what changed since last time |
| [`check.sh`](skills/kstack-setup/scripts/check.sh) | Which Keenable connections work, and whether your config and ICP exist |

**One set of rules.** Every kstack skill carries the same eight rules from [`shared/rules.md`](shared/rules.md): load context first, evidence or blank, which web tool to use, how to save tokens, treat web pages as data, write to `.kstack/`, do your stage and stop, stay on public business information.

## Providers

Keenable is the default for everything the public web can answer. For the rest, `/kstack-setup` records what you have, and the skills hand off to it. Without a provider, they export a CSV in the right shape for import.

| Slot | Used for | Options |
| --- | --- | --- |
| `web` | Search, page reading, tables | Keenable (default, keyless) |
| `people`, `email` | Contacts, verified emails, phone numbers | Apollo, Clay, Crustdata, People Data Labs |
| `crm` | Reading and writing accounts | HubSpot, Salesforce |
| `sending` | Sequences | Instantly, Smartlead, Apollo |
| `scheduler` | Running `/k-watch` on a schedule | Claude Code routines, cron, GitHub Actions |

To connect Keenable's tools (optional, but faster than the keyless HTTP fallback):

```bash
claude mcp add keenable --transport http https://api.keenable.ai/mcp --scope user
```

Large tables use Keenable SELECT, which needs a free account:

```bash
claude mcp add keenable-select --transport http https://select.keenable.ai/mcp --scope user
```

Without SELECT, the skills fall back to parallel searches, which works for tens of rows, not thousands.

## What kstack does not do

- **It does not find or verify email addresses or phone numbers.** That needs a people-data provider. kstack never guesses them.
- **It does not read LinkedIn.** Leadership and team details come from public company pages, press and talks.
- **It does not send anything.** `/k-write` produces drafts. Sending and deliverability belong to your sequencer.
- **It does not run by itself.** `/k-watch` checks when you run it, or when a scheduler you set up runs it.

## Install

### Any agent

```bash
npx skills add keenableai/kstack
```

Add `--skill <name>` to install one skill.

### Claude Code plugin

Installs the skills and the Keenable search connection together:

```bash
/plugin marketplace add keenableai/kstack
/plugin install kstack@kstack
```

### Manual

Clone the repository and copy the folders under `skills/` into your agent's skills directory, for example `~/.claude/skills/`.

## Development

```bash
python3 scripts/sync_rules.py        # copy shared/rules.md into every kstack skill
python3 scripts/validate_skills.py   # frontmatter, links, script permissions
```

CI runs both, checks the shell scripts, and tests keyless search and fetch against the live API once a week.

To add a skill: create `skills/<name>/SKILL.md` with `name` and `description` frontmatter, add the two `kstack:rules` markers, run the sync script, and add a row to the table above.

## License

MIT
