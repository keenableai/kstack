#!/usr/bin/env python3
"""cited-answer: a question becomes a short, cited answer. Keyless.

Searches several phrasings of the question in parallel, keeps the best distinct
pages, and has Keenable Fetch read each page with a `prompt`, so only the part
that answers the question comes back. The output is one line per finding, each
tagged with a numbered source.

    python answer.py "What is the current LTS version of Node.js and when does it reach end of life?"
"""
from __future__ import annotations

import argparse
import sys
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urlparse

from keenable import Keenable, KeenableError, KeenableRateLimitError

NOT_FOUND = "NOT FOUND"


def phrasings(question: str) -> list[str]:
    """Semantic search works best when the query describes the ideal page."""
    return [
        question,
        f"authoritative source that directly answers: {question}",
        f"recent news or official announcement about: {question}",
    ]


def search_all(client: Keenable, question: str, per_query: int, recent: str | None):
    def one(q: str):
        return client.search(q, max_results=per_query, snippet_max_length=300, published_after=recent).results

    with ThreadPoolExecutor(max_workers=3) as pool:
        batches = list(pool.map(one, phrasings(question)))
    # Interleave so each phrasing contributes its best hit before anyone's second.
    seen, ranked = set(), []
    for rank in range(per_query):
        for batch in batches:
            if rank < len(batch) and batch[rank].url not in seen:
                seen.add(batch[rank].url)
                ranked.append(batch[rank])
    return ranked


def pick_sources(results, n: int):
    """At most one page per domain, so one site can't dominate the answer."""
    picked, domains = [], set()
    for r in results:
        host = urlparse(r.url).netloc.removeprefix("www.")
        if host not in domains:
            domains.add(host)
            picked.append(r)
        if len(picked) == n:
            break
    return picked


def read(client: Keenable, url: str, question: str) -> str:
    prompt = (
        f"Answer this question using only this page: {question}\n"
        "Reply in at most 3 short sentences. Keep exact numbers, versions and dates. "
        f"If the page does not answer it, reply exactly {NOT_FOUND}."
    )
    try:
        return client.fetch(url, prompt=prompt, max_chars=2000).content.strip()
    except KeenableRateLimitError:
        raise
    except KeenableError as e:  # blocked, paywalled, unreachable: skip this source
        return f"{NOT_FOUND} ({type(e).__name__})"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("question")
    ap.add_argument("--sources", type=int, default=4, help="pages to read (default 4)")
    ap.add_argument("--recent", metavar="DELTA", help="only pages published after this, e.g. 30d")
    args = ap.parse_args()

    client = Keenable(client_source="Keenable Cookbook: cited-answer")
    results = search_all(client, args.question, per_query=5, recent=args.recent)
    sources = pick_sources(results, args.sources)
    if not sources:
        print("No results.", file=sys.stderr)
        return 1

    with ThreadPoolExecutor(max_workers=len(sources)) as pool:
        answers = list(pool.map(lambda r: read(client, r.url, args.question), sources))

    print(f"Q: {args.question}\n")
    cited = [(i, a) for i, a in enumerate(answers, 1) if not a.startswith(NOT_FOUND)]
    for i, a in cited:
        print(f"- {a} [{i}]")
    if not cited:
        print("None of the pages answered the question. Try rephrasing it, or use --recent.")
    print("\nSources")
    for i, r in enumerate(sources, 1):
        mark = "" if any(i == c for c, _ in cited) else "  (did not answer)"
        print(f"[{i}] {r.title or 'Untitled'} ({r.url}){mark}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
