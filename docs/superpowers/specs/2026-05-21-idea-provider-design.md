# Idea Provider — Design Spec

**Date:** 2026-05-21
**Status:** Draft (pending user review)
**Owner:** tdquangcr@gmail.com

## 1. Purpose

A scheduled, automated pipeline driven by a single slash command (`/daily-idea-explore`). Every day, Claude Routine (cloud) pulls the repo, executes the slash command, mines pain points from public sources (Reddit, HackerNews, Stack Exchange, web search), produces 1-3 software-product idea markdown files, and opens a PR. GitHub Actions auto-merges the PR (CI-gated) and emails the merged idea content to the owner.

No human-in-the-loop on the happy path. The agent pipeline (and CI) is the only quality gate.

## 2. Goals & non-goals

### Goals
- One slash command (`/daily-idea-explore`) is the only entry point — readable, version-controlled, testable.
- Daily idea discovery across rotating domains (fintech, legal, SMB, devtools) with zero manual work on the happy path.
- Structured idea briefs with problem evidence, target user, product sketch, why-now.
- Prevent duplicate ideas across runs via embedding similarity.
- Quality gate via Critic agent + CI (skill tests + format check); no human review.
- Daily email containing the new idea body.
- Every run auditable (logs, source links, agent decisions).

### Non-goals (v1)
- Validating ideas (no market sizing, LP tests, interviews).
- Multi-user / team workflow.
- Public publication.
- Idea lifecycle UI (just a `status` field in frontmatter).
- Real-time / streaming. Daily batch only.
- Human review step before merge.

## 3. End-to-end flow

```
Claude Routine cron (daily 09:00 UTC) — also manual trigger
   │
   │  pulls repo, executes:
   ▼
   /daily-idea-explore   (slash command in .claude/commands/)
   │
   ▼
Orchestrator (Claude agent)
   │  reads config/rotation.yml + state/rotation-state.json
   │  picks today's domain (fintech → legal → smb → devtools → ...)
   │
   ▼
Trend Detector subagent
   │  light headline scan across all 4 sources for the domain
   │  scores signal; picks top 1-2 sources
   │
   ▼ (parallel fan-out via Task tool, single message)
┌────────────┬────────────┬────────────┬────────────┐
│ Reddit     │ HN         │ StackEx    │ Web        │
│ Researcher │ Researcher │ Researcher │ Researcher │
│ (if picked)│ (if picked)│ (if picked)│ (if picked)│
└──────┬─────┴──────┬─────┴──────┬─────┴──────┬─────┘
       └────────────┴───────┬────┴────────────┘
                            ▼
              Pain Analyzer subagent
                 cluster raw findings, rank by frequency × intensity
                            │
                            ▼
              Ideator subagent
                 generate 1-3 draft idea briefs (full format)
                            │
                            ▼
              Critic subagent  ← LAST safety net (no human gate after this)
                 embedding-dedup vs state/embeddings.jsonl
                 quality-gate (rules + LLM judge)
                 reject / edit / accept
                            │
                            ▼
              PR Publisher (orchestrator)
                 commit idea MDs on branch `routine/ideas/YYYY-MM-DD`
                 open PR, label `auto-merge`
                            │
                            ▼
   GH Action: auto-approve-and-merge.yml
     trigger: pull_request opened with label `auto-merge`
     - waits for required CI checks (skill-tests + format-check) green
     - approves PR (GH bot review)
     - merges (squash)
                            │
                            ▼
   GH Action: on-merge-update-state.yml
     trigger: push to main with paths `ideas/**`
     - recompute embeddings for new idea MDs
     - append to state/embeddings.jsonl
     - update state/index.md
     - bump state/rotation-state.json
     - commit to main with message `[state] post-merge update for YYYY-MM-DD`
                            │
                            ▼
   GH Action: notify-idea-email.yml
     trigger: push to main with paths `ideas/**`
     - reads new idea MD file(s)
     - sends email to tdquangcr@gmail.com via SMTP
     - subject: "[ideas] YYYY-MM-DD — <domain> — <title>"
     - body: rendered idea MD (frontmatter stripped or formatted)
```

### Why this split (Routine + GH Actions)
- **Claude Routine (cloud):** owns scheduling + pulling repo + running `/daily-idea-explore` (multi-agent pipeline) + opening the PR. Routine is the agent runtime.
- **GitHub Actions:** owns three post-PR jobs (auto-merge, state update, email). Trigger off PR / push events. Stateless, declarative.

## 4. Slash command — entry point

`.claude/commands/daily-idea-explore.md`:

```markdown
---
description: Daily idea discovery — mines pain across rotating domains, drafts 1-3 idea briefs, opens auto-merge PR
allowed-tools: [Task, Bash, Read, Write, Edit, WebSearch, WebFetch]
---

Run the daily idea-discovery pipeline.

Steps:
1. Invoke the **rotation-pick** skill to determine today's domain.
2. Dispatch the **Trend Detector** subagent for the domain; receive top 1-2 source picks.
3. Fan out the picked **Researcher** subagents in parallel (single message, multiple Task tool calls).
4. Pass merged findings to the **Pain Analyzer** subagent.
5. Pass ranked clusters to the **Ideator** subagent; receive 1-3 idea drafts.
6. Pass drafts to the **Critic** subagent for dedup + quality gate.
7. If at least one draft passes Critic: invoke **pr-publish** skill to commit MDs and open PR with label `auto-merge`.
8. If no drafts pass: open a GH Issue with label `no-ideas-this-run`; do NOT open a PR; do NOT advance rotation.
9. Log run details to `state/runs/YYYY-MM-DD.log` and include in the PR.
```

This file is the SINGLE source of truth for what the daily routine does. Routines reference this slash command by name; pipeline structure changes by editing this one file (plus agents/skills it dispatches).

## 5. Domain rotation

`config/domains.yml`:
```yaml
fintech:
  reddit: [personalfinance, fintech, financialindependence]
  stackexchange: [money.stackexchange.com]
  hn_query: "fintech OR \"personal finance\" OR banking"
  web_seed: ["fintech pain points 2026", "personal finance frustrations"]
legal:
  reddit: [legaladvice, smallbusiness]
  stackexchange: [law.stackexchange.com]
  hn_query: "legal OR compliance OR contracts"
  web_seed: ["legal tech gaps", "compliance pain SMB"]
smb:
  reddit: [smallbusiness, Entrepreneur]
  stackexchange: [workplace.stackexchange.com]
  hn_query: "small business OR SMB"
  web_seed: ["small business operational pain"]
devtools:
  reddit: [programming, devops, ExperiencedDevs]
  stackexchange: [stackoverflow.com, softwareengineering.stackexchange.com]
  hn_query: "dev tools OR DX OR developer experience"
  web_seed: ["developer productivity 2026", "DX pain"]
```

`config/rotation.yml`:
```yaml
order: [fintech, legal, smb, devtools]
advance_on: post_merge          # bumped by on-merge-update-state.yml
cadence: daily
max_runs_per_week: 7
```

`state/rotation-state.json`:
```json
{ "last_index": 2, "last_run_at": "2026-05-21T09:00:00Z", "last_advance_at": "2026-05-20T09:14:32Z" }
```

## 6. Agents

| Agent | Type | Inputs | Outputs | Skills used |
|---|---|---|---|---|
| **Orchestrator** | main (driven by slash command) | rotation state, config | Dispatches subagents, opens PR | `rotation-pick`, `pr-publish` |
| **Trend Detector** | subagent | domain config | top 1-2 source picks + scores | `trend-scan` |
| **Reddit Researcher** | subagent | subreddit list | raw pain findings (quotes + URLs) | `reddit-search` |
| **HN Researcher** | subagent | HN query | raw pain findings | `hn-search` |
| **Stack Exchange Researcher** | subagent | SE site list | raw pain findings | `stackexchange-search` |
| **Web Researcher** | subagent | seed queries | raw pain findings | `web-research` |
| **Pain Analyzer** | subagent | merged findings | ranked clusters of pain points | `pain-clustering` |
| **Ideator** | subagent | top clusters | 1-3 draft idea briefs | `idea-drafting` |
| **Critic** | subagent | drafts + embedding store | accepted/edited drafts (LAST gate) | `embedding-dedup`, `quality-gate` |

### Dispatch pattern
- Researchers fan out in parallel — Task tool with N invocations in a single message.
- Analyzer → Ideator → Critic run sequentially.

## 7. Skills

`.claude/skills/<name>/`:

| Skill | Description |
|---|---|
| `rotation-pick` | Read state + config; return domain name + next-index. |
| `trend-scan` | Lightweight headline-only fetch across all sources for a domain; score signal. |
| `reddit-search` | Query specified subs (top/hot/new windows), extract complaint patterns. Reddit public JSON (no auth) for v1. |
| `hn-search` | Algolia API: search Ask HN + comments. |
| `stackexchange-search` | SE API 2.3: questions matching domain heuristics. |
| `web-research` | WebSearch + WebFetch broad pass; extract pain language. Page content summarized before reaching agent context (token cap). |
| `pain-clustering` | Group findings by theme; score by frequency × intensity; drop noise; output top N clusters. |
| `idea-drafting` | From a cluster → idea brief, verbatim source quotes. |
| `embedding-dedup` | Embed new idea title+summary via HF inference; cosine vs `state/embeddings.jsonl`; threshold suggested 0.85. |
| `quality-gate` | Rule checks (sections present, ≥2 source URLs, no hallucinated quotes via re-fetch) + LLM judge for novelty/coherence. |
| `pr-publish` | Format MDs, commit on branch, open PR via `gh` CLI, attach `auto-merge` label and run-summary body. |

## 8. Idea markdown format

`ideas/YYYY/MM/<YYYY-MM-DD>-<domain>-<short-slug>.md`:

```markdown
---
id: 2026-05-21-fintech-shared-bills-among-roommates
title: Shared-bills tracker for roommates with auto-Venmo splits
domain: fintech
date: 2026-05-21
sources:
  - reddit: https://reddit.com/r/personalfinance/comments/...
  - hn: https://news.ycombinator.com/item?id=...
status: proposed
tags: [splitwise-alt, p2p-payments, expense-tracking]
embedding_id: 2026-05-21-fintech-shared-bills-among-roommates
---

## Problem statement
> "Verbatim quote from source." — r/personalfinance

Description paragraph with frequency / intensity hints.

## Target user + domain
- **Who:** ...
- **Domain:** ...
- **Segment hint:** ...

## Proposed software concept
1-paragraph product sketch.

## Why-now + differentiation
- Tech enabler / regulatory shift
- Gap vs existing tools
- Differentiator
```

`status` enum: `proposed | building | dismissed | shipped`.

## 9. Storage layout (in repo)

```
repo/
├── .claude/
│   ├── commands/
│   │   └── daily-idea-explore.md       # slash command entry point
│   ├── agents/                          # 9 agent definitions
│   └── skills/                          # 11 skill packages
├── config/
│   ├── domains.yml
│   └── rotation.yml
├── state/
│   ├── rotation-state.json
│   ├── embeddings.jsonl                 # {id, title, vector[N]} per line
│   ├── index.md                         # human-readable title + 1-line summary
│   └── runs/
│       └── YYYY-MM-DD.log               # per-run audit log
├── ideas/
│   └── YYYY/MM/
│       └── *.md
├── routines/
│   └── daily-idea-run.yml               # Claude Routine schedule config; invokes /daily-idea-explore
├── .github/
│   └── workflows/
│       ├── auto-approve-and-merge.yml   # PR opened with label `auto-merge` → CI gate → merge
│       ├── on-merge-update-state.yml    # push to main paths `ideas/**` → embeddings + rotation bump
│       ├── notify-idea-email.yml        # push to main paths `ideas/**` → SMTP email of idea
│       └── skill-tests.yml              # CI: skill unit tests on PR
├── tests/
│   ├── fixtures/                        # cached source responses, sample drafts
│   └── ...
└── docs/
    └── superpowers/specs/2026-05-21-idea-provider-design.md
```

## 10. PR + merge lifecycle (no human gate)

| Event | Actor | Effect |
|---|---|---|
| Cron fires | Claude Routine | Pulls repo, executes `/daily-idea-explore`. |
| Pipeline produces MDs | Critic accepts ≥1 draft | `pr-publish` skill opens branch + commits idea MDs + run log. |
| PR opened with `auto-merge` label | GH | Triggers `auto-approve-and-merge.yml`. |
| CI runs | GH Actions | Runs `skill-tests.yml` against current code, plus format-check on new idea MDs (valid frontmatter, required sections present). |
| CI green | `auto-approve-and-merge.yml` | Approves PR (bot review), squash-merges to main, deletes branch. |
| CI red | `auto-approve-and-merge.yml` | Does NOT merge. Opens GH Issue with `auto-merge-blocked` label + CI log link. Manual triage. |
| Push to main (`ideas/**`) | GH | Fires both `on-merge-update-state.yml` + `notify-idea-email.yml`. |
| `on-merge-update-state.yml` | GH Actions | Recompute embeddings for new MDs → append to `state/embeddings.jsonl`. Update `state/index.md`. Bump `state/rotation-state.json`. Commit to main: `[state] post-merge update for YYYY-MM-DD`. |
| `notify-idea-email.yml` | GH Actions | Read new MD file(s) under `ideas/**`. Send email to `tdquangcr@gmail.com` via SMTP action (`dawidd6/action-send-mail@v3` or equivalent). Subject `[ideas] YYYY-MM-DD — <domain> — <title>`. Body: rendered MD (frontmatter stripped, sections preserved). |
| Critic rejects everything | Routine | No PR. Opens `no-ideas-this-run` GH Issue. Rotation does NOT advance. |
| Pipeline crash | Routine | Opens `routine-failure` GH Issue with stack trace. Rotation does NOT advance. |

## 11. Error handling

| Failure | Where | Handling |
|---|---|---|
| Source API down (429, timeout) | Researcher | Skill returns `{ findings: [], degraded: true, reason }`. Pipeline proceeds with remaining sources. If all sources fail → orchestrator aborts; opens `routine-failure` GH Issue. |
| Zero clusters above quality threshold | Pain Analyzer | Short-circuit. `no-ideas-this-run` issue. |
| Critic rejects all drafts | Critic | Same as above. |
| Embedding API failure (HF rate-limit / cold-start) | Critic | Fallback to title-substring dedup. PR opened with `degraded-dedup` label. CI still gates. |
| `gh` PR creation fails | PR Publisher | Routine logs error + opens `routine-failure` issue. |
| CI red (skill tests fail) | `auto-approve-and-merge.yml` | PR not merged. `auto-merge-blocked` issue opened. Rotation not advanced (no merge → no on-merge action). |
| Email send fails | `notify-idea-email.yml` | Job fails loudly (GH email notification on workflow failure). State already updated; you read the MD from repo. |
| Routine runtime crash | Routine | Built-in retry policy. Alert on 2nd consecutive failure. |

## 12. Observability

- **Per-run log:** `state/runs/YYYY-MM-DD.log` committed with the PR. Captures: domain, sources picked by Trend Detector, raw finding counts per source, cluster count, drafts generated, critic decisions per draft, timing per agent, embedding hit count.
- **PR body:** summary of the log — domain, sources used, accepted ideas with critic notes.
- **Failure issues:** GH Issues with `routine-failure` / `no-ideas-this-run` / `auto-merge-blocked` labels.
- **GH Actions tabs:** native CI history per workflow.

## 13. Secrets

**Claude usage:** all LLM work runs inside Claude Routine and is billed against the user's Claude Max x5 subscription. **No `ANTHROPIC_API_KEY` is provisioned anywhere** (no raw API consumption). Any future component that needs Claude must run inside Routine, not GH Actions.

| Secret | Where stored | Used by | Purpose |
|---|---|---|---|
| `HF_INFERENCE_TOKEN` | Routine + repo (Actions) | Critic skill, on-merge-update-state.yml | Embedding generation. |
| `GH_PAT` (fine-grained) | Routine | Orchestrator + pr-publish | Repo write: contents + PRs + issues. |
| `BOT_GH_PAT` (or default `GITHUB_TOKEN` with PR-approve permission) | Repo | auto-approve-and-merge.yml | Approve PR + merge. Note: a PR cannot be approved by its author; need a separate bot identity, OR use `GITHUB_TOKEN` with the right `pull-requests: write` permission. See §17 open question. |
| `SMTP_HOST`, `SMTP_PORT`, `SMTP_USER`, `SMTP_PASS` | Repo | notify-idea-email.yml | Send email via SMTP action. |
| `EMAIL_TO` | Repo variable | notify-idea-email.yml | Default `tdquangcr@gmail.com`. Variable, not secret. |
| `REDDIT_*` (optional) | Routine | reddit-search | Only if v1 switches from public JSON to PRAW. |

## 14. Cost & quota

**Claude:** $0 extra. All LLM work runs inside Claude Routine, billed against the user's existing Max x5 subscription. No Anthropic API key, no per-token charges.

**HF inference:** free tier, ~3-5 embeddings/day. Rate-limit / cold-start fallback already designed (title-substring dedup).

**GitHub Actions:** within free-tier minutes for personal repo (jobs are seconds-long: merge, state update, email).

**SMTP:** Gmail app password = free for personal volume (1 email/day).

**Quota considerations (Max x5 subscription):**
- ~6-8 agent invocations per run (4 researchers reduced to 1-2 by Trend Detector) × ~10K tokens average ≈ ~60-80K tokens/day. Well within Max x5 daily quota.
- Layer 2 regression runs are manual + infrequent.
- If quota hit (e.g., Layer 2 plus a heavy day): Routine retry/back-off; cron skips the day.

Mitigations baked in:
- `max_runs_per_week` config in `rotation.yml` (default 7).
- Trend Detector pre-pass cuts researcher count.
- Web Researcher summarizes pages before content reaches agent context (per-skill token cap).
- `no-ideas` short-circuit avoids late-stage token spend.

## 15. Testing

Three layers, all in scope for v1:

### Layer 1 — Skill unit tests (CI on every PR)
- Fixtures: `tests/fixtures/reddit-*.json`, `tests/fixtures/hn-*.json`, etc.
- Each skill asserts pure logic (parsing, clustering, ranking, dedup math).
- Workflow: `skill-tests.yml`. THIS is a required check for `auto-approve-and-merge.yml`.

### Layer 2 — Agent prompt regression
- Golden raw-findings JSON → Ideator → assert key fields present, no fabricated source URLs.
- Critic corpus: 20 known-good + 20 known-bad drafts → measure precision/recall.
- Runs inside Claude Routine as a separate slash command (`/regression-test-agents`), manually triggered. **Not** run from GH Actions, so it uses the Max x5 subscription (no API tokens).
- Fixtures live in `tests/fixtures/`; assertions live in `tests/regression/*.md` (skill that reads golden JSON, runs target agent, diffs against expected output).

### Layer 3 — End-to-end dry run
- `/daily-idea-explore --dry-run`: sources stubbed with cached fixtures, no PR opened.
- Weekly manual run OR before any change to orchestrator / critic / pr-publish.

### Format check (CI on PR with new idea MDs)
- `format-check.yml` (or job in `skill-tests.yml`): validates frontmatter, required sections, source URL count ≥2. Required check for auto-merge.

## 16. Manual trigger

- Routine supports its own manual-run mechanism: triggers `/daily-idea-explore` immediately.
- Manual run uses rotation as normal (no domain override). Same code path as scheduled run.

## 17. Open questions / deferred decisions

- **PR approval identity:** GH does not allow a PR's author to approve it. If Routine commits as one bot identity (`GH_PAT` owner), the auto-merge workflow must approve as a different identity (separate bot, or use `GITHUB_TOKEN` with `pull-requests: write` and the `auto_merge` API which doesn't require an approval review). Decide during impl.
- Embedding similarity threshold (suggested 0.85, tune on real data).
- `quality-gate` LLM judge prompt — drafted during implementation.
- HF inference fallback policy beyond title-substring (queue retry on next run vs accept-without-vector).
- Email body format: raw MD vs HTML-rendered MD. Default v1: plain MD with frontmatter stripped.
- Whether `routines/daily-idea-run.yml` references the slash command by file path or by registered name in Routine.

## 18. Pre-requisites

Before implementation begins:

- GitHub repo created (this directory needs `git init` + remote on GitHub).
- Claude Routine account / access; ability to: (a) pull the repo, (b) execute slash commands defined in `.claude/commands/`, (c) call out to embedding API, (d) push branches + open PRs via `gh` CLI or REST.
- Anthropic API key.
- HuggingFace inference token.
- SMTP credentials (Gmail app password works for personal use).
- `gh` CLI available inside Routine runtime.
- Initial commit on `main` with `config/`, `state/` (seeded empty), `.claude/`, `.github/workflows/` so Routine has a baseline.

## 19. Out of scope explicitly

- No UI for browsing ideas (GitHub repo + email IS the UI for v1).
- No idea-validation experiments.
- No non-English sources.
- No multi-tenant / auth.
- No human review step before merge.

## 20. Success criteria (when is v1 done?)

- A scheduled daily run executes `/daily-idea-explore`, opens a PR with 1-3 idea MDs from real sources.
- CI (skill tests + format check) gates PR auto-merge.
- On merge, `on-merge-update-state.yml` appends embeddings + bumps rotation correctly.
- On merge, `notify-idea-email.yml` sends an email to `tdquangcr@gmail.com` with idea content.
- Embedding dedup catches a deliberately duplicate idea on the next run (Critic rejects).
- A simulated API outage opens a `routine-failure` GH Issue without polluting state.
- A simulated CI-red change opens `auto-merge-blocked` and prevents merge.
- All Layer 1 skill tests pass in CI.
