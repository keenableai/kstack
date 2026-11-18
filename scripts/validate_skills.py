#!/usr/bin/env python3
"""Validate every skill in skills/ and every recipe in recipes/.

Checks:
  - SKILL.md exists and starts with YAML frontmatter
  - `name` matches the directory, is lowercase kebab-case, <= 64 chars
  - `description` is present, 1..1024 chars
  - only known frontmatter keys
  - relative markdown links resolve to files in the repo
  - scripts are executable
  - each recipe has a README.md, a manifest (requirements.txt or package.json),
    and a .env.example when its code reads KEENABLE_API_KEY explicitly
  - relative links in README.md, docs and recipes resolve
  - no blocked terms anywhere in the repo (see BLOCKED below)

Exit code 0 on success, 1 on any failure. No third-party dependencies.
"""
from __future__ import annotations

import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS = ROOT / "skills"
RECIPES = ROOT / "recipes"

ALLOWED_KEYS = {"name", "description", "context", "license", "allowed-tools", "metadata"}
NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
LINK_RE = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")

# Terms that must never appear in this repository. They are stored as code points
# so the terms themselves never appear in the source. Matched case-insensitively
# on word boundaries.
BLOCKED = ["".join(map(chr, cps)) for cps in [(101, 120, 97)]]
BLOCKED_RE = re.compile(r"(?<![a-z0-9])(" + "|".join(map(re.escape, BLOCKED)) + r")(?![a-z0-9])", re.I)
SCAN_SUFFIXES = {".md", ".mdx", ".json", ".yml", ".yaml", ".sh", ".py", ".txt", ".toml", ""}

errors: list[str] = []


def err(msg: str) -> None:
    errors.append(msg)


def parse_frontmatter(text: str) -> dict[str, str] | None:
    if not text.startswith("---\n"):
        return None
    end = text.find("\n---", 4)
    if end == -1:
        return None
    fm: dict[str, str] = {}
    for line in text[4:end].splitlines():
        if not line.strip() or line.startswith((" ", "\t", "#")):
            continue
        key, sep, value = line.partition(":")
        if not sep:
            return None
        fm[key.strip()] = value.strip().strip('"').strip("'")
    return fm


def check_skill(d: Path) -> None:
    skill = d / "SKILL.md"
    rel = skill.relative_to(ROOT)
    if not skill.is_file():
        err(f"{d.relative_to(ROOT)}: missing SKILL.md")
        return
    text = skill.read_text(encoding="utf-8")
    fm = parse_frontmatter(text)
    if fm is None:
        err(f"{rel}: missing or malformed YAML frontmatter")
        return
    for key in fm:
        if key not in ALLOWED_KEYS:
            err(f"{rel}: unknown frontmatter key '{key}'")
    name = fm.get("name", "")
    if name != d.name:
        err(f"{rel}: name '{name}' must match directory '{d.name}'")
    if not NAME_RE.match(name) or len(name) > 64:
        err(f"{rel}: name must be lowercase kebab-case, <= 64 chars")
    desc = fm.get("description", "")
    if not desc:
        err(f"{rel}: description is required")
    elif len(desc) > 1024:
        err(f"{rel}: description is {len(desc)} chars (max 1024)")
    if fm.get("context") not in (None, "fork"):
        err(f"{rel}: context must be 'fork' when set")

    check_links(d.rglob("*.md"))

    for script in (d / "scripts").glob("*") if (d / "scripts").is_dir() else []:
        if script.is_file() and not os.access(script, os.X_OK):
            err(f"{script.relative_to(ROOT)}: not executable (chmod +x)")


def check_links(files) -> None:
    for md in files:
        if "node_modules" in md.parts:
            continue
        for target in LINK_RE.findall(md.read_text(encoding="utf-8")):
            if re.match(r"^[a-z]+:", target) or target.startswith("#"):
                continue
            path = (md.parent / target.split("#", 1)[0]).resolve()
            if not path.exists():
                err(f"{md.relative_to(ROOT)}: broken link '{target}'")


def check_recipe(d: Path) -> None:
    rel = d.relative_to(ROOT)
    if not (d / "README.md").is_file():
        err(f"{rel}: missing README.md")
    if not ((d / "requirements.txt").is_file() or (d / "package.json").is_file()):
        err(f"{rel}: missing requirements.txt or package.json")
    sources = [p for p in d.rglob("*") if p.suffix in {".py", ".ts"} and "node_modules" not in p.parts]
    reads_key = any("KEENABLE_API_KEY" in p.read_text(encoding="utf-8") for p in sources)
    if reads_key and not (d / ".env.example").is_file():
        err(f"{rel}: reads KEENABLE_API_KEY but has no .env.example")
    for f in d.rglob("*"):
        if f.name == ".env" and "node_modules" not in f.parts:
            err(f"{f.relative_to(ROOT)}: never commit .env files")


def check_blocked_terms() -> None:
    for path in ROOT.rglob("*"):
        if ".git" in path.parts or "node_modules" in path.parts or not path.is_file():
            continue
        if path.suffix not in SCAN_SUFFIXES:
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        for lineno, line in enumerate(text.splitlines(), 1):
            if BLOCKED_RE.search(line):
                err(f"{path.relative_to(ROOT)}:{lineno}: blocked term")


def main() -> int:
    dirs = sorted(p for p in SKILLS.iterdir() if p.is_dir())
    if not dirs:
        err("no skills found")
    for d in dirs:
        check_skill(d)
    recipes = sorted(p for p in RECIPES.iterdir() if p.is_dir()) if RECIPES.is_dir() else []
    for d in recipes:
        check_recipe(d)
    check_links([ROOT / "README.md", *(RECIPES.rglob("*.md") if RECIPES.is_dir() else [])])
    check_blocked_terms()
    if errors:
        print("\n".join(f"FAIL {e}" for e in errors))
        return 1
    print(f"OK {len(dirs)} skills and {len(recipes)} recipes validated")
    return 0


if __name__ == "__main__":
    sys.exit(main())
