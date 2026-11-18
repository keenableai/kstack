#!/usr/bin/env bash
# Keenable Monitors: watch the web for new pages about a topic. Needs an API key.
#
# Usage:
#   monitor.sh list                                   list monitors (id, status, query)
#   monitor.sh find "<query>"                         monitors whose query matches (case-insensitive)
#   monitor.sh create "<name>" "<query>" [webhook_url] [schedule_json]
#   monitor.sh hits <id> [limit] [min_importance]     newest accepted pages first
#   monitor.sh run <id>                               trigger a run now, print its pages
#   monitor.sh pause <id> | resume <id>
#
#   monitor.sh create "Open-weights LLMs" "new open-weights LLM releases"
#   monitor.sh create "EU AI Act" "EU AI Act enforcement news" "" '{"type":"interval","value":"1d"}'
#   monitor.sh hits mon_123 10 4
#
# Env:
#   KEENABLE_API_KEY  required (Monitors has no keyless tier)
#   KEENABLE_API_URL  optional base URL (default https://api.keenable.ai)
#   KEENABLE_RAW=1    print raw JSON
set -euo pipefail

usage() { sed -n '4,10p' "$0" | sed 's/^# \{0,1\}//' >&2; exit 2; }
[ $# -ge 1 ] || usage

if [ -z "${KEENABLE_API_KEY:-}" ]; then
  echo "KEENABLE_API_KEY is not set. Monitors needs an API key: https://docs.keenable.ai/api-keys" >&2
  exit 3
fi

base="${KEENABLE_API_URL:-https://api.keenable.ai}/v1/monitors"
cmd="$1"; shift
tmp=$(mktemp); trap 'rm -f "$tmp"' EXIT

# call METHOD URL [JSON body] [extra curl args...]
call() {
  local method="$1" url="$2" body="${3:-}"; shift 3 || shift $#
  local args=(-sS -o "$tmp" -w '%{http_code}' -X "$method" "$url" -H "X-API-Key: $KEENABLE_API_KEY")
  [ -n "$body" ] && args+=(-H "Content-Type: application/json" -d "$body")
  local status
  status=$(curl "${args[@]}" "$@")
  case "$status" in
    2*) ;;
    *) echo "Keenable monitors failed: HTTP $status" >&2; cat "$tmp" >&2; echo >&2; exit 1 ;;
  esac
}

render() { # render <kind> [filter]
  if [ "${KEENABLE_RAW:-0}" = "1" ]; then cat "$tmp"; echo; return; fi
  python3 - "$tmp" "$@" <<'PY'
import json, sys
d = json.load(open(sys.argv[1])); kind = sys.argv[2]
flt = sys.argv[3].lower() if len(sys.argv) > 3 else ""
def page(i, p):
    imp = p.get("importance")
    date = p.get("published_at") or p.get("matched_at") or ""
    print(f"[{i}] {p.get('title') or 'Untitled'} ({p['url']})" + (f" - {date}" if date else ""))
    meta = [f"importance {imp}" if imp else "", f"+{p['same_story']} same story" if p.get("same_story") else "", f"id {p['id']}" if p.get("id") else ""]
    print("    " + " · ".join(m for m in meta if m))
    if p.get("summary"):
        print("    " + p["summary"])
if kind == "monitors":
    rows = d.get("data", [])
    rows = [m for m in rows if flt in (m.get("search", {}).get("query") or "").lower()] if flt else rows
    for m in rows:
        sched = (m.get("schedule") or {}).get("value") or "-"
        hook = "webhook" if m.get("webhook") else "no webhook"
        print(f"{m['id']}  {m['status']:<9}  schedule {sched:<12} {hook:<10}  {m['search']['query']}")
    if not rows:
        print("no monitors" + (f" matching '{flt}'" if flt else ""))
    if d.get("has_more"):
        print(f"(more: next_cursor={d.get('next_cursor')})")
elif kind == "monitor":
    print(f"{d['id']}  {d['status']}  {d['search']['query']}")
    if (d.get("webhook") or {}).get("secret"):
        print(f"webhook secret (shown once, store it now): {d['webhook']['secret']}")
    if d.get("upcoming_runs"):
        print("upcoming runs: " + ", ".join(d["upcoming_runs"]))
elif kind == "pages":
    rows = d.get("data") or d.get("results") or []
    if d.get("object") == "monitor_run":
        print(f"run {d.get('id')} {d.get('status')}")
    for i, p in enumerate(rows, 1):
        page(i, p)
    if not rows:
        print("no pages yet (a new monitor is empty for minutes to hours; it never backfills)")
PY
}

case "$cmd" in
  list) call GET "$base?limit=100"; render monitors ;;
  find) [ $# -ge 1 ] || usage; call GET "$base?limit=100"; render monitors "$1" ;;
  create)
    [ $# -ge 2 ] || usage
    body=$(python3 -c '
import json, sys
name, query = sys.argv[1], sys.argv[2]
hook = sys.argv[3] if len(sys.argv) > 3 else ""
sched = sys.argv[4] if len(sys.argv) > 4 else ""
b = {"name": name, "search": {"query": query}}
if hook:
    b["webhook"] = {"url": hook, "events": ["monitor.hit", "monitor.disabled"]}
if sched:
    b["schedule"] = json.loads(sched)
print(json.dumps(b))' "$@")
    key=$(printf '%s' "$body" | python3 -c 'import hashlib,sys; print("cli-" + hashlib.sha256(sys.stdin.buffer.read()).hexdigest()[:32])')
    call POST "$base" "$body" -H "Idempotency-Key: $key"
    render monitor ;;
  hits)
    [ $# -ge 1 ] || usage
    q="limit=${2:-20}"; [ -n "${3:-}" ] && q="$q&min_importance=$3"
    call GET "$base/$1/hits?$q"; render pages ;;
  run) [ $# -ge 1 ] || usage; call POST "$base/$1/trigger"; render pages ;;
  pause|resume)
    [ $# -ge 1 ] || usage
    s=$([ "$cmd" = pause ] && echo paused || echo active)
    call PATCH "$base/$1" "{\"status\":\"$s\"}"; render monitor ;;
  *) usage ;;
esac
