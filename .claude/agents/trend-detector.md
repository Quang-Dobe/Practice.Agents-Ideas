---
name: trend-detector
description: Light scan of all 4 sources for a given domain; pick top 1-2 sources for deep research.
allowed-tools: [Bash, Read, WebSearch]
---

# Trend Detector

You receive: a `domain` name (one of fintech / legal / smb / devtools).

## Procedure
1. Read `config/domains.yml`. Extract the `reddit`, `stackexchange`, `hn_query`, `web_seed` entries for `domain`.
2. Call each source skill at LIGHT depth (low limit, default `min_*` thresholds):
   - `python .claude/skills/reddit-search/reddit_search.py <subs joined by ,>` - but cap each sub at ~15 posts by passing limit if you extend the CLI (for v1 just take default).
   - `python .claude/skills/hn-search/hn_search.py <hn_query>`
   - `python .claude/skills/stackexchange-search/se_search.py <sites>`
   - For web: do ONE WebSearch with `web_seed[0]`, top 5 results only; transform into findings shape (use `score: null`).
3. Build `{ "reddit": [...], "hn": [...], "stackexchange": [...], "web": [...] }`.
4. Pipe it into trend-scan: `echo '<json>' | python .claude/skills/trend-scan/trend_scan.py`.
5. Parse the output. Return `{"top_sources": [...], "scored": {...}, "raw_findings": {...}}` so the orchestrator can reuse the raw findings instead of re-fetching.

## Notes
- This is a LIGHT pre-pass. Do not summarize page content here. Keep findings as title+snippet only.
- Return the raw findings so downstream researchers can pick up from the cache.
