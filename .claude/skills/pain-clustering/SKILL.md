---
name: pain-clustering
description: Cluster findings by overlapping keywords; rank clusters by aggregate score.
---

# pain-clustering

## Inputs (stdin JSON)
List of findings: `[{ "title": ..., "snippet": ..., "score": ..., "url": ... }, ...]`

## Behavior
- Tokenize title + snippet, drop stopwords and tokens shorter than 4 chars.
- Light singular/plural collapse: trailing `s` is stripped on tokens longer than 4 chars (so `roommates` matches `roommate`).
- Greedy clustering: any two findings sharing >= 2 keywords go into the same cluster.
- Rank clusters by sum of scores.

## Output
List of clusters: `[{ "keywords": [...], "findings": [...] }, ...]` (sorted by score desc).

## Notes
v1 uses deterministic keyword-bag clustering for testability. v2 may switch to LLM-clustering inside the Pain Analyzer agent.

## Tests
`pytest .claude/skills/pain-clustering/tests/`
