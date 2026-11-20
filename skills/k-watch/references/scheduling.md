# Scheduling a watch

kstack has no server, daemon or background process. A watch runs when something starts it. Pick one of
the three options below; the choice is stored as `scheduler` in `.kstack/config.md`.

Two kinds of scheduled job are possible:

- **Full run**: an agent runs the `k-watch` skill, so snapshots, diffs, the materiality judgement and
  the brief are all produced unattended. Needs a headless agent and its credentials on the machine.
- **Snapshot only**: a plain script calls `snapshot.sh` for each `page` item. No agent, no model cost,
  no judgement. Snapshots pile up on disk and the brief is written the next time someone runs
  `k-watch` interactively. `query` items are not covered by this mode.

`.kstack/` must persist between runs: the diff needs the previous snapshot. A fresh container or a
fresh checkout with `.kstack/` in `.gitignore` starts from a baseline every time and reports nothing.

## 1. Claude Code routines (`scheduler: claude routines`)

A routine is a scheduled Claude Code session. Create one from Claude Code (ask "schedule this weekly",
or use the scheduled tasks UI on claude.ai/code) with:

- Schedule: for example Mondays 07:10 in the user's time zone.
- Prompt: `Run the k-watch skill on watchlist competitors. Reply with the brief. If the first line is "No material changes." reply with that line only.`
- Environment: the repo that holds `.kstack/watch/`, with the Keenable MCP server connected or outbound
  access to `api.keenable.ai`.

Check: a routine that starts a fresh cloud session each time only sees files that are in the repo. Either
commit `.kstack/watch/` (and have the routine commit new snapshots), or bind the routine to one
persistent session. Confirm with the user which one they have before promising week-over-week diffs.
Feature names and menus change; if what the user sees differs, follow the product, not this file.

## 2. cron with a headless agent run (`scheduler: cron`)

Full run, weekly, from the project directory. `claude -p` runs one prompt without a UI and exits:

```cron
10 7 * * 1  cd /path/to/project && claude -p "Run the k-watch skill on watchlist competitors and write the brief." --permission-mode acceptEdits >> .kstack/watch/competitors/cron.log 2>&1
```

- The agent must be logged in for the cron user, and the kstack skills and the Keenable MCP server (or
  the keyless HTTP fallback) must be available to it.
- A headless run cannot answer permission prompts. Allow file edits under `.kstack/` and the Keenable
  tools in the project settings first, and test the exact command by hand once.
- Other agents: use their own non-interactive mode with the same prompt.

Snapshot only, no agent:

```cron
10 7 * * 1  cd /path/to/project && ./skills/k-watch/scripts/snapshot.sh https://acme.example/pricing .kstack/watch/competitors/snapshots acme-pricing >> .kstack/watch/competitors/cron.log 2>&1
```

One line per `page` item, or a small loop over a text file of `id url` pairs. Adjust the script path to
where the skill is installed (for example `~/.claude/skills/k-watch/scripts/snapshot.sh`).

## 3. GitHub Actions (`scheduler: github actions`)

Snapshot only, with the snapshots committed so the next run can diff. Requires `.kstack/watch/` to be
tracked in git (it holds public web pages, not prospect data; keep the rest of `.kstack/` ignored), and
a private repo if the watchlist itself is sensitive.

```yaml
name: k-watch snapshots
on:
  schedule:
    - cron: "10 7 * * 1"   # Mondays 07:10 UTC
  workflow_dispatch:
permissions:
  contents: write
jobs:
  snapshot:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - name: Snapshot pages
        env:
          KEENABLE_API_KEY: ${{ secrets.KEENABLE_API_KEY }}   # optional; keyless works without it
        run: |
          S=.kstack/watch/competitors/snapshots
          ./skills/k-watch/scripts/snapshot.sh https://acme.example/pricing "$S" acme-pricing | tee -a "$RUNNER_TEMP/out.txt"
          ./skills/k-watch/scripts/snapshot.sh https://acme.example/changelog "$S" acme-changelog | tee -a "$RUNNER_TEMP/out.txt"
          cat "$RUNNER_TEMP/out.txt" >> "$GITHUB_STEP_SUMMARY"
      - name: Commit snapshots
        run: |
          git config user.name "k-watch"
          git config user.email "k-watch@users.noreply.github.com"
          git add .kstack/watch
          git diff --cached --quiet || git commit -m "k-watch snapshots"
          git push
```

The job summary shows `STATUS: changed` blocks with the diffs. For a full run in Actions, add a step
that starts a headless agent with the prompt from option 2 and an agent API key stored as a repository
secret; that step has a model cost per run.

Shared runners use shared IP addresses, so the keyless limit (1,000 requests per hour per IP) may
already be used up by others. Set `KEENABLE_API_KEY` as a secret if runs fail with HTTP 429.

## Limits to tell the user

- A missed run is silent. `snapshots/<id>/checks.log` has one line per check; a gap there means the
  scheduler did not fire.
- Pages behind a login, or that render only with JavaScript, may not snapshot. The script exits 1 and
  logs `fetch-failed`; the brief lists them under "Could not check".
- Snapshot-only mode detects that text changed. It does not decide whether the change matters.
