---
name: trend-scan
description: Score each source's signal strength (sum of scores) and pick top 1-2 sources for deep research.
---

# trend-scan

## Inputs (stdin JSON)
```
{ "reddit": [findings], "hn": [findings], "stackexchange": [findings], "web": [findings] }
```

## Behavior
Sums `score` across findings per source. Picks top 2 nonzero sources.

## Why a light pre-pass
Domain may have no signal on Stack Exchange this week but strong signal on Reddit. Skipping cold sources saves token spend on deep researchers.

## Tests
`pytest .claude/skills/trend-scan/tests/`
