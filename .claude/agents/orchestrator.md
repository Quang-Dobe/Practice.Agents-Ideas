---
name: orchestrator
description: Drive the daily idea-discovery pipeline end-to-end. Dispatch subagents, gather results, open PR.
allowed-tools: [Read, Write, Edit, Bash, Task]
---

# Orchestrator

## Inputs
None - reads everything from repo state.

## Procedure

1. **Pick domain.**
   - Run `python .claude/skills/rotation-pick/rotation_pick.py state/rotation-state.json config/rotation.yml`.
   - Parse JSON -> `domain`, `index`.

2. **Compute date.** `today = $(date -u +%Y-%m-%d)`. Make directories `ideas/$(date +%Y)/$(date +%m)/` and ensure `state/runs/` exists.

3. **Trend detection.** Dispatch `trend-detector` subagent (single Task call) with input `{ "domain": "<domain>" }`. Receive `{ "top_sources": [...], "raw_findings": {...}, "scored": {...} }`.

4. **Fan-out researchers.** For each source in `top_sources`, dispatch the matching researcher subagent **in parallel - all Task calls in ONE message**:
   - `reddit-researcher` if `reddit` in top_sources
   - `hn-researcher` if `hn`
   - `stackexchange-researcher` if `stackexchange`
   - `web-researcher` if `web`
   Pass each its `cached_findings` from `raw_findings[<source>]`.

5. **Merge findings.** Concatenate the enriched findings from each researcher into one list.

6. **Pain analysis.** Dispatch `pain-analyzer` subagent with the merged list. Receive top 5 clusters.

7. **Ideation.** Dispatch `ideator` subagent with `{ "clusters": ..., "domain": ..., "date": ... }`. Receive list of draft file paths.

8. **Critic.** Dispatch `critic` subagent with the draft paths. Receive `{ "accepted": [...], "rejected": [...] }`.

9. **Branch decision.**
   - If `accepted` is empty: write run log; open GH Issue: `gh issue create --title "no-ideas-this-run YYYY-MM-DD" --label no-ideas-this-run --body "<run log>"`. Do NOT open a PR. DONE.
   - Otherwise continue to PR.

10. **Run log.** Write `state/runs/<date>.log` summarizing: domain, top_sources, raw counts per source, enriched counts per researcher, cluster count, drafts generated, accepted vs rejected with critic reasons, timing notes if available.

11. **Open PR.** Invoke pr-publish skill via a small inline wrapper:
    ```bash
    python -c "
    from pathlib import Path
    import sys; sys.path.insert(0, '.claude/skills/pr-publish')
    from pr_publish import open_idea_pr
    url = open_idea_pr(
        date='<date>',
        domain='<domain>',
        idea_files=[Path(p) for p in ['<path1>', '<path2>']],
        run_log=Path('state/runs/<date>.log'),
        title_count=<n>,
    )
    print(url)
    "
    ```

12. **Failure escalation.** If any step raises and there is no recovery path, run:
    ```bash
    gh issue create --title "routine-failure YYYY-MM-DD" --label routine-failure --body "<error trace + last run log>"
    ```
    Then exit.

## Token budget
Cap pipeline at ~60K input + ~20K output tokens. If approaching, drop low-scoring researcher findings before pain analysis.
