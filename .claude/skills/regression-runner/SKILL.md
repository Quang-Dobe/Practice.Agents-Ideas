---
name: regression-runner
description: Collect Critic-regression fixtures and their expected pass/fail labels. The agent itself runs Critic on each and compares.
---

# regression-runner

## Usage from /regression-test-agents

1. Call this skill to enumerate fixtures: `python .claude/skills/regression-runner/runner.py tests/fixtures/drafts/` -> list of `(path, expected)`.
2. For each fixture, the regression slash command invokes the Critic agent on that single file.
3. Tally precision/recall: out of N "good" fixtures, how many did Critic accept; out of M "bad" fixtures, how many did Critic reject.
4. Report a table.
