# MCP

| Endpoint | Use |
| --- | --- |
| `https://api.keenable.ai/mcp` | Default. Keyless, or `X-API-Key` header |
| `https://api.keenable.ai/mcp-public` | Keyless presets/listings. No OAuth discovery, for clients that choke on it |
| `https://api.keenable.ai/mcp-oauth` | Users sign in to their own Keenable account (Claude connectors) |
| `npx -y @keenable/mcp` | stdio bridge for clients that only run local servers (e.g. Claude Desktop config file). Takes `KEENABLE_API_KEY` env |
| `https://select.keenable.ai/mcp` | SELECT (separate server, account required) |

Tools: `search_web_pages`, `fetch_page_content` (main server); `select`, `generate_html_report`,
`revoke_html_report` (SELECT server).

## Clients

```bash
# Claude Code
claude mcp add keenable --transport http https://api.keenable.ai/mcp --scope user
# optional: --header "X-API-Key: $KEENABLE_API_KEY"

# Any detected local client (Claude Code, Cursor, Windsurf, Codex, OpenCode)
keenable configure-mcp --all
```

Codex `~/.codex/config.toml`. Put `web_search` **above** the table so Codex uses Keenable:

```toml
web_search = "disabled"

[mcp_servers.keenable]
url = "https://api.keenable.ai/mcp"
```

Cursor / VS Code / most JSON clients:

```json
{ "mcpServers": { "keenable": { "url": "https://api.keenable.ai/mcp" } } }
```

Some clients use `serverUrl` (Devin Desktop/Windsurf, Antigravity) or `httpUrl` (Gemini CLI settings)
instead of `url`.

Turn off a client's built-in web search so the agent uses one search consistently. In Claude Code, add
`"permissions": {"deny": ["WebSearch", "WebFetch"]}` to `~/.claude/settings.json`.

## From your own code (remote MCP tool)

OpenAI Responses API:

```python
tools=[{"type": "mcp", "server_label": "keenable",
        "server_url": "https://api.keenable.ai/mcp", "require_approval": "never"}]
```

The Claude Messages API MCP connector takes the same URL as an `mcp_servers` entry.

Full client table: https://docs.keenable.ai/mcp-server.md
