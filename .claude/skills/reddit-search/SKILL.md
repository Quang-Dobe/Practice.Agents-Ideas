---
name: reddit-search
description: Query specified subreddits via public JSON, extract high-signal pain findings.
---

# reddit-search

## Inputs
- `subs`: comma-separated list of subreddit names (no `r/` prefix).
- `window` (optional): hot|day|week|month (default: week).
- `min_ups` (optional): minimum upvotes filter (default: 50).

## Behavior
For each sub, GETs `https://www.reddit.com/r/<sub>/top.json?t=<window>&limit=25`. No auth required (public read).
Filters out low-signal posts; returns findings with title, snippet, URL, upvote count, comment count.

If a single sub fails, continues with others and records in `degraded`. Caller decides whether all-failure is fatal.

## Usage
```bash
python .claude/skills/reddit-search/reddit_search.py personalfinance,fintech,financialindependence
```

Outputs JSON: `{ "findings": [...], "degraded": [...] }`.

## Tests
`pytest .claude/skills/reddit-search/tests/`
