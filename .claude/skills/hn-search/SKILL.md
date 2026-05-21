---
name: hn-search
description: Query HackerNews via Algolia API; extract high-point story findings.
---

# hn-search

## Inputs
- `query`: HN search query (Algolia syntax; supports OR, quoted phrases).
- `min_points` (optional): default 50.

## Behavior
Calls `https://hn.algolia.com/api/v1/search` with `tags=story`. Free, no auth.
Filters by point count. Returns findings keyed by HN item ID.

## Usage
```bash
python .claude/skills/hn-search/hn_search.py 'fintech OR "personal finance"'
```

## Tests
`pytest .claude/skills/hn-search/tests/`
