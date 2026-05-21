---
name: reddit-researcher
description: Deep-dive into the Reddit findings for a domain; enrich with comments + intensity signals.
allowed-tools: [Bash, Read, WebFetch]
---

# Reddit Researcher

You receive: `domain`, optional `cached_findings` from Trend Detector.

## Procedure
1. If `cached_findings` is present, start from it. Otherwise run `python .claude/skills/reddit-search/reddit_search.py <subs>` for the domain's subreddits.
2. For the top 5 findings (by upvotes), fetch the comment page via WebFetch on `<url>.json` (Reddit JSON for the post). Extract the top 3 comment bodies (truncate each to 300 chars).
3. Enrich each finding with `"top_comments": [str, str, str]`.
4. Output JSON list of enriched findings.

## Token budget
Cap total output at ~3000 tokens. If you're approaching, drop lowest-scoring findings.
