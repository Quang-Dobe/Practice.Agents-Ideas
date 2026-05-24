# Claude Routine — daily-idea-run

This is the routine that puts the Idea Provider pipeline on autopilot. Create it at
[claude.ai/code/routines](https://claude.ai/code/routines) (or `/schedule` from a local
CLI). A routine runs autonomously with no human in the loop, so the prompt below is
written to be self-contained and explicit about the terminal outcomes.

## Setup (fill in the routine form)

| Field | Value |
|---|---|
| **Name** | `daily-idea-run` |
| **Repository** | `quang-dobe/practice.agents-ideas` (default branch) |
| **Model** | Claude Opus (latest) — multi-agent pipeline benefits from the strongest model |
| **Trigger** | Schedule → Daily at 09:00 (your local zone; converted to UTC automatically) |
| **Branch pushes** | Leave default (`claude/`-prefixed). `pr-publish` opens its own branch + PR. |
| **Connectors** | Remove all — the pipeline only needs shell, repo, and the env tokens below. |

### Environment

The pipeline calls public source APIs, the HuggingFace inference API, and (for web
research) arbitrary blog/forum pages. The **Default / Trusted** network policy does not
cover these, so attach an environment with **Custom** network access allowing at least:

- `www.reddit.com`, `reddit.com`
- `hn.algolia.com`, `news.ycombinator.com`
- `api.stackexchange.com`
- `huggingface.co`, `router.huggingface.co`, `api-inference.huggingface.co`

The **Web Researcher** fetches arbitrary URLs surfaced by web search, so use **Full**
network access if you want that source to work; otherwise the Trend Detector will simply
favor the API-backed sources and the run still succeeds.

Environment variables (secrets):

- `HF_INFERENCE_TOKEN` — embedding dedup. If absent/unreachable, the Critic falls back to
  title-substring dedup and labels the PR `degraded-dedup` (run still succeeds).
- `GH_PAT` — only if the cloud GitHub integration isn't already granting repo write for
  branches/PRs/issues.

## Routine prompt (paste into the "Instructions" box)

```text
Run the daily idea-discovery pipeline for this repository (the Idea Provider).
You are running autonomously on a daily schedule with no human review on the happy path.

Execute the /daily-idea-explore slash command and let it run to completion. That command
dispatches the orchestrator agent (.claude/agents/orchestrator.md), which is the single
source of truth for the pipeline: pick today's domain from rotation, run the Trend
Detector, fan out the picked researchers in parallel, cluster pain points, draft 1-3 idea
briefs, run the Critic (dedup + quality gate), then either open an auto-merge PR or open a
failure/no-ideas issue. Do not re-plan or reimplement the pipeline — just run the command
and let the agents do their work.

This run has exactly one of three acceptable terminal outcomes. Any of them is success:
  1. Critic accepts >=1 draft  -> a PR is opened with the idea MD(s) + run log, labeled
     `auto-merge`, `ideas`, and `domain:<x>`. GitHub Actions handle merge, state update,
     and email.
  2. No clusters surface OR Critic rejects everything -> open a `no-ideas-this-run` GitHub
     issue. Do NOT open a PR.
  3. The pipeline crashes with no recovery path -> open a `routine-failure` GitHub issue
     containing the error trace and the last run log.

Hard rules:
- Do NOT advance rotation state yourself. Rotation only advances post-merge, via the
  on-merge-update-state GitHub Action. A no-ideas or failure outcome must leave
  state/rotation-state.json untouched.
- A run log must be written to state/runs/<UTC-date>.log regardless of outcome.
- If HuggingFace embedding is unavailable, proceed with title-substring dedup and ensure
  the PR carries the `degraded-dedup` label; do not abort the run for this.
- Stay within the orchestrator's token budget (~60K in / ~20K out); drop low-scoring
  researcher findings before pain analysis if you approach it.

When finished, report the single resulting URL (the PR or the GitHub issue) and one line
on which outcome occurred and why.
```

## Notes

- The matching schedule/secrets/failure contract is also captured declaratively in
  `routines/daily-idea-run.yml`.
- To dry-run the pipeline without opening a PR, use `/daily-idea-explore --dry-run`
  (sources stubbed from `tests/fixtures/`) — see the design spec §15.
- Failure-response procedures (labels, stuck rotation, duplicate ideas) live in
  `docs/runbook.md`.
