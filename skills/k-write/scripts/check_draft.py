#!/usr/bin/env python3
"""Lint a kstack draft file (.kstack/drafts/<domain>.md).

Checks:
  - a "## Signals used" table whose rows each have an id, a YYYY-MM-DD date and an http(s) source,
    or the line "Signals used: none"
  - every draft section (## Email, ## LinkedIn note, ## LinkedIn message) has a "Signals:" line
    that names ids present in the table, or "Signals: none"
  - no banned pattern (references/banned.md) in any draft section
  - length limits: email body 50-110 words, subject under 7 words, LinkedIn note <= 300 chars,
    LinkedIn message <= 60 words, at most one question mark in the email body
  - a "## Handoff" section exists

Usage: check_draft.py <draft.md> [--max-age-days N]
Stdlib only. Exit 0 clean, 1 on any FAIL, 2 on bad usage or an unreadable file.
"""
from __future__ import annotations

import datetime as dt
import re
import sys
from pathlib import Path

BANNED_FILE = Path(__file__).resolve().parent.parent / "references" / "banned.md"
DRAFT_SECTIONS = ("email", "linkedin note", "linkedin message")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def load_banned() -> list[re.Pattern[str]]:
    text = BANNED_FILE.read_text(encoding="utf-8")
    m = re.search(r"```patterns\n(.*?)```", text, re.S)
    if not m:
        sys.exit(f"cannot find the patterns block in {BANNED_FILE}")
    return [re.compile(l, re.I | re.M) for l in m.group(1).splitlines() if l.strip()]


def split_sections(text: str) -> dict[str, str]:
    sections: dict[str, str] = {}
    name = None
    for line in text.splitlines():
        if line.startswith("## "):
            name = line[3:].strip().lower()
            sections[name] = ""
        elif name is not None:
            sections[name] += line + "\n"
    return sections


def parse_signals(block: str) -> list[dict[str, str]]:
    rows = []
    for line in block.splitlines():
        if not line.startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 4 or cells[0].lower() == "id" or set(cells[0]) <= set("-: "):
            continue
        rows.append({"id": cells[0], "signal": cells[1], "date": cells[2], "source": cells[3]})
    return rows


def main() -> int:
    args = sys.argv[1:]
    max_age = 180
    if "--max-age-days" in args:
        i = args.index("--max-age-days")
        try:
            max_age = int(args[i + 1])
        except (IndexError, ValueError):
            print("error: --max-age-days needs a whole number of days", file=sys.stderr)
            return 2
        del args[i:i + 2]
    if len(args) != 1:
        print(__doc__)
        return 2
    path = Path(args[0])
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as e:
        print(f"error: cannot read {path}: {e}", file=sys.stderr)
        return 2
    sections = split_sections(text)
    fails: list[str] = []
    notes: list[str] = []

    # signal table
    sig_block = sections.get("signals used")
    ids: set[str] = set()
    none_declared = bool(re.search(r"^Signals used:\s*none\b", text, re.I | re.M))
    if sig_block is None and not none_declared:
        fails.append('missing "## Signals used" section (or the line "Signals used: none")')
    rows = parse_signals(sig_block or "")
    if sig_block is not None and not rows and not none_declared:
        fails.append('"## Signals used" has no rows; write "Signals used: none" if there is no usable signal')
    today = dt.date.today()
    for r in rows:
        ids.add(r["id"])
        if not DATE_RE.match(r["date"]):
            fails.append(f'signal {r["id"]}: date "{r["date"]}" is not YYYY-MM-DD')
        else:
            try:
                age = (today - dt.date.fromisoformat(r["date"])).days
            except ValueError:
                fails.append(f'signal {r["id"]}: date "{r["date"]}" is not a real date')
            else:
                if age > max_age:
                    fails.append(f'signal {r["id"]}: {age} days old, over the {max_age}-day limit')
                elif age < 0:
                    fails.append(f'signal {r["id"]}: date {r["date"]} is in the future')
        if not re.match(r"^https?://\S+$", r["source"]):
            fails.append(f'signal {r["id"]}: source "{r["source"]}" is not a URL')

    # draft sections
    banned = load_banned()
    found = [s for s in DRAFT_SECTIONS if s in sections]
    if not found:
        fails.append("no draft section (## Email, ## LinkedIn note or ## LinkedIn message)")
    for name in found:
        body_lines, cited, subject = [], None, None
        for line in sections[name].splitlines():
            if re.match(r"^Signals:", line, re.I):
                cited = [c.strip() for c in line.split(":", 1)[1].split(",") if c.strip()]
            elif re.match(r"^Subject:", line, re.I):
                subject = line.split(":", 1)[1].strip()
            else:
                body_lines.append(line)
        body = "\n".join(body_lines).strip()
        if cited is None:
            fails.append(f'{name}: no "Signals:" line')
        elif [c.lower() for c in cited] != ["none"]:
            for c in cited:
                if c not in ids:
                    fails.append(f"{name}: cites {c}, which is not in the Signals used table")
        else:
            notes.append(f"{name}: not personalised (Signals: none)")
        for pat in banned:
            for target in filter(None, (subject, body)):
                m = pat.search(target)
                if m:
                    fails.append(f'{name}: banned pattern "{m.group(0).strip()}"')
        words = len(body.split())
        if name == "email":
            if subject is None:
                fails.append("email: no Subject: line")
            elif len(subject.split()) >= 7:
                fails.append(f"email: subject has {len(subject.split())} words, limit is under 7")
            if not 50 <= words <= 110:
                fails.append(f"email: body has {words} words, limit is 50-110")
            if body.count("?") > 1:
                fails.append(f'email: {body.count("?")} question marks, limit is 1')
        elif name == "linkedin note" and len(body) > 300:
            fails.append(f"linkedin note: {len(body)} characters, limit is 300")
        elif name == "linkedin message" and words > 60:
            fails.append(f"linkedin message: {words} words, limit is 60")
        if "!" in body:
            notes.append(f"{name}: contains an exclamation mark; check Voice allows it")

    if "handoff" not in sections:
        fails.append('missing "## Handoff" section')

    for n in notes:
        print(f"NOTE  {n}")
    for f in fails:
        print(f"FAIL  {f}")
    print(f"{path}: {len(rows)} signal(s), {len(found)} draft section(s), {len(fails)} failure(s)")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
