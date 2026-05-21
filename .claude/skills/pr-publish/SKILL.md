---
name: pr-publish
description: Create branch, commit idea MDs + run log, open auto-merge PR via gh CLI.
---

# pr-publish

## Inputs
- `date` (YYYY-MM-DD)
- `domain` (string)
- `idea_files` (list of Path)
- `run_log` (Path)
- `title_count` (int)

## Behavior
1. `git checkout -b routine/ideas/<date>`
2. `git add` idea MDs + run log
3. Commit
4. `git push -u origin <branch>`
5. `gh pr create` with labels `auto-merge`, `ideas`, `domain:<name>` and a body summarizing the run

## Pre-requisites
- `gh` CLI authenticated (via `GH_PAT` env var or `gh auth login`).
- `git` user.email + user.name configured.

## Tests
`pytest .claude/skills/pr-publish/tests/`
