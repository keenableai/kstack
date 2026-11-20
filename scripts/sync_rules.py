#!/usr/bin/env python3
"""Copy shared/rules.md into every skill that carries the kstack rules markers.

Skills are installed one folder at a time, so each SKILL.md has to carry the
shared rules itself. This script keeps those copies identical.

  python3 scripts/sync_rules.py          rewrite the block in every skill
  python3 scripts/sync_rules.py --check  exit 1 if any skill is out of date
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
START = "<!-- kstack:rules:start -->"
END = "<!-- kstack:rules:end -->"


def main() -> int:
    check = "--check" in sys.argv
    rules = (ROOT / "shared" / "rules.md").read_text(encoding="utf-8").strip()
    block = f"{START}\n{rules}\n{END}"
    stale: list[str] = []
    count = 0
    for skill in sorted((ROOT / "skills").glob("*/SKILL.md")):
        text = skill.read_text(encoding="utf-8")
        if START not in text:
            continue
        if END not in text or text.index(END) < text.index(START):
            print(f"FAIL {skill.relative_to(ROOT)}: rules markers are malformed")
            return 1
        count += 1
        new = text[: text.index(START)] + block + text[text.index(END) + len(END):]
        if new != text:
            stale.append(str(skill.relative_to(ROOT)))
            if not check:
                skill.write_text(new, encoding="utf-8")
    if check and stale:
        print("\n".join(f"STALE {s} (run scripts/sync_rules.py)" for s in stale))
        return 1
    print(f"OK {count} skills carry the shared rules" + ("" if check else f", {len(stale)} updated"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
