---
name: stackexchange-search
description: Query Stack Exchange sites for high-vote questions; extract findings.
---

# stackexchange-search

## Inputs
- `sites`: comma-separated SE domains (e.g., `money.stackexchange.com,law.stackexchange.com`).
- `min_score` (optional): default 20.

## Behavior
GET `https://api.stackexchange.com/2.3/questions` per site with `sort=votes`, `filter=withbody`.
Free, anonymous quota: 300 req/day per IP — well under daily run cost.

## Usage
```bash
python .claude/skills/stackexchange-search/se_search.py money.stackexchange.com,law.stackexchange.com
```

## Tests
`pytest .claude/skills/stackexchange-search/tests/`
