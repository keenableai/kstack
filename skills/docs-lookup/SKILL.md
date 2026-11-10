---
name: docs-lookup
description: Get current, version-correct documentation for any library, framework, API or CLI from the live web with Keenable, including llms.txt indexes, official reference pages, changelogs and migration guides. Use when writing or debugging code against a third-party package, when an API may have changed since the model's training cutoff, when you hit an unfamiliar error message, or when the user asks "how do I do X with library Y" or "what changed in version Z".
---

# Docs Lookup

Training data goes stale. Before you write code against an API you are unsure about, check the current official docs. It takes about two calls.

## Steps

1. **Pin the version.** Read the project's lockfile or manifest (`package.json`, `requirements.txt`/`pyproject.toml`, `go.mod`, `Cargo.toml`). Note the exact version in use.

2. **Try the llms.txt index first.** Many docs sites publish one:
   ```
   fetch_page_content { "url": "https://<docs-domain>/llms.txt", "max_chars": 20000 }
   ```
   It lists every page with a one-line summary. Pick the page you need and fetch it (append `.md` where the site supports it, which gives cleaner markdown).

3. **Otherwise search the official domain:**
   ```
   search_web_pages { "query": "<library> <feature> API reference", "site": "<official docs domain>", "max_results": 5 }
   ```
   Don't know the domain? Search `<library> official documentation` once and take it from the top result.

4. **Read with a prompt** to get only what you need:
   ```
   fetch_page_content { "url": "<page>", "prompt": "Signature, parameters and one usage example for <function>, plus any deprecation notes" }
   ```

5. **Check for changes** when the version is new or something errors:
   - `search_web_pages { "query": "<library> <version> changelog breaking changes", "site": "github.com/<org>/<repo>" }`
   - Release notes: fetch `https://github.com/<org>/<repo>/releases` with `live: true`.

6. **Unknown error message:** search it quoted, with the library name, and `published_after: "1y"`. Prefer the GitHub issue or the maintainers' answer over random blogs.

## Source priority

1. Official docs for the **same major version**
2. Official changelog / migration guide / GitHub releases
3. The package source (`raw.githubusercontent.com/...`) when the docs are thin
4. Maintainer answers in GitHub issues/discussions
5. Community posts, last, and checked against 1–3

## Rules

- State which version the docs you used describe. If they don't match the project's version, say so.
- Quote exact signatures rather than paraphrasing them.
- Use `live: true` for changelogs and release pages. They change often.
- Cite the doc URLs you relied on in your answer or in a code comment when it helps reviewers.
