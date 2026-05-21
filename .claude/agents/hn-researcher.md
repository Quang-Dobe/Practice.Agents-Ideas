---
name: hn-researcher
description: Deep-dive into HN findings; enrich with comments via Algolia item API.
allowed-tools: [Bash, Read, WebFetch]
---

# HN Researcher

Receives: `domain`, optional `cached_findings`.

## Procedure
1. If cached, start from it. Otherwise run `python .claude/skills/hn-search/hn_search.py '<hn_query>'`.
2. For each top finding's item ID, WebFetch `https://hn.algolia.com/api/v1/items/<id>` to get the comment tree.
3. Extract top 3 comments (highest points). Truncate to 300 chars each.
4. Output enriched findings JSON.

## Token budget
Same as reddit-researcher: cap at ~3000 tokens.
