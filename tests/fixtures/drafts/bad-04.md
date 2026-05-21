<!-- regression: bad - fails format-check: missing ## Why-now + differentiation section entirely -->

---
id: 2026-05-21-devtools-flaky-tests
title: Flaky-test quarantine bot for CI pipelines
domain: devtools
date: 2026-05-21
sources:
  - reddit: https://reddit.com/r/programming/comments/1bad666/flaky_tests_killing_our_velocity/
  - hackernews: https://news.ycombinator.com/item?id=39999111
status: proposed
tags: [ci, testing, flaky-tests]
embedding_id: 2026-05-21-devtools-flaky-tests
---

## Problem statement
> "We have 14 known-flaky tests in our suite and every time CI fails, someone has to manually decide whether it's the flake or a real bug. We're spending hours a week on this." - r/programming
This pattern appears in any team with a test suite over ~500 tests. Intensity is medium-high because flakes erode trust in CI; teams start ignoring failures, which lets real regressions through.

## Target user + domain
- **Who:** Platform/DevEx engineers at companies of 50-500 engineers
- **Domain:** devtools
- **Segment hint:** ~10k mid-size engineering organizations globally

## Proposed software concept
A GitHub Actions / GitLab CI app that ingests test results across runs, identifies tests whose pass/fail correlates with no code change (the classic flake signature), automatically quarantines them into a separate job, and opens a tracking issue. Engineers see a single "real failures" signal in PR status, while flakes accumulate in a backlog with reproduction stats.
