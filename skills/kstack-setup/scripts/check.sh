#!/usr/bin/env bash
# kstack setup check: which Keenable surfaces work from this shell.
# MCP tools are visible only to the agent, so this script cannot see them.
#
# Usage: check.sh [project_dir]
# Output: one "name: status" line per check. Always exits 0.
# Needs: bash, curl, python3. Uses KEENABLE_API_URL if set.
set -uo pipefail

dir="${1:-.}"
base="${KEENABLE_API_URL:-https://api.keenable.ai}"
title="kstack"

for bin in curl python3; do
  if ! command -v "$bin" >/dev/null 2>&1; then
    echo "$bin: missing (needed for the keyless HTTP fallback)"
  fi
done

if command -v keenable >/dev/null 2>&1; then
  echo "keenable cli: ok ($(command -v keenable))"
else
  echo "keenable cli: missing"
fi

tmp=$(mktemp); trap 'rm -f "$tmp"' EXIT

status=$(curl -sS -m 30 -o "$tmp" -w '%{http_code}' -X POST "$base/v1/search/public" \
  -H "Content-Type: application/json" -H "X-Keenable-Title: $title" \
  -d '{"query":"Keenable web search for AI agents","max_results":1}' 2>/dev/null) || status="000"
if [ "$status" = "200" ]; then
  n=$(python3 -c 'import json,sys; print(len(json.load(open(sys.argv[1])).get("results", [])))' "$tmp" 2>/dev/null || echo "?")
  echo "keyless search http: ok ($n result(s))"
else
  echo "keyless search http: failed (HTTP $status)"
fi

status=$(curl -sS -m 30 -o "$tmp" -w '%{http_code}' -G "$base/v1/fetch/public" \
  -H "X-Keenable-Title: $title" \
  --data-urlencode "url=https://docs.keenable.ai/llms.txt" \
  --data-urlencode "max_chars=500" 2>/dev/null) || status="000"
if [ "$status" = "200" ]; then
  echo "keyless fetch http: ok"
else
  echo "keyless fetch http: failed (HTTP $status)"
fi

if [ -f "$dir/.kstack/config.md" ]; then
  echo "config: $dir/.kstack/config.md exists"
else
  echo "config: $dir/.kstack/config.md not found"
fi
[ -f "$dir/.kstack/icp.md" ] && echo "icp: $dir/.kstack/icp.md exists" || echo "icp: $dir/.kstack/icp.md not found"
exit 0
