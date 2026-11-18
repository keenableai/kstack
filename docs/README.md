# Docs drafts for docs.keenable.ai

Copy these into the docs repository.

## `agent-skills.mdx`

New page. Suggested location: the **Connect** group, after **CLI**. Add it to the navigation in `docs.json`:

```json
{ "group": "Connect", "pages": ["mcp-server", "sdks", "cli", "agent-skills"] }
```

## `llms.txt` line

Add this under `## Connect`:

```
- [Agent Skills](https://docs.keenable.ai/agent-skills.md): Official skills for Claude Code, Cursor, Codex and other agents: search, fetch, monitors, SELECT, plus research, company research, lead generation, fact-check and docs-lookup workflows. Install with `npx skills add keenableai/cookbook`.
```

## Quickstart (optional)

In the "Set it up yourself" tabs on the quickstart, consider adding a **Skills** tab with this command:

```bash
npx skills add keenableai/cookbook
```
