# Keenable Agent Skills

Official [Agent Skills](https://docs.keenable.ai/agent-skills) for [Keenable](https://keenable.ai): web search, page fetch and SELECT built for AI agents.

> **No API key needed.** Search and fetch work keyless out of the box (1,000 requests/hour per IP). Add a free [API key](https://docs.keenable.ai/api-keys) as `KEENABLE_API_KEY` for 100,000 requests a month with no hourly cap. Nothing else changes.

## Skills

| Skill | What it does |
| --- | --- |
| [`build-with-keenable`](skills/build-with-keenable/SKILL.md) | Add Keenable to an app or agent: Python / TypeScript / Go SDKs, raw HTTP, MCP, built-in tool calling (`TOOLS` + `run_tool_call`), framework integrations, error handling |
| [`keenable-search`](skills/keenable-search/SKILL.md) | Ranked web pages with extracted text: semantic queries, recency and site filters, point-in-time search, citations |
| [`keenable-fetch`](skills/keenable-fetch/SKILL.md) | Any URL as clean markdown, a `prompt` to extract just one part, `live` for fresh pages |
| [`keenable-select`](skills/keenable-select/SKILL.md) | A question becomes a table: one SQL query searches, fetches, extracts and dedupes across many pages |
| [`web-research`](skills/web-research/SKILL.md) | Multi-source research with parallel searches, selective reading, verification and a cited report |
| [`company-research`](skills/company-research/SKILL.md) | Company deep dives, competitor maps and company lists |
| [`lead-generation`](skills/lead-generation/SKILL.md) | ICP to discovery, enrichment and scoring, then a CSV, with a source for every signal |
| [`fact-check`](skills/fact-check/SKILL.md) | Claim-by-claim verdicts with primary sources and evidence quotes |
| [`docs-lookup`](skills/docs-lookup/SKILL.md) | Current, version-correct library and API docs via llms.txt and official domains |

Every skill works with the Keenable MCP tools when they're connected, and falls back to keyless shell scripts (`curl` + `python3`) when they aren't.

## Install

### Any agent (skills CLI)

```bash
npx skills add keenableai/agent-skills
```

### Claude Code (plugin, includes the MCP server)

```bash
/plugin marketplace add keenableai/agent-skills
/plugin install keenable@keenable
```

Or add only the MCP server:

```bash
claude mcp add keenable --transport http https://api.keenable.ai/mcp --scope user
```

### Cursor, Codex, OpenCode, Windsurf

Copy or symlink `skills/*` into your agent's skills directory, and connect the MCP server:

```bash
keenable configure-mcp --all
```

Per-client details are in [MCP server](https://docs.keenable.ai/mcp-server).

### SELECT (optional, free account)

```bash
claude mcp add keenable-select --transport http https://select.keenable.ai/mcp --scope user
```

## Why these skills

- **Keyless first.** No signup wall between your agent and its first answer.
- **Grounded in the real API.** Parameter names, limits and error codes are checked against [docs.keenable.ai](https://docs.keenable.ai), and CI runs the scripts against the live API every week.
- **Token-aware.** Snippet caps, fetch prompts, result-set reuse and subagent delegation keep context small.
- **Errors handled the right way.** Agents branch on stable error `code`s: they wait out 429s, stop on 402, and skip blocked pages instead of retrying them.
- **Citations by default.** Every workflow ends in numbered `[n] Title (url)` sources.

## Development

```bash
python3 scripts/validate_skills.py
skills/keenable-search/scripts/search.sh "test query" 3
skills/keenable-fetch/scripts/fetch.sh https://docs.keenable.ai/llms.txt 2000
```

CI validates frontmatter, links and script permissions, runs shellcheck, and smoke-tests keyless search and fetch.

## Links

[Docs](https://docs.keenable.ai) · [llms.txt](https://docs.keenable.ai/llms.txt) · [API keys](https://docs.keenable.ai/api-keys) · [Errors](https://docs.keenable.ai/errors) · [SDKs](https://github.com/keenableai/keenable-sdk)

## License

MIT
