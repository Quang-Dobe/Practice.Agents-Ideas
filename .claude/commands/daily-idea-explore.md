---
description: Daily idea discovery - mines pain across rotating domains, drafts 1-3 idea briefs, opens auto-merge PR.
allowed-tools: [Task, Bash, Read, Write, Edit, WebSearch, WebFetch]
---

Dispatch the `orchestrator` agent. The orchestrator follows its procedure (see `.claude/agents/orchestrator.md`):

1. Pick today's domain via `rotation-pick`.
2. Trend Detector picks top 1-2 sources.
3. Researchers (only the picked ones) run in PARALLEL - single message, multiple Task calls.
4. Pain Analyzer clusters + ranks.
5. Ideator drafts 1-3 idea MDs.
6. Critic dedups + quality-gates; rejects bad drafts.
7. PR Publisher opens auto-merge PR (if >=1 draft accepted), OR opens `no-ideas-this-run` issue.
8. Any pipeline crash -> `routine-failure` GH Issue.

Report the PR URL or the issue URL when complete.
