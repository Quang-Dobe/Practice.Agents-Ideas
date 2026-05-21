# Idea Provider - Runbook

## How to read GH labels on issues / PRs

| Label | Where | Means |
|---|---|---|
| `routine-failure` | Issue | Pipeline crashed; rotation did NOT advance; check the issue body for stack trace. |
| `no-ideas-this-run` | Issue | Critic rejected everything OR no clusters surfaced; rotation did NOT advance. |
| `auto-merge-blocked` | Issue | `gh pr merge --auto` step failed (not the same as CI red). |
| `degraded-dedup` | PR | HF inference unavailable; Critic fell back to title-substring dedup. Manually skim `state/index.md` before merging if concerned. |
| `auto-merge` | PR | PR is eligible for auto-merge once required checks pass. |
| `ideas` | PR | Routine-authored idea PR. |
| `domain:<x>` | PR | Tags PR by domain that produced these ideas. |

## Common failures

### "PR opened but no email arrived"
- Check `notify-idea-email.yml` run in GH Actions tab.
- Most common cause: Gmail app password expired or revoked. Regenerate.

### "Rotation stuck on one domain"
- Means `on-merge-update-state.yml` is failing OR no merge has happened.
- Check workflow runs on `main` for that workflow name.

### "Same idea generated twice"
- Either dedup threshold too low (raise 0.85 -> 0.88 in `embedding-dedup` skill default), or
- `degraded-dedup` label was on the PR (HF was down -> title-substring missed it). Manually delete the duplicate file + revert the embedding line.

### "Routine cron didn't fire"
- Check Routine logs for the scheduled invocation. If never fired: check `routines/daily-idea-run.yml` `enabled: true`.

### "Format check fails on every PR"
- Probably the Ideator agent prompt drifted. Run `/regression-test-agents` to see if Critic is also degraded.

## Manual interventions

### Force-reject a duplicate idea after merge
```bash
git checkout main && git pull
# 1. Delete the idea MD
git rm ideas/YYYY/MM/<file>.md
# 2. Remove its embedding line from state/embeddings.jsonl
# (manually edit; vector lines are JSONL, find by `id` field)
# 3. Remove its row from state/index.md
git add state/embeddings.jsonl state/index.md
git commit -m "fix: remove duplicate idea <id>"
git push
```

### Skip the next scheduled run
Set `state/rotation-state.json` `last_run_at` to today's date and push. The cadence guard treats it as already run.

### Reset rotation
Set `last_index: -1` in `state/rotation-state.json`. Next run starts at index 0.
