# daily-digest

A markdown digest of what's new on your topics, built from Keenable Monitors by polling. No server needed. **Needs `KEENABLE_API_KEY`.**

| Uses | How |
| --- | --- |
| Monitors (polling) | For each topic in `topics.json`: find or create a monitor, then read its hits newest first and stop at the last hit already reported |
| `min_importance` | Per topic: `4` keeps only pages a reader wouldn't want to miss, `3` keeps everything a monitor accepts |

Every page appears in exactly one digest. Bookmarks are kept in `digest-state.json`.

## Run

```bash
npm install
export KEENABLE_API_KEY=keen_...
npm start                                   # topics.json -> digest-YYYY-MM-DD.md
npm start -- --topics my-topics.json --out today.md
DIGEST_WEBHOOK_URL=https://hooks.slack.com/services/... npm start   # also post it
```

Example output (illustrative):

```markdown
# Digest for 2026-11-18

7 new page(s) across 3 topic(s).

## new open-weights LLM releases

- ★★★★★ [Example Labs releases a 70B open-weights model](https://example.com/news/example-70b) _(+4 similar)_
  Example Labs released weights for a 70B model under Apache 2.0, with ...

## AI regulation news in the EU and US

_Nothing new._
```

The first run creates the monitors, and they start empty. Expect pages from the next day's run.

## Schedule it

```yaml
# .github/workflows/digest.yml
on: { schedule: [{ cron: "0 7 * * *" }] }
jobs:
  digest:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - run: cd recipes/daily-digest && npm install && npm start
        env:
          KEENABLE_API_KEY: ${{ secrets.KEENABLE_API_KEY }}
          DIGEST_WEBHOOK_URL: ${{ secrets.DIGEST_WEBHOOK_URL }}
```

Keep `digest-state.json` between runs (cache or commit it). Otherwise each run starts again from the newest hit.
