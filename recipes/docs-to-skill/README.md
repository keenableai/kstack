# docs-to-skill

Give it a library name and get a `SKILL.md` built from the library's **official docs**, so your coding agent uses the current API rather than whatever it remembers from training. **Keyless.**

| Step | Uses |
| --- | --- |
| Find the docs site | Search, then the most common host among the top results (or `--site`) |
| Find the right pages | Fetch `<docs-site>/llms.txt`, and a Fetch `prompt` picks the quickstart, core API and pitfalls pages |
| Write the skill | Fetch with a `prompt` on each page returns only Install, Core usage and Gotchas, with exact names and versions |

## Run

```bash
npm install
npm start -- "pydantic"
npm start -- "drizzle orm" --site orm.drizzle.team
```

```text
docs site: docs.pydantic.dev
using https://docs.pydantic.dev/llms.txt
wrote skills/pydantic/SKILL.md (4470 chars from 3 pages)
```

```markdown
---
name: pydantic
description: How to use pydantic correctly, from its official documentation at docs.pydantic.dev. ...
---

# pydantic

Docs index for agents: https://docs.pydantic.dev/llms.txt

## From: Installation [1]

### Install
    pip install pydantic
...
## Sources
[1] Installation (https://docs.pydantic.dev/latest/install/)
```

Copy `skills/<name>/` into `~/.claude/skills/` (or your agent's skills directory). Takes about 5 seconds.
