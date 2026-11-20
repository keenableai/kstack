#!/usr/bin/env bash
# Snapshot one web page as markdown and diff it against the previous snapshot.
# Fetches through Keenable (keyless by default). Needs bash, curl, python3.
#
# Usage: snapshot.sh <url> [snapshots_dir] [slug]
#   snapshot.sh https://acme.example/pricing .kstack/watch/competitors/snapshots acme-pricing
#
# Writes <snapshots_dir>/<slug>/<UTC date>T<UTC time>Z.md (page markdown only, so the
# file is diffable) and appends one line to <snapshots_dir>/<slug>/checks.log.
# Defaults: snapshots_dir = ./snapshots, slug = derived from the URL.
#
# Stdout, first line is always one of:
#   STATUS: first      no earlier snapshot; the new file is the baseline
#   STATUS: unchanged  same text as the previous snapshot; the new file is not kept
#   STATUS: changed    followed by a unified diff (previous -> new)
#
# Env:
#   KEENABLE_API_KEY  optional API key (otherwise the keyless endpoint is used)
#   KEENABLE_API_URL  optional base URL (default https://api.keenable.ai)
#   KEENABLE_TITLE    app name for keyless calls (default "kstack")
#   KEENABLE_LIVE=0   read Keenable's indexed copy instead of fetching the source now
#   KEENABLE_MAX_CHARS  cap on page size (default 50000)
#
# Exit code: 0 on first/unchanged/changed, 1 when the fetch fails, 2 on bad usage.
set -euo pipefail

if [ $# -lt 1 ] || [ -z "${1:-}" ]; then
  echo "usage: $0 <url> [snapshots_dir] [slug]" >&2
  exit 2
fi

target="$1"
root="${2:-snapshots}"
slug="${3:-}"
base="${KEENABLE_API_URL:-https://api.keenable.ai}"
title="${KEENABLE_TITLE:-kstack}"

case "$target" in
  http://*|https://*) ;;
  *) echo "error: url must start with http:// or https://" >&2; exit 2 ;;
esac

if [ -z "$slug" ]; then
  slug=$(printf '%s' "$target" | sed -E 's#^https?://##; s#[^A-Za-z0-9]+#-#g; s#^-+##; s#-+$##' | tr '[:upper:]' '[:lower:]' | cut -c1-80)
fi
dir="$root/$slug"
mkdir -p "$dir"

if [ -n "${KEENABLE_API_KEY:-}" ]; then
  endpoint="$base/v1/fetch"; auth=(-H "X-API-Key: $KEENABLE_API_KEY")
else
  endpoint="$base/v1/fetch/public"; auth=(-H "X-Keenable-Title: $title")
fi

args=(--data-urlencode "url=$target" --data-urlencode "max_chars=${KEENABLE_MAX_CHARS:-50000}")
[ "${KEENABLE_LIVE:-1}" = "1" ] && args+=(--data-urlencode "live=true")

tmp=$(mktemp); trap 'rm -f "$tmp"' EXIT
stamp=$(date -u +%Y-%m-%dT%H%M%SZ)

status=000
for attempt in 1 2 3; do
  status=$(curl -sS -o "$tmp" -w '%{http_code}' -G "$endpoint" "${auth[@]}" "${args[@]}" || echo 000)
  case "$status" in
    200) break ;;
    000|429|500|502|503|504|529) [ "$attempt" -lt 3 ] && sleep $((attempt * 3)) ;;
    *) break ;;
  esac
done

if [ "$status" != "200" ]; then
  echo "$stamp fetch-failed http=$status $target" >> "$dir/checks.log"
  echo "snapshot failed: HTTP $status for $target" >&2
  head -c 500 "$tmp" >&2; echo >&2
  exit 1
fi

prev=""
for f in "$dir"/[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]T[0-9][0-9][0-9][0-9][0-9][0-9]Z.md; do
  [ -e "$f" ] && prev=$(basename "$f")
done
new="$dir/$stamp.md"

python3 - "$tmp" "$new" "$dir" "$prev" "$target" "$stamp" <<'PY'
import difflib, json, os, sys

raw, new, d, prev, target, stamp = sys.argv[1:7]

def log(status):
    with open(os.path.join(d, "checks.log"), "a", encoding="utf-8") as f:
        f.write(f"{stamp} {status} {target}\n")

def fail(reason):
    log(f"fetch-failed {reason}")
    print(f"snapshot failed: {reason} for {target}", file=sys.stderr)
    sys.exit(1)

try:
    data = json.load(open(raw, encoding="utf-8"))
except (ValueError, UnicodeDecodeError):
    fail("response-not-json")
content = (data.get("content") if isinstance(data, dict) else None) or ""
# Normalise line endings and trailing spaces so whitespace noise is not reported as a change.
lines = [l.rstrip() for l in content.replace("\r\n", "\n").split("\n")]
text = "\n".join(lines).strip() + "\n"
if not text.strip():
    fail("empty-page")

if not prev:
    open(new, "w", encoding="utf-8").write(text)
    log("first")
    print("STATUS: first")
    print(f"saved: {new} ({len(text)} chars)")
    sys.exit(0)

prev_path = os.path.join(d, prev)
old = open(prev_path, encoding="utf-8").read()
if old == text:
    log("unchanged")
    print("STATUS: unchanged")
    print(f"previous: {prev_path} (still the latest; no new file written)")
    sys.exit(0)

open(new, "w", encoding="utf-8").write(text)
log("changed")
diff = list(difflib.unified_diff(old.splitlines(), text.splitlines(),
                                 fromfile=prev_path, tofile=new, lineterm="", n=2))
added = sum(1 for l in diff if l.startswith("+") and not l.startswith("+++"))
removed = sum(1 for l in diff if l.startswith("-") and not l.startswith("---"))
print("STATUS: changed")
print(f"saved: {new} ({len(text)} chars)  +{added} -{removed} lines vs {prev_path}")
print("\n".join(diff))
PY
