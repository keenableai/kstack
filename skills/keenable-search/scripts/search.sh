#!/usr/bin/env bash
# Keenable web search. Keyless by default; uses KEENABLE_API_KEY when set.
#
# Usage: search.sh "<query>" [max_results] [extra JSON fields]
#   search.sh "rust async runtimes comparison" 5
#   search.sh "EU AI Act news" 10 '"published_after":"7d","snippet_max_length":400'
#
# Env:
#   KEENABLE_API_KEY  optional API key (lifts the keyless hourly cap)
#   KEENABLE_API_URL  optional base URL (default https://api.keenable.ai)
#   KEENABLE_TITLE    app name for keyless calls (default "Keenable Agent Skills")
#   KEENABLE_RAW=1    print raw JSON instead of the citable text block
set -euo pipefail

if [ $# -lt 1 ] || [ -z "${1:-}" ]; then
  echo "usage: $0 \"<query>\" [max_results] [extra JSON fields]" >&2
  exit 2
fi

query="$1"
max_results="${2:-10}"
extra="${3:-}"
base="${KEENABLE_API_URL:-https://api.keenable.ai}"
title="${KEENABLE_TITLE:-Keenable Agent Skills}"

body=$(python3 -c 'import json,sys; print(json.dumps({"query": sys.argv[1], "max_results": int(sys.argv[2])}))' "$query" "$max_results")
if [ -n "$extra" ]; then
  body="${body%\}},${extra}}"
fi

if [ -n "${KEENABLE_API_KEY:-}" ]; then
  url="$base/v1/search"; auth=(-H "X-API-Key: $KEENABLE_API_KEY")
else
  url="$base/v1/search/public"; auth=(-H "X-Keenable-Title: $title")
fi

tmp=$(mktemp); trap 'rm -f "$tmp"' EXIT
status=$(curl -sS -o "$tmp" -w '%{http_code}' -X POST "$url" \
  -H "Content-Type: application/json" "${auth[@]}" -d "$body")

if [ "$status" != "200" ]; then
  echo "Keenable search failed: HTTP $status" >&2
  cat "$tmp" >&2; echo >&2
  exit 1
fi

if [ "${KEENABLE_RAW:-0}" = "1" ]; then
  cat "$tmp"; echo
  exit 0
fi

python3 - "$tmp" <<'PY'
import json, sys
data = json.load(open(sys.argv[1]))
if data.get("warning"):
    print(f"warning: {data['warning']}\n")
for i, r in enumerate(data.get("results", []), 1):
    date = f" - published {r['published_at']}" if r.get("published_at") else ""
    print(f"[{i}] {r.get('title') or 'Untitled'} ({r['url']}){date}")
    snippet = (r.get("snippet") or "").strip()
    if snippet:
        print(snippet)
    print()
PY
