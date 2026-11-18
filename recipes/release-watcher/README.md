# release-watcher

Get told when a library ships a release, with the breaking changes and upgrade steps already pulled out. **The monitor needs `KEENABLE_API_KEY`; `--check` is keyless.**

| Uses | How |
| --- | --- |
| Monitors | One per library, watching `"new release or version announcement of <name>"` |
| Fetch with `live` + `prompt` | When there are new hits, reads the changelog in `libraries.json` and keeps only the latest stable release: breaking changes, upgrade steps, highlights |

## Run

```bash
npm install
npm start -- --check                  # keyless: latest release notes for every library, now
KEENABLE_API_KEY=keen_... npm start   # monitors: only libraries with news since the last run
```

```markdown
# Releases, 2026-11-18

## Next.js

**v16.4.6**
Breaking changes:
- none
Upgrade steps:
- none
Highlights:
- Automatically compress route handler responses if not already compressed
- Turbopack GC fixes for dev

Source: https://github.com/vercel/next.js/releases

## PostgreSQL

**18.7 (November 12, 2026)**
...
```

Add libraries to `libraries.json`, pointing `changelog` at the releases page or changelog. Run it daily. In monitor mode a library costs one fetch, and only when there's news.
