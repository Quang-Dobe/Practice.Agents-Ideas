<!-- regression: good - devtools pre-commit AI hook detecting half-finished features vs husky/lefthook, quoted r/programming evidence -->

---
id: 2026-05-21-devtools-precommit-halfdone
title: Pre-commit AI hook for half-finished feature detection
domain: devtools
date: 2026-05-21
sources:
  - reddit: https://reddit.com/r/programming/comments/1dev147/half_implemented_feature_shipped_again/
  - hackernews: https://news.ycombinator.com/item?id=39871234
status: proposed
tags: [git-hooks, code-quality, llm]
embedding_id: 2026-05-21-devtools-precommit-halfdone
---

## Problem statement
> "Reviewer caught that my PR had a new endpoint but the OpenAPI spec and the client SDK were never regenerated. Linters were green. This keeps happening." - r/programming
Engineers ship partial slices constantly — handler updated but no test, schema migration but no rollback, new env var but no .env.example entry. Linters are scope-blind. Intensity is medium-high because each escape costs reviewer attention and erodes trust in CI.

## Target user + domain
- **Who:** Backend and full-stack engineers on teams of 5-50 using Git + GitHub/GitLab
- **Domain:** devtools
- **Segment hint:** ~3M professional engineers on small/mid teams with formal review

## Proposed software concept
A pre-commit hook that runs an LLM check on the staged diff and the surrounding files to ask "does this commit look structurally complete?" Specifically: if a route is added, is there a test file and an OpenAPI entry? If a schema column is added, is there a migration and a rollback? The hook returns a short list of likely-missing companion files, with a one-key skip for false positives. Heuristics are tunable per-repo via a config file.

## Why-now + differentiation
- Sub-100ms local LLM inference (via Ollama + small coder models like Qwen2.5-Coder-3B) makes a pre-commit-time semantic check feasible without a network roundtrip
- husky and lefthook are dumb runners — they execute whatever scripts you wire up; neither understands the diff. Existing AI commit-message tools only describe what changed, not what's missing
- Differentiator: scope-aware completeness checks tied to repo conventions, with the LLM call cached against the diff hash so re-staging is free
