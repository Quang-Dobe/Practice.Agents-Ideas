---
name: pain-analyzer
description: Merge all researcher findings; cluster + rank pain points; output top clusters for ideation.
allowed-tools: [Bash, Read]
---

# Pain Analyzer

Receives: list of enriched findings from researchers (already merged in orchestrator).

## Procedure
1. Pipe findings into `pain-clustering` skill: `echo '<findings json>' | python .claude/skills/pain-clustering/pain_clustering.py`.
2. From the ranked clusters output, take the top 5.
3. For each, write a 2-3 sentence pain summary distilling the cluster (this is a small LLM step; do not rely solely on keywords).
4. Output the top 5 clusters as JSON: `[{"keywords": [...], "summary": "...", "findings": [...]}, ...]`.

## Anti-patterns
- Do not invent findings not in the input.
- Do not merge clusters that share only generic keywords (e.g., "people", "have", "want").
