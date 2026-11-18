# The Keenable Cookbook

Recipes, agent skills and copyable code for [Keenable](https://keenable.ai): web search, page fetch and monitors, built for AI agents.

> **Search and Fetch need no API key.** They work keyless out of the box (1,000 requests/hour per IP). Add a free [API key](https://docs.keenable.ai/api-keys) as `KEENABLE_API_KEY` for 100,000 requests a month with no hourly cap, and to use Monitors. Monitors is free for now.

## The products

| Product | What it does | Best for | Key |
| --- | --- | --- | --- |
| **Search** `POST /v1/search` | Ranked web pages with their text already extracted, ready to cite. `pro` or `realtime` mode, recency and site filters, point-in-time search | Grounding answers, research, discovery | Optional |
| **Fetch** `GET /v1/fetch` | Any URL as clean markdown. `prompt` returns only the part you need, and `live` reads the page from its source now | Reading known pages, extraction, tracking pages that change | Optional |
| **Monitors** `/v1/monitors` | A saved search that returns only **what's new** about a topic: by webhook minutes after a page is crawled, on a schedule, or by polling. Scored 1 to 5, one page per story | Alerts, digests, competitor and release tracking | Required |
| **SELECT** (MCP) | A question becomes one SQL query over live search results, and you get a table back | Lists, comparisons, lead lists | Free account |

Which one when? Search finds what has been published. Fetch reads a page you already know. Monitors tells you what gets published next. Most real apps use two or three of them: see [topic-radar](recipes/topic-radar/README.md).

## Ways to use Keenable

### HTTP

```bash
# Search (keyless: /v1/search/public + an app name)
curl -X POST https://api.keenable.ai/v1/search/public \
  -H "X-Keenable-Title: my-app" -H "Content-Type: application/json" \
  -d '{"query": "release notes for the latest Node.js LTS", "max_results": 3}'

# Fetch only what you need from a page
curl -G https://api.keenable.ai/v1/fetch/public -H "X-Keenable-Title: my-app" \
  --data-urlencode "url=https://vercel.com/pricing" \
  --data-urlencode "prompt=List every plan with its monthly price" --data-urlencode "live=true"

# Monitor a topic (API key)
curl -X POST https://api.keenable.ai/v1/monitors \
  -H "X-API-Key: $KEENABLE_API_KEY" -H "Content-Type: application/json" \
  -H "Idempotency-Key: open-weights-llms" \
  -d '{"search": {"query": "new open-weights LLM releases"}, "schedule": {"type": "interval", "value": "1d"}}'
```

### SDKs

```bash
pip install keenable        # Python
npm install keenable        # TypeScript
go get github.com/keenableai/keenable-sdk/go@latest
cargo add keenable          # Rust
```

```python
from keenable import Keenable
client = Keenable()  # keyless unless KEENABLE_API_KEY is set
print(client.search("post-training quantization LLM", max_results=3).to_context())
print(client.fetch("https://vercel.com/pricing", prompt="List every plan with its price").content)
```

### MCP server

```bash
claude mcp add keenable --transport http https://api.keenable.ai/mcp --scope user
```

Works in Claude Code, Cursor, Codex, ChatGPT and any MCP client. Connect with an API key to get the Monitors tools too. Per-client details are in [MCP server](https://docs.keenable.ai/mcp-server).

### Agent skills

Skills teach your coding agent **when** to search, fetch or monitor, and **how** to do it well: query writing, token discipline, error handling and citations.

```bash
npx skills add keenableai/cookbook
```

Claude Code plugin (skills + MCP server):

```bash
/plugin marketplace add keenableai/cookbook
/plugin install keenable@keenable
```

| Skill | What it does |
| --- | --- |
| [`build-with-keenable`](skills/build-with-keenable/SKILL.md) | Add Keenable to an app or agent: Python / TypeScript / Go SDKs, raw HTTP, MCP, built-in tool calling (`TOOLS` + `run_tool_call`), framework integrations, Monitors, error handling |
| [`keenable-search`](skills/keenable-search/SKILL.md) | Ranked web pages with extracted text: semantic queries, recency and site filters, point-in-time search, citations |
| [`keenable-fetch`](skills/keenable-fetch/SKILL.md) | Any URL as clean markdown, a `prompt` to extract just one part, `live` for fresh pages |
| [`keenable-monitor`](skills/keenable-monitor/SKILL.md) | Watch a topic for new pages: reuse before create, idempotent creates, webhooks with signature checks, polling with a cursor, schedules |
| [`keenable-select`](skills/keenable-select/SKILL.md) | A question becomes a table: one SQL query searches, fetches, extracts and dedupes across many pages |
| [`web-research`](skills/web-research/SKILL.md) | Multi-source research with parallel searches, selective reading, verification and a cited report |
| [`company-research`](skills/company-research/SKILL.md) | Company deep dives, competitor maps and company lists |
| [`lead-generation`](skills/lead-generation/SKILL.md) | ICP to discovery, enrichment and scoring, then a CSV, with a source for every signal |
| [`fact-check`](skills/fact-check/SKILL.md) | Claim-by-claim verdicts with primary sources and evidence quotes |
| [`docs-lookup`](skills/docs-lookup/SKILL.md) | Current, version-correct library and API docs via llms.txt and official domains |

Every skill uses the Keenable MCP tools when they're connected, and falls back to small shell scripts (`curl` + `python3`) when they aren't. For Cursor, Codex, OpenCode or Windsurf, copy `skills/*` into your agent's skills directory and run `keenable configure-mcp --all`.

## The recipes

Each folder is a standalone project with its own README, run steps and real output. Python recipes need Python 3.10+ and TypeScript ones Node 18+. None of them need an LLM of your own: Fetch's `prompt` does the reading.

### Search + Fetch (keyless)

| Recipe | Lang | What it does |
| --- | --- | --- |
| [cited-answer](recipes/cited-answer/README.md) | Python | A question becomes a short answer with every line tied to a numbered source: parallel searches, then Fetch with a `prompt` on the best pages |
| [docs-to-skill](recipes/docs-to-skill/README.md) | TypeScript | A library name becomes a `SKILL.md` built from its official docs (via `llms.txt`), so your agent uses the current API |
| [company-brief](recipes/company-brief/README.md) | TypeScript | A domain becomes a cited one-pager: what they sell, pricing, news, funding, people |
| [pricing-tracker](recipes/pricing-tracker/README.md) | Python | Competitor pricing pages, extracted as JSON with `live` fetch, diffed against the last run |

### Monitors (API key)

| Recipe | Lang | What it does |
| --- | --- | --- |
| [news-to-slack](recipes/news-to-slack/README.md) | Python | `monitor.hit` webhooks with signatures verified, deduplicated and filtered by importance, posted to Slack minutes after a page is crawled |
| [daily-digest](recipes/daily-digest/README.md) | TypeScript | A daily markdown digest across your topics, built by polling with a bookmark. No server needed, runs from cron or CI |
| [topic-radar](recipes/topic-radar/README.md) | Python | 30 days of history from Search, plus a monitor for what's next, merged into one timeline |
| [release-watcher](recipes/release-watcher/README.md) | TypeScript | One monitor per library. When a release appears, Fetch pulls the breaking changes and upgrade steps from the changelog |

Want to add a recipe? Copy the shape of an existing one: a `README.md` with real output, a manifest, and `.env.example` if it needs a key. Then open a pull request.

## Why Keenable

- **Keyless first.** No signup wall between your agent and its first answer.
- **Built for agents.** Search returns page text you can cite, not blue links. Fetch's `prompt` returns only the part of the page you need. Monitors scores each page and reports each story once.
- **Grounded in the real API.** Parameter names, limits and error codes are checked against [docs.keenable.ai](https://docs.keenable.ai), and CI runs the scripts and a recipe against the live API every week.
- **Errors handled the right way.** Agents branch on stable error `code`s: they wait out 429s, stop on 402, and skip blocked pages instead of retrying them.
- **Citations by default.** Every workflow ends in numbered `[n] Title (url)` sources.

## Development

```bash
python3 scripts/validate_skills.py
skills/keenable-search/scripts/search.sh "test query" 3
skills/keenable-fetch/scripts/fetch.sh https://docs.keenable.ai/llms.txt 2000
KEENABLE_API_KEY=keen_... skills/keenable-monitor/scripts/monitor.sh list
```

CI validates skill frontmatter, links and script permissions, checks each recipe's layout, runs shellcheck, byte-compiles the Python recipes, type-checks the TypeScript ones, and smoke-tests keyless search, fetch and the `cited-answer` recipe.

## Links

[Docs](https://docs.keenable.ai) · [llms.txt](https://docs.keenable.ai/llms.txt) · [API keys](https://docs.keenable.ai/api-keys) · [Monitors](https://docs.keenable.ai/products/monitors.md) · [Errors](https://docs.keenable.ai/errors) · [SDKs](https://github.com/keenableai/keenable-sdk)
