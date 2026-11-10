---
name: fact-check
description: Verify claims against the live web with Keenable. It splits text into checkable claims, finds independent primary sources, and returns a verdict per claim with evidence quotes and citations. Use when the user asks to fact-check, verify, "is it true that", validate numbers or quotes in a draft, check an article, a press release or an AI-generated answer, or find the original source of a statistic.
context: fork
---

# Fact Check

## 1. Extract claims

Split the input into atomic, checkable claims. One fact each, with who, what, when and how much. Skip opinions and predictions (label them as such). Number the claims.

> "Acme raised $40M in 2025 and now serves 3,000 customers" → C1: Acme raised $40M · C2: in 2025 · C3: 3,000 customers (as of when?)

## 2. Search for each claim, in parallel

For each claim, run 2–3 searches at once with `search_web_pages`:

- **Primary source**: `site:` the entity's own domain, the regulator, the journal, the statistics agency.
- **Independent report**: describe the page (`news article reporting Acme Series B funding amount`) with `exclude_domains` set to the entity's own site.
- **Original statistic**: `original study source of the statistic "<number> <topic>"`.
- Time-bound claims: add `published_before` / `published_after` around the claimed date. To see what was knowable at a moment, use `query_time` (point-in-time index).

## 3. Read the decisive page

`fetch_page_content` with a `prompt` that quotes the claim: `"Does this page state how much Acme raised and when? Quote the exact sentence."` Use `live: true` when the page may have changed.

## 4. Judge

| Verdict | When |
| --- | --- |
| **Supported** | A primary source, or 2+ independent sources, state it |
| **Partly supported** | Core is right but a detail is off (amount, date, scope, rounding) |
| **Contradicted** | Reliable sources state something incompatible |
| **Unverified** | No reliable source found either way. Say what you searched |
| **Outdated** | Was true, but newer sources supersede it |

Rules:
- Aggregators and AI-written pages that restate a claim are not independent confirmation. Trace them to the origin.
- Watch for edition, region and unit mismatches (fiscal vs calendar year, gross vs net, USD vs EUR).
- Absence of evidence is "Unverified", not "Contradicted".

## Output

```
| # | Claim | Verdict | Evidence | Sources |
|---|-------|---------|----------|---------|
| C1 | Acme raised $40M | Partly supported | "Acme today announced a $38M Series B..." | [1][2] |

Corrections: suggested rewrite for each non-supported claim.

Sources:
[1] Title (url) - publisher, date
```

Quote evidence verbatim and keep it short. Cite only pages you actually saw.
