---
description: Daily idea discovery — M1 stub (hardcoded idea, exercises plumbing only).
allowed-tools: [Task, Bash, Read, Write, Edit]
---

Dispatch the `orchestrator` agent.

Pass these inputs:
- Repository root: current working directory.
- Today's date: shell-computed.

The orchestrator follows its M1 stub procedure:
1. Pick domain via rotation-pick skill.
2. Write hardcoded stub idea MD under `ideas/YYYY/MM/`.
3. Write minimal run log under `state/runs/`.
4. Open PR via pr-publish skill with `auto-merge` label.

Report the PR URL when complete.
