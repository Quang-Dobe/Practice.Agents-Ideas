---
description: Layer 2 - run Critic against fixture drafts; report precision/recall.
allowed-tools: [Task, Bash, Read]
---

# Regression test: Critic

1. Run `python .claude/skills/regression-runner/runner.py tests/fixtures/drafts/` to enumerate fixtures with their `expected` label (good / bad).
2. For each fixture, dispatch the `critic` agent with just that one draft path in the input list.
3. Record: did Critic accept (no rejection) or reject?
4. Tally:
   - true positives (good + accepted)
   - false negatives (good + rejected)
   - true negatives (bad + rejected)
   - false positives (bad + accepted)
5. Print a results table to stdout AND write to `tests/regression/results-YYYY-MM-DD.md`.
6. Exit nonzero if precision or recall on either side drops below 0.8.

This command is invoked manually from Routine before any prompt change to Critic. Runs entirely on the Max x5 subscription.
