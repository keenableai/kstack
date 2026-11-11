#!/usr/bin/env bash
# Keenable page fetch: any URL as clean markdown. Keyless by default.
#
# Usage: fetch.sh <url> [max_chars] [prompt]
#   fetch.sh https://example.com/article
#   fetch.sh https://example.com/pricing 20000 "List every plan with its monthly price"
#
# Env:
#   KEENABLE_API_KEY  optional API key
#   KEENABLE_API_URL  optional base URL (default https://api.keenable.ai)
#   KEENABLE_TITLE    app name for keyless calls (default "kstack")
#   KEENABLE_LIVE=1   fetch from the source now instead of the indexed copy
#   KEENABLE_RAW=1    print raw JSON
set -euo pipefail

if [ $# -lt 1 ] || [ -z "${1:-}" ]; then
  echo "usage: $0 <url> [max_chars] [prompt]" >&2
  exit 2
fi

target="$1"
max_chars="${2:-}"
prompt="${3:-}"
base="${KEENABLE_API_URL:-https://api.keenable.ai}"
title="${KEENABLE_TITLE:-kstack}"

if [ -n "${KEENABLE_API_KEY:-}" ]; then
  url="$base/v1/fetch"; auth=(-H "X-API-Key: $KEENABLE_API_KEY")
else
  url="$base/v1/fetch/public"; auth=(-H "X-Keenable-Title: $title")
fi

args=(--data-urlencode "url=$target")
[ -n "$max_chars" ] && args+=(--data-urlencode "max_chars=$max_chars")
[ -n "$prompt" ] && args+=(--data-urlencode "prompt=$prompt")
[ "${KEENABLE_LIVE:-0}" = "1" ] && args+=(--data-urlencode "live=true")

tmp=$(mktemp); trap 'rm -f "$tmp"' EXIT
status=$(curl -sS -o "$tmp" -w '%{http_code}' -G "$url" "${auth[@]}" "${args[@]}")

if [ "$status" != "200" ]; then
  echo "Keenable fetch failed: HTTP $status" >&2
  cat "$tmp" >&2; echo >&2
  exit 1
fi

if [ "${KEENABLE_RAW:-0}" = "1" ]; then
  cat "$tmp"; echo
  exit 0
fi

python3 - "$tmp" <<'PY'
import json, sys, datetime
d = json.load(open(sys.argv[1]))
print(f"# {d.get('title') or 'Untitled'}")
print(f"Source: {d['url']}")
if d.get("author"):
    print(f"Author: {d['author']}")
pub = d.get("published_at")
if isinstance(pub, (int, float)):  # older API versions sent Unix seconds
    pub = datetime.datetime.fromtimestamp(pub, datetime.timezone.utc).date().isoformat()
if pub:  # current API: ISO 8601 string
    print(f"Published: {str(pub)[:10]}")
print()
print(d.get("content", ""))
PY
