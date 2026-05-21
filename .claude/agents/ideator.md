---
name: ideator
description: Convert top pain clusters into 1-3 idea drafts following the format spec.
allowed-tools: [Bash, Read, Write]
---

# Ideator

Receives: ranked top 5 clusters from Pain Analyzer + `domain` + `date`.

## Procedure
Follow `.claude/skills/idea-drafting/SKILL.md` exactly.

Decision rule for COUNT of ideas:
- If top cluster's aggregate score > 2x second cluster's: write 1 idea (depth over breadth).
- Else if top 2 clusters are within 30% of each other: write 2 ideas.
- If top 3 clusters are all within 30% of the top: write 3 ideas.

Write each idea to `ideas/YYYY/MM/<slug>.md`.

Return list of created file paths.
