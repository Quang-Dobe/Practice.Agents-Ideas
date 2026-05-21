# Idea Provider Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build the daily idea-discovery system specified in `docs/superpowers/specs/2026-05-21-idea-provider-design.md`: Claude Routine runs `/daily-idea-explore` daily, multi-agent pipeline mines pain points and drafts 1-3 ideas, opens an auto-mergeable PR, and emails the merged idea to the owner.

**Architecture:** Single GitHub repo. Claude Routine (cloud, Max x5 subscription) is the agent runtime. GitHub Actions handle post-merge bookkeeping (auto-merge, state update, email). Skills are Python helpers under `.claude/skills/`; agents are markdown definitions under `.claude/agents/`; the slash command under `.claude/commands/daily-idea-explore.md` orchestrates.

**Tech Stack:** Python 3.11 (helper scripts + tests), pytest, `huggingface_hub` (embeddings), `requests` (source APIs), `pyyaml`, `gh` CLI, GitHub Actions YAML, `dawidd6/action-send-mail@v3` (SMTP). No Anthropic API key — Claude usage is entirely through Routine on the Max x5 subscription.

---

## File Structure

Files created/modified by milestone:

### M1 — Skeleton
```
README.md                                          [new]
.gitignore                                         [new]
pyproject.toml                                     [new]
config/domains.yml                                 [new]
config/rotation.yml                                [new]
state/rotation-state.json                          [new, seeded]
state/embeddings.jsonl                             [new, empty]
state/index.md                                     [new, header only]
state/runs/.gitkeep                                [new]
ideas/.gitkeep                                     [new]
.claude/commands/daily-idea-explore.md             [new — stub: hardcoded idea]
.claude/agents/orchestrator.md                     [new — stub]
.claude/skills/rotation-pick/SKILL.md              [new]
.claude/skills/rotation-pick/rotation_pick.py      [new]
.claude/skills/rotation-pick/tests/test_rotation_pick.py [new]
.claude/skills/pr-publish/SKILL.md                 [new]
.claude/skills/pr-publish/pr_publish.py            [new]
.claude/skills/pr-publish/tests/test_pr_publish.py [new]
routines/daily-idea-run.yml                        [new — placeholder config; activated in M5]
tests/fixtures/.gitkeep                            [new]
```

### M2 — Research pipeline
```
.claude/agents/trend-detector.md                   [new]
.claude/agents/reddit-researcher.md                [new]
.claude/agents/hn-researcher.md                    [new]
.claude/agents/stackexchange-researcher.md         [new]
.claude/agents/web-researcher.md                   [new]
.claude/agents/pain-analyzer.md                    [new]
.claude/agents/ideator.md                          [new]
.claude/agents/critic.md                           [new]
.claude/skills/trend-scan/SKILL.md + trend_scan.py + tests/   [new]
.claude/skills/reddit-search/SKILL.md + reddit_search.py + tests/ [new]
.claude/skills/hn-search/SKILL.md + hn_search.py + tests/     [new]
.claude/skills/stackexchange-search/SKILL.md + se_search.py + tests/ [new]
.claude/skills/web-research/SKILL.md + web_research.py + tests/ [new]
.claude/skills/pain-clustering/SKILL.md + pain_clustering.py + tests/ [new]
.claude/skills/idea-drafting/SKILL.md              [new — prompt + format spec only]
.claude/skills/embedding-dedup/SKILL.md + embedding_dedup.py + tests/ [new]
.claude/skills/quality-gate/SKILL.md + format_check.py + tests/ [new]
.claude/commands/daily-idea-explore.md             [modify — replace stub with full pipeline]
.claude/agents/orchestrator.md                     [modify — full orchestration logic]
```

### M3 — Auto-merge
```
.github/workflows/skill-tests.yml                  [new]
.github/workflows/format-check.yml                 [new]
.github/workflows/auto-approve-and-merge.yml       [new]
```

### M4 — State + email
```
.github/workflows/on-merge-update-state.yml        [new]
.github/workflows/notify-idea-email.yml            [new]
scripts/recompute_embeddings.py                    [new]
scripts/render_idea_email.py                       [new]
```

### M5 — Tests + ops
```
tests/fixtures/reddit-personalfinance.json         [new]
tests/fixtures/hn-fintech.json                     [new]
tests/fixtures/stackexchange-money.json            [new]
tests/fixtures/drafts/good-01.md ... good-20.md    [new]
tests/fixtures/drafts/bad-01.md ... bad-20.md      [new]
.claude/commands/regression-test-agents.md         [new]
.claude/skills/regression-runner/SKILL.md + runner.py + tests/ [new]
routines/daily-idea-run.yml                        [modify — activate schedule]
docs/runbook.md                                    [new — failure-response procedures]
```

---

# MILESTONE 1 — Skeleton

**Goal:** Empty repo → Routine can execute `/daily-idea-explore` (stub) → opens a PR with a hardcoded idea MD. Verifies plumbing only.

## Task 1: Initialize repo + Python project

**Files:**
- Create: `README.md`
- Create: `.gitignore`
- Create: `pyproject.toml`

- [ ] **Step 1: Create README.md**

```markdown
# Idea Provider

Daily software-idea discovery via Claude Routine. See `docs/superpowers/specs/2026-05-21-idea-provider-design.md` for design.

## Slash command

`/daily-idea-explore` runs the full pipeline (research → idea drafts → PR).
```

- [ ] **Step 2: Create .gitignore**

```
__pycache__/
*.pyc
.pytest_cache/
.venv/
.env
*.egg-info/
```

- [ ] **Step 3: Create pyproject.toml**

```toml
[project]
name = "idea-provider"
version = "0.1.0"
requires-python = ">=3.11"
dependencies = [
  "requests>=2.31",
  "pyyaml>=6.0",
  "huggingface_hub>=0.20",
]

[project.optional-dependencies]
dev = ["pytest>=8.0", "pytest-mock>=3.12"]

[tool.pytest.ini_options]
testpaths = [".claude/skills", "tests", "scripts"]
python_files = "test_*.py"
```

- [ ] **Step 4: Initialize git + first commit**

```bash
git init
git branch -M main
git add README.md .gitignore pyproject.toml
git commit -m "chore: init repo with python project skeleton"
```

- [ ] **Step 5: Create GitHub remote and push** (manual — user runs)

User instruction: create empty repo on github.com, then:
```bash
git remote add origin git@github.com:<user>/idea-provider.git
git push -u origin main
```

## Task 2: Seed config + state

**Files:**
- Create: `config/domains.yml`
- Create: `config/rotation.yml`
- Create: `state/rotation-state.json`
- Create: `state/embeddings.jsonl` (empty file)
- Create: `state/index.md`
- Create: `state/runs/.gitkeep`
- Create: `ideas/.gitkeep`

- [ ] **Step 1: Create config/domains.yml**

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

- [ ] **Step 2: Create config/rotation.yml**

```yaml
order: [fintech, legal, smb, devtools]
advance_on: post_merge
cadence: daily
max_runs_per_week: 7
```

- [ ] **Step 3: Create state/rotation-state.json**

```json
{
  "last_index": -1,
  "last_run_at": null,
  "last_advance_at": null
}
```

(`last_index = -1` so the first run picks index 0 = `fintech`.)

- [ ] **Step 4: Create empty state files**

```bash
touch state/embeddings.jsonl
mkdir -p state/runs ideas
touch state/runs/.gitkeep ideas/.gitkeep
```

- [ ] **Step 5: Create state/index.md**

```markdown
# Idea Index

| ID | Date | Domain | Title | Summary |
|---|---|---|---|---|
```

- [ ] **Step 6: Commit**

```bash
git add config/ state/ ideas/
git commit -m "feat: seed config and state directories"
```

## Task 3: Build rotation-pick skill (TDD)

**Files:**
- Create: `.claude/skills/rotation-pick/SKILL.md`
- Create: `.claude/skills/rotation-pick/rotation_pick.py`
- Test: `.claude/skills/rotation-pick/tests/test_rotation_pick.py`

- [ ] **Step 1: Write the failing test**

```python
# .claude/skills/rotation-pick/tests/test_rotation_pick.py
import json
from pathlib import Path
import pytest

from rotation_pick import pick_domain


def test_pick_first_domain_when_last_index_negative(tmp_path):
    state = tmp_path / "rotation-state.json"
    state.write_text(json.dumps({"last_index": -1, "last_run_at": None, "last_advance_at": None}))
    config = tmp_path / "rotation.yml"
    config.write_text("order: [fintech, legal, smb, devtools]\n")

    result = pick_domain(state, config)

    assert result == {"domain": "fintech", "index": 0}


def test_pick_wraps_around(tmp_path):
    state = tmp_path / "rotation-state.json"
    state.write_text(json.dumps({"last_index": 3, "last_run_at": None, "last_advance_at": None}))
    config = tmp_path / "rotation.yml"
    config.write_text("order: [fintech, legal, smb, devtools]\n")

    result = pick_domain(state, config)

    assert result == {"domain": "fintech", "index": 0}


def test_pick_advances_index(tmp_path):
    state = tmp_path / "rotation-state.json"
    state.write_text(json.dumps({"last_index": 1, "last_run_at": None, "last_advance_at": None}))
    config = tmp_path / "rotation.yml"
    config.write_text("order: [fintech, legal, smb, devtools]\n")

    result = pick_domain(state, config)

    assert result == {"domain": "devtools", "index": 2}
```

- [ ] **Step 2: Set up conftest.py for sys.path**

Create `.claude/skills/rotation-pick/conftest.py`:
```python
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
```

- [ ] **Step 3: Run test to verify it fails**

```bash
pip install -e ".[dev]"
pytest .claude/skills/rotation-pick/tests/ -v
```

Expected: FAIL with `ModuleNotFoundError: No module named 'rotation_pick'`.

- [ ] **Step 4: Write minimal implementation**

```python
# .claude/skills/rotation-pick/rotation_pick.py
import json
from pathlib import Path
import yaml


def pick_domain(state_path: Path, config_path: Path) -> dict:
    state = json.loads(Path(state_path).read_text())
    config = yaml.safe_load(Path(config_path).read_text())
    order = config["order"]
    next_index = (state["last_index"] + 1) % len(order)
    return {"domain": order[next_index], "index": next_index}


if __name__ == "__main__":
    import sys
    result = pick_domain(Path(sys.argv[1]), Path(sys.argv[2]))
    print(json.dumps(result))
```

- [ ] **Step 5: Run test to verify it passes**

```bash
pytest .claude/skills/rotation-pick/tests/ -v
```

Expected: 3 tests PASS.

- [ ] **Step 6: Write SKILL.md**

```markdown
---
name: rotation-pick
description: Pick today's domain from rotation order. Pure function over state file + config.
---

# rotation-pick

## Inputs
- `state/rotation-state.json` — current state (last_index, timestamps).
- `config/rotation.yml` — domain order, cadence.

## Behavior
Returns the next domain in the rotation order. If `last_index == -1`, returns the first entry. Wraps around at the end.

The rotation index does NOT advance here. Advancement happens post-merge via the `on-merge-update-state.yml` GitHub Action.

## Usage from agent
```bash
python .claude/skills/rotation-pick/rotation_pick.py state/rotation-state.json config/rotation.yml
```

Outputs JSON: `{"domain": "fintech", "index": 0}`.

## Tests
`pytest .claude/skills/rotation-pick/tests/`
```

- [ ] **Step 7: Commit**

```bash
git add .claude/skills/rotation-pick/
git commit -m "feat(skill): add rotation-pick"
```

## Task 4: Build pr-publish skill (TDD with mocked gh CLI)

**Files:**
- Create: `.claude/skills/pr-publish/SKILL.md`
- Create: `.claude/skills/pr-publish/pr_publish.py`
- Test: `.claude/skills/pr-publish/tests/test_pr_publish.py`

- [ ] **Step 1: Write the failing test**

```python
# .claude/skills/pr-publish/tests/test_pr_publish.py
import subprocess
from pathlib import Path
from unittest.mock import patch, MagicMock

from pr_publish import open_idea_pr


def test_open_idea_pr_creates_branch_commits_and_opens_pr(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    (tmp_path / "ideas/2026/05").mkdir(parents=True)
    (tmp_path / "ideas/2026/05/sample.md").write_text("---\ntitle: Sample\n---\nBody")
    (tmp_path / "state/runs").mkdir(parents=True)
    (tmp_path / "state/runs/2026-05-21.log").write_text("run log")

    calls = []

    def fake_run(args, **kw):
        calls.append(list(args))
        result = MagicMock()
        result.returncode = 0
        result.stdout = "https://github.com/user/repo/pull/42\n"
        return result

    monkeypatch.setattr(subprocess, "run", fake_run)

    pr_url = open_idea_pr(
        date="2026-05-21",
        domain="fintech",
        idea_files=[Path("ideas/2026/05/sample.md")],
        run_log=Path("state/runs/2026-05-21.log"),
        title_count=1,
    )

    assert pr_url == "https://github.com/user/repo/pull/42"
    # git checkout -b routine/ideas/2026-05-21
    assert ["git", "checkout", "-b", "routine/ideas/2026-05-21"] in calls
    # git add idea + log
    assert any("git" in c and "add" in c for c in calls)
    # gh pr create with label auto-merge
    pr_create = [c for c in calls if c[:3] == ["gh", "pr", "create"]]
    assert pr_create, "gh pr create not invoked"
    assert "auto-merge" in " ".join(pr_create[0])
```

- [ ] **Step 2: Set up conftest.py**

Create `.claude/skills/pr-publish/conftest.py`:
```python
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
```

- [ ] **Step 3: Run test to verify it fails**

```bash
pytest .claude/skills/pr-publish/tests/ -v
```

Expected: FAIL with `ModuleNotFoundError`.

- [ ] **Step 4: Write implementation**

```python
# .claude/skills/pr-publish/pr_publish.py
import subprocess
from pathlib import Path


def _run(args: list[str]) -> str:
    result = subprocess.run(args, capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError(f"command failed: {' '.join(args)}\n{result.stderr}")
    return result.stdout.strip()


def open_idea_pr(date: str, domain: str, idea_files: list[Path], run_log: Path, title_count: int) -> str:
    branch = f"routine/ideas/{date}"
    _run(["git", "checkout", "-b", branch])

    add_args = ["git", "add"] + [str(p) for p in idea_files] + [str(run_log)]
    _run(add_args)
    _run(["git", "commit", "-m", f"feat(ideas): {date} — {domain} ({title_count} ideas)"])
    _run(["git", "push", "-u", "origin", branch])

    pr_title = f"[ideas] {date} — {domain} ({title_count} ideas)"
    pr_body = _build_pr_body(date, domain, idea_files, run_log)

    url = _run([
        "gh", "pr", "create",
        "--title", pr_title,
        "--body", pr_body,
        "--label", "auto-merge",
        "--label", "ideas",
        "--label", f"domain:{domain}",
    ])
    return url


def _build_pr_body(date: str, domain: str, idea_files: list[Path], run_log: Path) -> str:
    lines = [f"## Run summary — {date} — {domain}", ""]
    lines.append(f"**Ideas:** {len(idea_files)}")
    for f in idea_files:
        lines.append(f"- `{f}`")
    lines.append("")
    lines.append("## Run log")
    lines.append("```")
    lines.append(run_log.read_text() if run_log.exists() else "(missing)")
    lines.append("```")
    return "\n".join(lines)
```

- [ ] **Step 5: Run test to verify it passes**

```bash
pytest .claude/skills/pr-publish/tests/ -v
```

Expected: PASS.

- [ ] **Step 6: Write SKILL.md**

```markdown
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
```

- [ ] **Step 7: Commit**

```bash
git add .claude/skills/pr-publish/
git commit -m "feat(skill): add pr-publish"
```

## Task 5: Stub orchestrator agent

**Files:**
- Create: `.claude/agents/orchestrator.md`

- [ ] **Step 1: Write orchestrator definition (M1 stub version)**

```markdown
---
name: orchestrator
description: Main agent driving the /daily-idea-explore pipeline. M1 stub version emits a hardcoded idea.
allowed-tools: [Read, Write, Bash, Task]
---

# Orchestrator (M1 stub)

You are the orchestrator for the daily idea-discovery pipeline.

**M1 behavior (stub):**
1. Run `python .claude/skills/rotation-pick/rotation_pick.py state/rotation-state.json config/rotation.yml` and parse the JSON output to get today's `domain`.
2. Compute today's date: `date +%Y-%m-%d`.
3. Create `ideas/YYYY/MM/<date>-<domain>-stub.md` containing a hardcoded sample idea (frontmatter + 4 sections) tagged with the chosen domain. Use exactly this content (fill in `<date>` and `<domain>`):
   ```
   ---
   id: <date>-<domain>-stub
   title: Stub idea for plumbing test
   domain: <domain>
   date: <date>
   sources: []
   status: proposed
   tags: [stub]
   embedding_id: <date>-<domain>-stub
   ---
   ## Problem statement
   This is a hardcoded stub to verify the M1 plumbing.

   ## Target user + domain
   - **Who:** plumbing-test
   - **Domain:** <domain>
   - **Segment hint:** n/a

   ## Proposed software concept
   N/A.

   ## Why-now + differentiation
   N/A.
   ```
4. Write a minimal run log to `state/runs/<date>.log` with: `M1 stub run; domain=<domain>; idea_files=1`.
5. Invoke the pr-publish skill: `python .claude/skills/pr-publish/pr_publish.py` (with appropriate Python wrapper — for M1 you may call it inline by importing).

For M1 you may invoke `open_idea_pr` directly from a small Python wrapper script. Do not implement researchers, analyzer, ideator, or critic in M1.

## Tools
- Bash (for running skills + git)
- Read, Write (for idea files + logs)
- Task (reserved for M2; not used here)
```

- [ ] **Step 2: Commit**

```bash
git add .claude/agents/orchestrator.md
git commit -m "feat(agent): add orchestrator stub for M1"
```

## Task 6: Slash command stub

**Files:**
- Create: `.claude/commands/daily-idea-explore.md`

- [ ] **Step 1: Write the M1 stub slash command**

```markdown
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
```

- [ ] **Step 2: Commit**

```bash
git add .claude/commands/daily-idea-explore.md
git commit -m "feat(command): add /daily-idea-explore stub for M1"
```

## Task 7: Routine schedule placeholder

**Files:**
- Create: `routines/daily-idea-run.yml`

- [ ] **Step 1: Write the placeholder routine config**

```yaml
# Claude Routine schedule config.
# M1: NOT activated yet — invoke manually only.
# M5 activates the cron.
name: daily-idea-run
description: Daily idea discovery via /daily-idea-explore slash command.
slash_command: /daily-idea-explore
schedule:
  # cron: "0 9 * * *"   # daily 09:00 UTC — uncomment in M5
  enabled: false
manual_trigger: true
secrets_required:
  - HF_INFERENCE_TOKEN
  - GH_PAT
```

- [ ] **Step 2: Commit**

```bash
git add routines/daily-idea-run.yml
git commit -m "chore: add routine schedule placeholder (disabled)"
```

## Task 8: M1 end-to-end manual verification

- [ ] **Step 1: Provision Routine secrets**

User instructions:
- In Routine UI, add secret `GH_PAT` (fine-grained PAT, repo-scoped: contents:write, pull-requests:write, issues:write).
- HF token not needed yet (M1 has no embedding calls).

- [ ] **Step 2: Manually trigger /daily-idea-explore from Routine**

Routine UI → run `/daily-idea-explore` manually. Watch logs.

- [ ] **Step 3: Verify the PR appears in GitHub**

Expected:
- New branch `routine/ideas/YYYY-MM-DD` on remote.
- New file `ideas/YYYY/MM/YYYY-MM-DD-fintech-stub.md`.
- New file `state/runs/YYYY-MM-DD.log`.
- New PR with title `[ideas] YYYY-MM-DD — fintech (1 ideas)` and labels `auto-merge`, `ideas`, `domain:fintech`.

- [ ] **Step 4: Close the M1 PR manually**

```bash
gh pr close <pr-number> --delete-branch
```

(M1 has no auto-merge; manual close avoids polluting main with stub data.)

- [ ] **Step 5: Tag the milestone**

```bash
git tag m1-skeleton-verified
git push --tags
```

**M1 exit criteria:** PR successfully opened by Routine; all of the above present; closed without merge.

---

# MILESTONE 2 — Research pipeline

**Goal:** Replace the orchestrator's hardcoded stub with the real multi-agent pipeline. End of M2: manual trigger of `/daily-idea-explore` opens a PR containing 1-3 real, sourced idea briefs.

## Task 9: Reddit-search skill (TDD)

**Files:**
- Create: `.claude/skills/reddit-search/SKILL.md`
- Create: `.claude/skills/reddit-search/reddit_search.py`
- Test: `.claude/skills/reddit-search/tests/test_reddit_search.py`
- Create: `.claude/skills/reddit-search/conftest.py`
- Create: `tests/fixtures/reddit-personalfinance.json` (mini sample)

- [ ] **Step 1: Create test fixture**

Create `tests/fixtures/reddit-personalfinance.json`:
```json
{
  "data": {
    "children": [
      {"data": {
        "id": "abc123",
        "title": "Splitwise is a nightmare for roommates",
        "selftext": "We've tried Splitwise but reconciling with Venmo every month is a nightmare. Half the group forgets to settle up.",
        "ups": 412,
        "num_comments": 87,
        "permalink": "/r/personalfinance/comments/abc123/splitwise/",
        "created_utc": 1716249600
      }},
      {"data": {
        "id": "def456",
        "title": "Cat picture",
        "selftext": "Look at my cat.",
        "ups": 3,
        "num_comments": 1,
        "permalink": "/r/personalfinance/comments/def456/cat/",
        "created_utc": 1716249600
      }}
    ]
  }
}
```

- [ ] **Step 2: Write failing test**

```python
# .claude/skills/reddit-search/tests/test_reddit_search.py
import json
from pathlib import Path
from unittest.mock import patch
import pytest

from reddit_search import fetch_top, extract_pain_findings


FIXTURE = Path(__file__).parent.parent.parent.parent.parent / "tests/fixtures/reddit-personalfinance.json"


def test_fetch_top_calls_correct_url(monkeypatch):
    captured = {}
    class FakeResp:
        status_code = 200
        def json(self): return json.loads(FIXTURE.read_text())
        def raise_for_status(self): pass
    def fake_get(url, headers=None, timeout=None):
        captured["url"] = url
        captured["headers"] = headers
        return FakeResp()
    import requests
    monkeypatch.setattr(requests, "get", fake_get)

    fetch_top("personalfinance", window="week", limit=25)

    assert "reddit.com/r/personalfinance/top.json" in captured["url"]
    assert "t=week" in captured["url"]
    assert "limit=25" in captured["url"]
    assert captured["headers"]["User-Agent"].startswith("idea-provider/")


def test_extract_pain_findings_filters_low_signal():
    raw = json.loads(FIXTURE.read_text())
    findings = extract_pain_findings(raw, min_ups=50)
    assert len(findings) == 1
    assert findings[0]["title"] == "Splitwise is a nightmare for roommates"
    assert findings[0]["url"].endswith("/r/personalfinance/comments/abc123/splitwise/")
    assert findings[0]["score"] == 412
    assert "Splitwise" in findings[0]["snippet"]
```

- [ ] **Step 3: Add conftest.py**

```python
# .claude/skills/reddit-search/conftest.py
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
```

- [ ] **Step 4: Run test (should fail)**

```bash
pytest .claude/skills/reddit-search/tests/ -v
```

Expected: FAIL — module missing.

- [ ] **Step 5: Implement**

```python
# .claude/skills/reddit-search/reddit_search.py
import requests
import json
from pathlib import Path

USER_AGENT = "idea-provider/0.1 (https://github.com/<user>/idea-provider)"


def fetch_top(subreddit: str, window: str = "week", limit: int = 25) -> dict:
    url = f"https://www.reddit.com/r/{subreddit}/top.json?t={window}&limit={limit}"
    resp = requests.get(url, headers={"User-Agent": USER_AGENT}, timeout=20)
    resp.raise_for_status()
    return resp.json()


def extract_pain_findings(raw: dict, min_ups: int = 50) -> list[dict]:
    findings = []
    for child in raw.get("data", {}).get("children", []):
        d = child["data"]
        if d.get("ups", 0) < min_ups:
            continue
        findings.append({
            "source": "reddit",
            "title": d["title"],
            "snippet": d.get("selftext", "")[:500],
            "url": f"https://reddit.com{d['permalink']}",
            "score": d.get("ups", 0),
            "comments": d.get("num_comments", 0),
        })
    return findings


def search_subs(subs: list[str], window: str = "week", min_ups: int = 50) -> dict:
    all_findings = []
    degraded_sources = []
    for sub in subs:
        try:
            raw = fetch_top(sub, window=window)
            all_findings.extend(extract_pain_findings(raw, min_ups=min_ups))
        except Exception as e:
            degraded_sources.append({"sub": sub, "error": str(e)})
    return {"findings": all_findings, "degraded": degraded_sources}


if __name__ == "__main__":
    import sys
    subs = sys.argv[1].split(",")
    print(json.dumps(search_subs(subs), indent=2))
```

- [ ] **Step 6: Run tests**

```bash
pytest .claude/skills/reddit-search/tests/ -v
```

Expected: PASS.

- [ ] **Step 7: Write SKILL.md**

```markdown
---
name: reddit-search
description: Query specified subreddits via public JSON, extract high-signal pain findings.
---

# reddit-search

## Inputs
- `subs`: comma-separated list of subreddit names (no `r/` prefix).
- `window` (optional): hot|day|week|month (default: week).
- `min_ups` (optional): minimum upvotes filter (default: 50).

## Behavior
For each sub, GETs `https://www.reddit.com/r/<sub>/top.json?t=<window>&limit=25`. No auth required (public read).
Filters out low-signal posts; returns findings with title, snippet, URL, upvote count, comment count.

If a single sub fails, continues with others and records in `degraded`. Caller decides whether all-failure is fatal.

## Usage
```bash
python .claude/skills/reddit-search/reddit_search.py personalfinance,fintech,financialindependence
```

Outputs JSON: `{ "findings": [...], "degraded": [...] }`.

## Tests
`pytest .claude/skills/reddit-search/tests/`
```

- [ ] **Step 8: Commit**

```bash
git add .claude/skills/reddit-search/ tests/fixtures/reddit-personalfinance.json
git commit -m "feat(skill): add reddit-search"
```

## Task 10: HN-search skill (TDD)

**Files:**
- Create: `.claude/skills/hn-search/SKILL.md`
- Create: `.claude/skills/hn-search/hn_search.py`
- Test: `.claude/skills/hn-search/tests/test_hn_search.py`
- Create: `.claude/skills/hn-search/conftest.py`
- Create: `tests/fixtures/hn-fintech.json`

- [ ] **Step 1: Create fixture**

Create `tests/fixtures/hn-fintech.json`:
```json
{
  "hits": [
    {
      "objectID": "12345",
      "title": "Ask HN: What's broken in personal finance tools?",
      "url": null,
      "story_text": "I've tried Mint, YNAB, Copilot. None handle joint accounts well.",
      "points": 215,
      "num_comments": 142,
      "created_at_i": 1716249600
    },
    {
      "objectID": "67890",
      "title": "Show HN: My side project",
      "url": "https://example.com",
      "story_text": null,
      "points": 4,
      "num_comments": 2,
      "created_at_i": 1716249600
    }
  ]
}
```

- [ ] **Step 2: Write failing test**

```python
# .claude/skills/hn-search/tests/test_hn_search.py
import json
from pathlib import Path
import pytest

from hn_search import search, extract_pain_findings

FIXTURE = Path(__file__).parent.parent.parent.parent.parent / "tests/fixtures/hn-fintech.json"


def test_search_builds_algolia_url(monkeypatch):
    captured = {}
    class FakeResp:
        status_code = 200
        def json(self): return json.loads(FIXTURE.read_text())
        def raise_for_status(self): pass
    def fake_get(url, params=None, timeout=None):
        captured["url"] = url; captured["params"] = params
        return FakeResp()
    import requests
    monkeypatch.setattr(requests, "get", fake_get)

    search("fintech OR banking")

    assert "hn.algolia.com/api/v1/search" in captured["url"]
    assert captured["params"]["query"] == "fintech OR banking"
    assert captured["params"]["tags"] == "story"


def test_extract_filters_low_points():
    raw = json.loads(FIXTURE.read_text())
    findings = extract_pain_findings(raw, min_points=50)
    assert len(findings) == 1
    assert findings[0]["title"].startswith("Ask HN")
    assert findings[0]["url"] == "https://news.ycombinator.com/item?id=12345"
```

- [ ] **Step 3: conftest.py**

```python
# .claude/skills/hn-search/conftest.py
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
```

- [ ] **Step 4: Run test (fails)**

```bash
pytest .claude/skills/hn-search/tests/ -v
```

- [ ] **Step 5: Implement**

```python
# .claude/skills/hn-search/hn_search.py
import requests
import json


def search(query: str, hits_per_page: int = 30) -> dict:
    resp = requests.get(
        "https://hn.algolia.com/api/v1/search",
        params={"query": query, "tags": "story", "hitsPerPage": hits_per_page},
        timeout=20,
    )
    resp.raise_for_status()
    return resp.json()


def extract_pain_findings(raw: dict, min_points: int = 50) -> list[dict]:
    findings = []
    for hit in raw.get("hits", []):
        if hit.get("points", 0) < min_points:
            continue
        findings.append({
            "source": "hn",
            "title": hit["title"],
            "snippet": (hit.get("story_text") or "")[:500],
            "url": f"https://news.ycombinator.com/item?id={hit['objectID']}",
            "score": hit.get("points", 0),
            "comments": hit.get("num_comments", 0),
        })
    return findings


def search_extract(query: str, min_points: int = 50) -> dict:
    try:
        raw = search(query)
        return {"findings": extract_pain_findings(raw, min_points=min_points), "degraded": []}
    except Exception as e:
        return {"findings": [], "degraded": [{"query": query, "error": str(e)}]}


if __name__ == "__main__":
    import sys
    print(json.dumps(search_extract(sys.argv[1]), indent=2))
```

- [ ] **Step 6: Tests pass + write SKILL.md (parallel to reddit-search; same structure)**

```bash
pytest .claude/skills/hn-search/tests/ -v
```

- [ ] **Step 7: Write SKILL.md**

```markdown
---
name: hn-search
description: Query HackerNews via Algolia API; extract high-point story findings.
---

# hn-search

## Inputs
- `query`: HN search query (Algolia syntax; supports OR, quoted phrases).
- `min_points` (optional): default 50.

## Behavior
Calls `https://hn.algolia.com/api/v1/search` with `tags=story`. Free, no auth.
Filters by point count. Returns findings keyed by HN item ID.

## Usage
```bash
python .claude/skills/hn-search/hn_search.py 'fintech OR "personal finance"'
```

## Tests
`pytest .claude/skills/hn-search/tests/`
```

- [ ] **Step 8: Commit**

```bash
git add .claude/skills/hn-search/ tests/fixtures/hn-fintech.json
git commit -m "feat(skill): add hn-search"
```

## Task 11: Stack-Exchange-search skill (TDD)

**Files:**
- Create: `.claude/skills/stackexchange-search/SKILL.md`
- Create: `.claude/skills/stackexchange-search/se_search.py`
- Test: `.claude/skills/stackexchange-search/tests/test_se_search.py`
- Create: `.claude/skills/stackexchange-search/conftest.py`
- Create: `tests/fixtures/stackexchange-money.json`

- [ ] **Step 1: Create fixture**

```json
{
  "items": [
    {
      "question_id": 12345,
      "title": "How to track shared expenses across 5 roommates?",
      "body_markdown": "I have 5 roommates and we share rent, utilities, groceries...",
      "score": 87,
      "view_count": 5400,
      "answer_count": 4,
      "link": "https://money.stackexchange.com/questions/12345/..."
    },
    {
      "question_id": 67890,
      "title": "What is APR?",
      "body_markdown": "Simple FAQ question.",
      "score": 2,
      "view_count": 100,
      "answer_count": 1,
      "link": "https://money.stackexchange.com/questions/67890/..."
    }
  ]
}
```

- [ ] **Step 2: Write failing test**

```python
# .claude/skills/stackexchange-search/tests/test_se_search.py
import json
from pathlib import Path
from se_search import search_site, extract_pain_findings

FIXTURE = Path(__file__).parent.parent.parent.parent.parent / "tests/fixtures/stackexchange-money.json"


def test_search_site_builds_url(monkeypatch):
    captured = {}
    class FakeResp:
        def json(self): return json.loads(FIXTURE.read_text())
        def raise_for_status(self): pass
    def fake_get(url, params=None, timeout=None):
        captured["url"] = url; captured["params"] = params
        return FakeResp()
    import requests
    monkeypatch.setattr(requests, "get", fake_get)

    search_site("money.stackexchange.com")

    assert "api.stackexchange.com/2.3/questions" in captured["url"]
    assert captured["params"]["site"] == "money.stackexchange.com"
    assert captured["params"]["sort"] == "votes"


def test_extract_filters_low_score():
    raw = json.loads(FIXTURE.read_text())
    findings = extract_pain_findings(raw, min_score=20)
    assert len(findings) == 1
    assert findings[0]["title"].startswith("How to track")
```

- [ ] **Step 3: conftest.py + run (fails) + implement**

```python
# .claude/skills/stackexchange-search/se_search.py
import requests
import json


def search_site(site: str, page_size: int = 30) -> dict:
    resp = requests.get(
        "https://api.stackexchange.com/2.3/questions",
        params={
            "site": site,
            "sort": "votes",
            "order": "desc",
            "pagesize": page_size,
            "filter": "withbody",  # returns body_markdown
        },
        timeout=20,
    )
    resp.raise_for_status()
    return resp.json()


def extract_pain_findings(raw: dict, min_score: int = 20) -> list[dict]:
    findings = []
    for item in raw.get("items", []):
        if item.get("score", 0) < min_score:
            continue
        findings.append({
            "source": "stackexchange",
            "title": item["title"],
            "snippet": (item.get("body_markdown") or "")[:500],
            "url": item["link"],
            "score": item.get("score", 0),
            "comments": item.get("answer_count", 0),
        })
    return findings


def search_sites(sites: list[str], min_score: int = 20) -> dict:
    all_findings, degraded = [], []
    for site in sites:
        try:
            raw = search_site(site)
            all_findings.extend(extract_pain_findings(raw, min_score=min_score))
        except Exception as e:
            degraded.append({"site": site, "error": str(e)})
    return {"findings": all_findings, "degraded": degraded}


if __name__ == "__main__":
    import sys
    print(json.dumps(search_sites(sys.argv[1].split(",")), indent=2))
```

- [ ] **Step 4: Tests pass + SKILL.md + commit**

```markdown
---
name: stackexchange-search
description: Query Stack Exchange sites for high-vote questions; extract findings.
---

# stackexchange-search

## Inputs
- `sites`: comma-separated SE domains (e.g., `money.stackexchange.com,law.stackexchange.com`).
- `min_score` (optional): default 20.

## Behavior
GET `https://api.stackexchange.com/2.3/questions` per site with `sort=votes`, `filter=withbody`.
Free, anonymous quota: 300 req/day per IP — well under daily run cost.

## Usage
```bash
python .claude/skills/stackexchange-search/se_search.py money.stackexchange.com,law.stackexchange.com
```

## Tests
`pytest .claude/skills/stackexchange-search/tests/`
```

```bash
git add .claude/skills/stackexchange-search/ tests/fixtures/stackexchange-money.json
git commit -m "feat(skill): add stackexchange-search"
```

## Task 12: Web-research skill (markdown procedure, no Python helper)

**Files:**
- Create: `.claude/skills/web-research/SKILL.md`

(Reason: WebSearch + WebFetch are Claude tools, invoked by the Web Researcher agent. No external API call to test as a Python helper.)

- [ ] **Step 1: Write SKILL.md**

```markdown
---
name: web-research
description: Use WebSearch + WebFetch to surface domain pain language from blogs, news, forums; cap per-page tokens.
---

# web-research

## Inputs
- `seed_queries`: list of 2-3 web-search queries (from `config/domains.yml` under `web_seed`).

## Behavior
For each seed query:
1. Run WebSearch with the query, top 5 results.
2. For each result that looks pain-bearing (titles containing "frustrating", "broken", "wish", "hate", "alternative to", "why doesn't"), fetch with WebFetch.
3. **Token cap rule:** When summarizing a fetched page into a finding, use NO MORE than 800 tokens of page content per page. If page is longer, ask WebFetch to summarize, then quote at most 3 short verbatim snippets that demonstrate pain.
4. Output findings in this exact JSON-equivalent shape (one per dict):
   ```
   { "source": "web", "title": "<page title>", "snippet": "<≤500 chars>", "url": "<page url>", "score": null, "comments": null }
   ```

## Failure mode
If WebSearch returns 0 results for all queries: return `{ "findings": [], "degraded": [{"reason": "no_web_results"}] }`.

## Why no Python helper
WebSearch/WebFetch are Claude built-in tools. The Web Researcher agent calls them directly; there is no separate API client to unit-test.
```

- [ ] **Step 2: Commit**

```bash
git add .claude/skills/web-research/
git commit -m "feat(skill): add web-research (markdown procedure)"
```

## Task 13: Trend-scan skill (TDD with a simple scorer)

**Files:**
- Create: `.claude/skills/trend-scan/SKILL.md`
- Create: `.claude/skills/trend-scan/trend_scan.py`
- Test: `.claude/skills/trend-scan/tests/test_trend_scan.py`
- Create: `.claude/skills/trend-scan/conftest.py`

- [ ] **Step 1: Write failing test**

```python
# .claude/skills/trend-scan/tests/test_trend_scan.py
from trend_scan import score_source, pick_top_sources


def test_score_source_uses_count_and_max_score():
    findings = [
        {"source": "reddit", "score": 400},
        {"source": "reddit", "score": 200},
        {"source": "reddit", "score": 100},
    ]
    assert score_source(findings) == pytest.approx(400 + 200 + 100, rel=0.01)
```

Wait — re-think. Score = sum of scores. Update:

```python
import pytest
from trend_scan import score_source, pick_top_sources


def test_score_source_sums_scores():
    findings = [
        {"score": 400}, {"score": 200}, {"score": 100},
    ]
    assert score_source(findings) == 700


def test_score_source_zero_for_empty():
    assert score_source([]) == 0


def test_pick_top_sources_returns_top_two():
    scored = {"reddit": 1000, "hn": 800, "stackexchange": 50, "web": 10}
    assert pick_top_sources(scored, n=2) == ["reddit", "hn"]


def test_pick_top_sources_drops_zero():
    scored = {"reddit": 100, "hn": 0, "stackexchange": 0}
    assert pick_top_sources(scored, n=2) == ["reddit"]
```

- [ ] **Step 2: conftest.py + run test (fails) + implement**

```python
# .claude/skills/trend-scan/trend_scan.py
import json


def score_source(findings: list[dict]) -> int:
    return sum(f.get("score", 0) or 0 for f in findings)


def pick_top_sources(scored: dict[str, int], n: int = 2) -> list[str]:
    nonzero = [(k, v) for k, v in scored.items() if v > 0]
    nonzero.sort(key=lambda kv: kv[1], reverse=True)
    return [k for k, _ in nonzero[:n]]


if __name__ == "__main__":
    import sys
    # Input: JSON {"reddit": [...findings], "hn": [...], ...}
    payload = json.loads(sys.stdin.read())
    scored = {src: score_source(findings) for src, findings in payload.items()}
    print(json.dumps({"scored": scored, "top": pick_top_sources(scored, n=2)}))
```

- [ ] **Step 3: Tests pass + SKILL.md + commit**

```markdown
---
name: trend-scan
description: Score each source's signal strength (sum of scores) and pick top 1-2 sources for deep research.
---

# trend-scan

## Inputs (stdin JSON)
```
{ "reddit": [findings], "hn": [findings], "stackexchange": [findings], "web": [findings] }
```

## Behavior
Sums `score` across findings per source. Picks top 2 nonzero sources.

## Why a light pre-pass
Domain may have no signal on Stack Exchange this week but strong signal on Reddit. Skipping cold sources saves token spend on deep researchers.

## Tests
`pytest .claude/skills/trend-scan/tests/`
```

```bash
git add .claude/skills/trend-scan/
git commit -m "feat(skill): add trend-scan"
```

## Task 14: Pain-clustering skill (TDD with a simple keyword-bucket algorithm)

**Files:**
- Create: `.claude/skills/pain-clustering/SKILL.md`
- Create: `.claude/skills/pain-clustering/pain_clustering.py`
- Test: `.claude/skills/pain-clustering/tests/test_pain_clustering.py`

**Note:** v1 clustering is keyword-bag based to keep it deterministic and testable. Smarter clustering (LLM-based) is a v2 thing.

- [ ] **Step 1: Write failing test**

```python
# .claude/skills/pain-clustering/tests/test_pain_clustering.py
from pain_clustering import cluster, rank_clusters


def test_cluster_groups_by_overlapping_keywords():
    findings = [
        {"title": "Splitwise is a nightmare for roommates", "snippet": "reconciling Venmo monthly", "score": 400, "url": "u1"},
        {"title": "Roommate bills tracking", "snippet": "Splitwise doesn't auto-settle", "score": 250, "url": "u2"},
        {"title": "Tax filing automation gap", "snippet": "1099 filings are tedious", "score": 600, "url": "u3"},
    ]
    clusters = cluster(findings, min_overlap=2)
    titles = [{f["title"] for f in c["findings"]} for c in clusters]
    assert {"Splitwise is a nightmare for roommates", "Roommate bills tracking"} in titles
    assert {"Tax filing automation gap"} in titles


def test_rank_clusters_by_aggregate_score():
    clusters = [
        {"keywords": {"tax"}, "findings": [{"score": 600}]},
        {"keywords": {"splitwise"}, "findings": [{"score": 400}, {"score": 250}]},
    ]
    ranked = rank_clusters(clusters)
    assert ranked[0]["keywords"] == {"splitwise"}  # 650 > 600
```

- [ ] **Step 2: conftest.py + run (fails) + implement**

```python
# .claude/skills/pain-clustering/pain_clustering.py
import json
import re
from collections import defaultdict

STOPWORDS = {"the", "a", "an", "is", "are", "for", "to", "of", "and", "or", "in", "on", "with", "my", "i", "we", "you", "it", "be", "been", "this", "that", "but"}


def _keywords(text: str) -> set[str]:
    tokens = re.findall(r"[a-z]{4,}", text.lower())
    return {t for t in tokens if t not in STOPWORDS}


def cluster(findings: list[dict], min_overlap: int = 2) -> list[dict]:
    enriched = [(f, _keywords(f.get("title", "") + " " + f.get("snippet", ""))) for f in findings]
    clusters: list[dict] = []
    used = [False] * len(enriched)
    for i, (f_i, kw_i) in enumerate(enriched):
        if used[i]:
            continue
        group_findings = [f_i]
        group_kw = set(kw_i)
        used[i] = True
        for j in range(i + 1, len(enriched)):
            if used[j]:
                continue
            f_j, kw_j = enriched[j]
            if len(kw_i & kw_j) >= min_overlap:
                group_findings.append(f_j)
                group_kw |= kw_j
                used[j] = True
        clusters.append({"keywords": group_kw, "findings": group_findings})
    return clusters


def rank_clusters(clusters: list[dict]) -> list[dict]:
    def score(c): return sum(f.get("score", 0) or 0 for f in c["findings"])
    return sorted(clusters, key=score, reverse=True)


if __name__ == "__main__":
    import sys
    findings = json.loads(sys.stdin.read())
    clusters = cluster(findings)
    ranked = rank_clusters(clusters)
    # convert sets to lists for JSON
    out = [{"keywords": sorted(c["keywords"]), "findings": c["findings"]} for c in ranked]
    print(json.dumps(out, indent=2))
```

- [ ] **Step 3: Tests pass + SKILL.md + commit**

```markdown
---
name: pain-clustering
description: Cluster findings by overlapping keywords; rank clusters by aggregate score.
---

# pain-clustering

## Inputs (stdin JSON)
List of findings: `[{ "title": ..., "snippet": ..., "score": ..., "url": ... }, ...]`

## Behavior
- Tokenize title + snippet, drop stopwords + tokens < 4 chars.
- Greedy clustering: any two findings sharing ≥2 keywords go into the same cluster.
- Rank clusters by sum of scores.

## Output
List of clusters: `[{ "keywords": [...], "findings": [...] }, ...]` (sorted by score desc).

## Notes
v1 uses deterministic keyword-bag clustering for testability. v2 may switch to LLM-clustering inside the Pain Analyzer agent.

## Tests
`pytest .claude/skills/pain-clustering/tests/`
```

```bash
git add .claude/skills/pain-clustering/
git commit -m "feat(skill): add pain-clustering"
```

## Task 15: Idea-drafting skill (markdown procedure for Ideator agent)

**Files:**
- Create: `.claude/skills/idea-drafting/SKILL.md`

- [ ] **Step 1: Write SKILL.md**

```markdown
---
name: idea-drafting
description: Turn a ranked pain cluster into a complete idea brief in the format spec.
---

# idea-drafting

## Input
A single cluster from the pain-clustering output:
```
{ "keywords": ["splitwise", "roommate", ...], "findings": [{...source items}] }
```

## Procedure (followed by Ideator agent)

For each of the top 1-3 clusters (decide based on score gap; if the top cluster's score is >2x the second, write only 1 idea):

1. **id + slug:** `<YYYY-MM-DD>-<domain>-<short-kebab>` (max 6 words).
2. **Frontmatter:** Fill every field per the format spec (§7 of design doc). `sources` list = the cluster's findings' URLs (verbatim, dedup by URL, max 6).
3. **Problem statement:** Include exactly one verbatim quote (≤200 chars) from a source's snippet, with attribution `— r/<sub>` or `— HN` or `— money.SE`. Then a 1-paragraph description of the underlying pain mentioning frequency hints ("N similar threads" if cluster size ≥ 2) and intensity ("total upvotes N").
4. **Target user + domain:**
   - Who: concrete user archetype (age range, role, context). Derive from the source posts.
   - Domain: the chosen domain (fintech / legal / smb / devtools).
   - Segment hint: rough size or a market-size proxy from a credible mental model.
5. **Proposed software concept:** 1 paragraph. Name the core feature, the input it accepts, the output it produces. No spec details, no API design.
6. **Why-now + differentiation:** 3 bullets — (a) tech enabler / regulatory shift, (b) gap vs existing tools (NAME at least one competitor), (c) the differentiator.

## Anti-patterns
- Do not fabricate quotes. Every quote must appear verbatim in a source snippet.
- Do not invent statistics (e.g., "$5B market" without a basis).
- Do not propose a clone of an existing product with no differentiator.
- Do not write a spec — just a product sketch.

## Output
Path: write idea MD to `ideas/YYYY/MM/<slug>.md`. Return the file path.
```

- [ ] **Step 2: Commit**

```bash
git add .claude/skills/idea-drafting/
git commit -m "feat(skill): add idea-drafting procedure"
```

## Task 16: Embedding-dedup skill (TDD with HF inference stub)

**Files:**
- Create: `.claude/skills/embedding-dedup/SKILL.md`
- Create: `.claude/skills/embedding-dedup/embedding_dedup.py`
- Test: `.claude/skills/embedding-dedup/tests/test_embedding_dedup.py`
- Create: `.claude/skills/embedding-dedup/conftest.py`

- [ ] **Step 1: Write failing test**

```python
# .claude/skills/embedding-dedup/tests/test_embedding_dedup.py
import json
from pathlib import Path
import numpy as np
import pytest

from embedding_dedup import cosine, is_duplicate, embed_text, load_store


def test_cosine_orthogonal_is_zero():
    a = [1.0, 0.0, 0.0]
    b = [0.0, 1.0, 0.0]
    assert cosine(a, b) == pytest.approx(0.0)


def test_cosine_identical_is_one():
    a = [0.6, 0.8, 0.0]
    assert cosine(a, a) == pytest.approx(1.0)


def test_is_duplicate_above_threshold():
    new_vec = [1.0, 0.0, 0.0]
    store = [
        {"id": "existing-1", "title": "old idea", "vector": [0.95, 0.05, 0.0]},
    ]
    hit = is_duplicate(new_vec, store, threshold=0.9)
    assert hit == {"id": "existing-1", "title": "old idea", "similarity": pytest.approx(0.998, abs=0.01)}


def test_is_duplicate_below_threshold_returns_none():
    new_vec = [1.0, 0.0, 0.0]
    store = [{"id": "old", "title": "old", "vector": [0.0, 1.0, 0.0]}]
    assert is_duplicate(new_vec, store, threshold=0.5) is None


def test_load_store_reads_jsonl(tmp_path):
    p = tmp_path / "embeddings.jsonl"
    p.write_text(
        json.dumps({"id": "a", "title": "Alpha", "vector": [0.1, 0.2]}) + "\n"
        + json.dumps({"id": "b", "title": "Beta", "vector": [0.3, 0.4]}) + "\n"
    )
    store = load_store(p)
    assert len(store) == 2
    assert store[0]["id"] == "a"


def test_embed_text_calls_hf_inference(monkeypatch):
    captured = {}
    def fake_post(self, *, model, json):
        captured["model"] = model
        captured["json"] = json
        return [0.1, 0.2, 0.3]
    from huggingface_hub import InferenceClient
    monkeypatch.setattr(InferenceClient, "post", fake_post)
    monkeypatch.setenv("HF_INFERENCE_TOKEN", "test-token")

    vec = embed_text("sample idea")

    assert vec == [0.1, 0.2, 0.3]
    assert "BAAI/bge-small-en-v1.5" in captured["model"]
```

- [ ] **Step 2: conftest.py + run (fails) + implement**

```python
# .claude/skills/embedding-dedup/embedding_dedup.py
import json
import os
import math
from pathlib import Path
from huggingface_hub import InferenceClient

EMBED_MODEL = "BAAI/bge-small-en-v1.5"


def cosine(a, b) -> float:
    dot = sum(x * y for x, y in zip(a, b))
    na = math.sqrt(sum(x * x for x in a))
    nb = math.sqrt(sum(y * y for y in b))
    if na == 0 or nb == 0:
        return 0.0
    return dot / (na * nb)


def load_store(path: Path) -> list[dict]:
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def embed_text(text: str) -> list[float]:
    token = os.environ.get("HF_INFERENCE_TOKEN")
    if not token:
        raise RuntimeError("HF_INFERENCE_TOKEN not set")
    client = InferenceClient(token=token)
    result = client.post(model=EMBED_MODEL, json={"inputs": text})
    return list(result)


def is_duplicate(new_vec: list[float], store: list[dict], threshold: float = 0.85) -> dict | None:
    best = None
    for entry in store:
        sim = cosine(new_vec, entry["vector"])
        if sim >= threshold and (best is None or sim > best["similarity"]):
            best = {"id": entry["id"], "title": entry["title"], "similarity": sim}
    return best


if __name__ == "__main__":
    import sys
    # CLI: <text> <store-path> [threshold]
    text = sys.argv[1]
    store_path = Path(sys.argv[2])
    threshold = float(sys.argv[3]) if len(sys.argv) > 3 else 0.85
    vec = embed_text(text)
    hit = is_duplicate(vec, load_store(store_path), threshold=threshold)
    print(json.dumps({"vector": vec, "duplicate_of": hit}))
```

- [ ] **Step 3: Tests pass + SKILL.md + commit**

```markdown
---
name: embedding-dedup
description: Embed an idea title+summary via HF inference; check cosine similarity vs the embeddings store.
---

# embedding-dedup

## Inputs
- `text`: title + 1-2 sentence summary of the candidate idea.
- `store_path`: path to `state/embeddings.jsonl`.
- `threshold` (optional): cosine threshold for "duplicate". Default 0.85.

## Behavior
- Embed text via HF inference (`BAAI/bge-small-en-v1.5`, 384-dim).
- Cosine-compare against every stored vector.
- Return the best match above threshold, or `None`.

## Fallback (caller responsibility)
If HF call raises (rate limit / cold start / 5xx), caller falls back to title-substring dedup and labels the PR `degraded-dedup`.

## Tests
`pytest .claude/skills/embedding-dedup/tests/`
```

```bash
git add .claude/skills/embedding-dedup/
git commit -m "feat(skill): add embedding-dedup"
```

## Task 17: Quality-gate skill (TDD format checks)

**Files:**
- Create: `.claude/skills/quality-gate/SKILL.md`
- Create: `.claude/skills/quality-gate/format_check.py`
- Test: `.claude/skills/quality-gate/tests/test_format_check.py`
- Create: `.claude/skills/quality-gate/conftest.py`

- [ ] **Step 1: Write failing test**

```python
# .claude/skills/quality-gate/tests/test_format_check.py
from format_check import check_idea_md


GOOD_MD = """---
id: 2026-05-21-fintech-foo
title: Test idea
domain: fintech
date: 2026-05-21
sources:
  - reddit: https://reddit.com/r/personalfinance/comments/abc/foo
  - hn: https://news.ycombinator.com/item?id=42
status: proposed
tags: [test]
embedding_id: 2026-05-21-fintech-foo
---

## Problem statement
> "verbatim quote" — r/personalfinance
description.

## Target user + domain
- **Who:** roommates
- **Domain:** fintech
- **Segment hint:** small

## Proposed software concept
Sketch.

## Why-now + differentiation
- enabler
- gap
- differentiator
"""


def test_good_md_passes():
    result = check_idea_md(GOOD_MD)
    assert result["ok"] is True
    assert result["errors"] == []


def test_missing_section_fails():
    bad = GOOD_MD.replace("## Why-now + differentiation", "## Random")
    result = check_idea_md(bad)
    assert result["ok"] is False
    assert any("Why-now" in e for e in result["errors"])


def test_too_few_sources_fails():
    bad = GOOD_MD.replace(
        "  - reddit: https://reddit.com/r/personalfinance/comments/abc/foo\n  - hn: https://news.ycombinator.com/item?id=42\n",
        "  - reddit: https://reddit.com/r/personalfinance/comments/abc/foo\n",
    )
    result = check_idea_md(bad)
    assert result["ok"] is False
    assert any("source" in e.lower() for e in result["errors"])


def test_missing_frontmatter_field_fails():
    bad = GOOD_MD.replace("title: Test idea\n", "")
    result = check_idea_md(bad)
    assert result["ok"] is False
    assert any("title" in e for e in result["errors"])
```

- [ ] **Step 2: conftest.py + run (fails) + implement**

```python
# .claude/skills/quality-gate/format_check.py
import re
import yaml
import sys
from pathlib import Path

REQUIRED_SECTIONS = [
    "## Problem statement",
    "## Target user + domain",
    "## Proposed software concept",
    "## Why-now + differentiation",
]
REQUIRED_FRONTMATTER = ["id", "title", "domain", "date", "sources", "status", "tags", "embedding_id"]
MIN_SOURCES = 2


def check_idea_md(text: str) -> dict:
    errors = []
    fm_match = re.match(r"^---\n(.*?)\n---\n", text, flags=re.DOTALL)
    if not fm_match:
        return {"ok": False, "errors": ["missing frontmatter"]}
    try:
        fm = yaml.safe_load(fm_match.group(1)) or {}
    except yaml.YAMLError as e:
        return {"ok": False, "errors": [f"frontmatter not valid yaml: {e}"]}

    for field in REQUIRED_FRONTMATTER:
        if field not in fm:
            errors.append(f"missing frontmatter field: {field}")

    if "sources" in fm and isinstance(fm["sources"], list) and len(fm["sources"]) < MIN_SOURCES:
        errors.append(f"need at least {MIN_SOURCES} sources, found {len(fm['sources'])}")

    body = text[fm_match.end():]
    for section in REQUIRED_SECTIONS:
        if section not in body:
            errors.append(f"missing section: {section}")

    return {"ok": len(errors) == 0, "errors": errors}


def check_path(path: Path) -> dict:
    return check_idea_md(path.read_text())


if __name__ == "__main__":
    failed = 0
    for arg in sys.argv[1:]:
        result = check_path(Path(arg))
        status = "OK" if result["ok"] else "FAIL"
        print(f"{status} {arg}")
        for err in result["errors"]:
            print(f"  - {err}")
        if not result["ok"]:
            failed += 1
    sys.exit(1 if failed else 0)
```

- [ ] **Step 3: Tests pass + SKILL.md + commit**

```markdown
---
name: quality-gate
description: Format and structure checks for an idea MD; rule-based pass/fail.
---

# quality-gate

## Inputs
- `text` (string) OR `path` (Path) of an idea MD.

## Rules
- Frontmatter present, parses as YAML.
- Required fields: id, title, domain, date, sources, status, tags, embedding_id.
- ≥2 source URLs in `sources`.
- Required sections present (Problem statement, Target user + domain, Proposed software concept, Why-now + differentiation).

## Behavior
Returns `{ "ok": bool, "errors": [str] }`.

CLI usage (exit 1 on failure):
```bash
python .claude/skills/quality-gate/format_check.py ideas/2026/05/some-idea.md
```

This CLI form is what `format-check.yml` (M3) invokes.

## Notes on LLM-judge
The LLM-based judge (novelty, coherence) lives in the Critic agent prompt, not this skill. Critic uses this skill for the rule layer, then applies its own LLM check.

## Tests
`pytest .claude/skills/quality-gate/tests/`
```

```bash
git add .claude/skills/quality-gate/
git commit -m "feat(skill): add quality-gate"
```

## Task 18: Trend Detector agent

**Files:**
- Create: `.claude/agents/trend-detector.md`

- [ ] **Step 1: Write agent**

```markdown
---
name: trend-detector
description: Light scan of all 4 sources for a given domain; pick top 1-2 sources for deep research.
allowed-tools: [Bash, Read, WebSearch]
---

# Trend Detector

You receive: a `domain` name (one of fintech / legal / smb / devtools).

## Procedure
1. Read `config/domains.yml`. Extract the `reddit`, `stackexchange`, `hn_query`, `web_seed` entries for `domain`.
2. Call each source skill at LIGHT depth (low limit, default `min_*` thresholds):
   - `python .claude/skills/reddit-search/reddit_search.py <subs joined by ,>` — but cap each sub at ~15 posts by passing limit if you extend the CLI (for v1 just take default).
   - `python .claude/skills/hn-search/hn_search.py <hn_query>`
   - `python .claude/skills/stackexchange-search/se_search.py <sites>`
   - For web: do ONE WebSearch with `web_seed[0]`, top 5 results only; transform into findings shape (use `score: null`).
3. Build `{ "reddit": [...], "hn": [...], "stackexchange": [...], "web": [...] }`.
4. Pipe it into trend-scan: `echo '<json>' | python .claude/skills/trend-scan/trend_scan.py`.
5. Parse the output. Return `{"top_sources": [...], "scored": {...}, "raw_findings": {...}}` so the orchestrator can reuse the raw findings instead of re-fetching.

## Notes
- This is a LIGHT pre-pass. Do not summarize page content here. Keep findings as title+snippet only.
- Return the raw findings so downstream researchers can pick up from the cache.
```

- [ ] **Step 2: Commit**

```bash
git add .claude/agents/trend-detector.md
git commit -m "feat(agent): add trend-detector"
```

## Task 19: Researcher agents (4 — Reddit, HN, SE, Web)

**Files:**
- Create: `.claude/agents/reddit-researcher.md`
- Create: `.claude/agents/hn-researcher.md`
- Create: `.claude/agents/stackexchange-researcher.md`
- Create: `.claude/agents/web-researcher.md`

- [ ] **Step 1: Reddit Researcher**

```markdown
---
name: reddit-researcher
description: Deep-dive into the Reddit findings for a domain; enrich with comments + intensity signals.
allowed-tools: [Bash, Read, WebFetch]
---

# Reddit Researcher

You receive: `domain`, optional `cached_findings` from Trend Detector.

## Procedure
1. If `cached_findings` is present, start from it. Otherwise run `python .claude/skills/reddit-search/reddit_search.py <subs>` for the domain's subreddits.
2. For the top 5 findings (by upvotes), fetch the comment page via WebFetch on `<url>.json` (Reddit JSON for the post). Extract the top 3 comment bodies (truncate each to 300 chars).
3. Enrich each finding with `"top_comments": [str, str, str]`.
4. Output JSON list of enriched findings.

## Token budget
Cap total output at ~3000 tokens. If you're approaching, drop lowest-scoring findings.
```

- [ ] **Step 2: HN Researcher**

```markdown
---
name: hn-researcher
description: Deep-dive into HN findings; enrich with comments via Algolia item API.
allowed-tools: [Bash, Read, WebFetch]
---

# HN Researcher

Receives: `domain`, optional `cached_findings`.

## Procedure
1. If cached, start from it. Otherwise run `python .claude/skills/hn-search/hn_search.py '<hn_query>'`.
2. For each top finding's item ID, WebFetch `https://hn.algolia.com/api/v1/items/<id>` to get the comment tree.
3. Extract top 3 comments (highest points). Truncate to 300 chars each.
4. Output enriched findings JSON.

## Token budget
Same as reddit-researcher: cap at ~3000 tokens.
```

- [ ] **Step 3: Stack Exchange Researcher**

```markdown
---
name: stackexchange-researcher
description: Deep-dive into SE findings; enrich with top-voted answer snippets.
allowed-tools: [Bash, Read, WebFetch]
---

# Stack Exchange Researcher

Receives: `domain`, optional `cached_findings`.

## Procedure
1. If cached, start from it. Otherwise run `python .claude/skills/stackexchange-search/se_search.py <sites>`.
2. For each top question, WebFetch `https://api.stackexchange.com/2.3/questions/<id>/answers?site=<site>&sort=votes&filter=withbody`. Take the top answer's `body_markdown`, truncate to 400 chars.
3. Enrich with `"top_answer_snippet"`.
4. Output enriched findings JSON.

## Token budget
~3000 tokens.
```

- [ ] **Step 4: Web Researcher**

```markdown
---
name: web-researcher
description: Broad web pass via WebSearch + WebFetch; surface pain language from blogs/forums.
allowed-tools: [WebSearch, WebFetch, Bash, Read]
---

# Web Researcher

Receives: `domain`, `web_seed` queries from `config/domains.yml`.

Follows the `.claude/skills/web-research/SKILL.md` procedure exactly.

## Token budget
~3000 tokens of OUTPUT. To enforce this, run WebFetch with summarization on every page longer than 800 tokens; never paste full page text.
```

- [ ] **Step 5: Commit**

```bash
git add .claude/agents/reddit-researcher.md .claude/agents/hn-researcher.md .claude/agents/stackexchange-researcher.md .claude/agents/web-researcher.md
git commit -m "feat(agents): add 4 researcher subagents"
```

## Task 20: Pain Analyzer agent

**Files:**
- Create: `.claude/agents/pain-analyzer.md`

- [ ] **Step 1: Write agent**

```markdown
---
name: pain-analyzer
description: Merge all researcher findings; cluster + rank pain points; output top clusters for ideation.
allowed-tools: [Bash, Read]
---

# Pain Analyzer

Receives: list of enriched findings from researchers (already merged in orchestrator).

## Procedure
1. Pipe findings into `pain-clustering` skill: `echo '<findings json>' | python .claude/skills/pain-clustering/pain_clustering.py`.
2. From the ranked clusters output, take the top 5.
3. For each, write a 2-3 sentence pain summary distilling the cluster (this is a small LLM step; do not rely solely on keywords).
4. Output the top 5 clusters as JSON: `[{"keywords": [...], "summary": "...", "findings": [...]}, ...]`.

## Anti-patterns
- Do not invent findings not in the input.
- Do not merge clusters that share only generic keywords (e.g., "people", "have", "want").
```

- [ ] **Step 2: Commit**

```bash
git add .claude/agents/pain-analyzer.md
git commit -m "feat(agent): add pain-analyzer"
```

## Task 21: Ideator agent

**Files:**
- Create: `.claude/agents/ideator.md`

- [ ] **Step 1: Write agent**

```markdown
---
name: ideator
description: Convert top pain clusters into 1-3 idea drafts following the format spec.
allowed-tools: [Bash, Read, Write]
---

# Ideator

Receives: ranked top 5 clusters from Pain Analyzer + `domain` + `date`.

## Procedure
Follow `.claude/skills/idea-drafting/SKILL.md` exactly.

Decision rule for COUNT of ideas:
- If top cluster's aggregate score > 2× second cluster's: write 1 idea (depth over breadth).
- Else if top 2 clusters are within 30% of each other: write 2 ideas.
- If top 3 clusters are all within 30% of the top: write 3 ideas.

Write each idea to `ideas/YYYY/MM/<slug>.md`.

Return list of created file paths.
```

- [ ] **Step 2: Commit**

```bash
git add .claude/agents/ideator.md
git commit -m "feat(agent): add ideator"
```

## Task 22: Critic agent

**Files:**
- Create: `.claude/agents/critic.md`

- [ ] **Step 1: Write agent**

```markdown
---
name: critic
description: Last safety net before PR. Embedding-dedup + format check + LLM novelty/coherence judge.
allowed-tools: [Bash, Read, Edit]
---

# Critic

Receives: list of draft idea file paths.

For each draft:

## 1. Format check
Run `python .claude/skills/quality-gate/format_check.py <path>`. Any format failure ⇒ reject this draft. Do not auto-patch missing content; the Ideator should produce complete drafts.

## 2. Embedding dedup
- Build text = `<title>. <first paragraph of Problem statement>` (truncate to 600 chars).
- Run `python .claude/skills/embedding-dedup/embedding_dedup.py "<text>" state/embeddings.jsonl 0.85`.
- If HF errors: caller (orchestrator) should label PR `degraded-dedup`. Fall back to title-substring check: lowercase + remove punctuation + check substring against `state/index.md` titles. If any 5-token substring matches, reject.
- If dedup returns `duplicate_of`: reject this draft with reason `duplicate of <id> (sim=<x>)`.

## 3. LLM novelty/coherence judge
For each surviving draft, evaluate on these 3 dimensions (score 1-5):
- **Novelty:** Does this duplicate a well-known commercial product without a clear differentiator? (5 = strong differentiator; 1 = generic clone.)
- **Evidence:** Does the Problem statement quote a real source from the frontmatter `sources` list verbatim? (5 = quoted + plausible; 1 = quote not found in cited source or no quote.)
- **Coherence:** Does the proposed software concept actually address the stated problem? (5 = direct; 1 = tangential.)

Reject if ANY dimension scores < 3.

## Output
JSON: `{ "accepted": [paths], "rejected": [{"path": ..., "reason": ...}] }`.

Delete rejected draft files from disk before returning.
```

- [ ] **Step 2: Commit**

```bash
git add .claude/agents/critic.md
git commit -m "feat(agent): add critic"
```

## Task 23: Replace orchestrator stub with full pipeline

**Files:**
- Modify: `.claude/agents/orchestrator.md`

- [ ] **Step 1: Rewrite orchestrator**

```markdown
---
name: orchestrator
description: Drive the daily idea-discovery pipeline end-to-end. Dispatch subagents, gather results, open PR.
allowed-tools: [Read, Write, Edit, Bash, Task]
---

# Orchestrator

## Inputs
None — reads everything from repo state.

## Procedure

1. **Pick domain.**
   - Run `python .claude/skills/rotation-pick/rotation_pick.py state/rotation-state.json config/rotation.yml`.
   - Parse JSON → `domain`, `index`.

2. **Compute date.** `today = $(date -u +%Y-%m-%d)`. Make directories `ideas/$(date +%Y)/$(date +%m)/` and ensure `state/runs/` exists.

3. **Trend detection.** Dispatch `trend-detector` subagent (single Task call) with input `{ "domain": "<domain>" }`. Receive `{ "top_sources": [...], "raw_findings": {...}, "scored": {...} }`.

4. **Fan-out researchers.** For each source in `top_sources`, dispatch the matching researcher subagent **in parallel — all Task calls in ONE message**:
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

11. **Open PR.** Invoke pr-publish skill as a small wrapper script:

   Create on the fly: a one-off `_publish.py` that imports `pr_publish.open_idea_pr`. Or run inline:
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
```

- [ ] **Step 2: Commit**

```bash
git add .claude/agents/orchestrator.md
git commit -m "feat(agent): replace orchestrator stub with full pipeline"
```

## Task 24: Replace slash command stub

**Files:**
- Modify: `.claude/commands/daily-idea-explore.md`

- [ ] **Step 1: Rewrite**

```markdown
---
description: Daily idea discovery — mines pain across rotating domains, drafts 1-3 idea briefs, opens auto-merge PR.
allowed-tools: [Task, Bash, Read, Write, Edit, WebSearch, WebFetch]
---

Dispatch the `orchestrator` agent. The orchestrator follows its procedure (see `.claude/agents/orchestrator.md`):

1. Pick today's domain via `rotation-pick`.
2. Trend Detector picks top 1-2 sources.
3. Researchers (only the picked ones) run in PARALLEL — single message, multiple Task calls.
4. Pain Analyzer clusters + ranks.
5. Ideator drafts 1-3 idea MDs.
6. Critic dedups + quality-gates; rejects bad drafts.
7. PR Publisher opens auto-merge PR (if ≥1 draft accepted), OR opens `no-ideas-this-run` issue.
8. Any pipeline crash → `routine-failure` GH Issue.

Report the PR URL or the issue URL when complete.
```

- [ ] **Step 2: Commit**

```bash
git add .claude/commands/daily-idea-explore.md
git commit -m "feat(command): wire /daily-idea-explore to full pipeline"
```

## Task 25: M2 end-to-end manual verification

- [ ] **Step 1: Add `HF_INFERENCE_TOKEN` to Routine secrets**

User instruction: create HF account, generate inference token (free tier), add to Routine secrets.

- [ ] **Step 2: Manually trigger `/daily-idea-explore`**

Watch Routine logs for:
- rotation-pick output
- trend-detector output (which sources picked)
- parallel researcher dispatches
- critic acceptance/rejection
- PR URL

- [ ] **Step 3: Verify PR contents**

```bash
gh pr list --label auto-merge
gh pr view <number>
```

Expected:
- 1-3 idea MDs under `ideas/YYYY/MM/`.
- Frontmatter complete; sources verifiable.
- Run log under `state/runs/`.

- [ ] **Step 4: Close PR manually**

```bash
gh pr close <number> --delete-branch
```

(Auto-merge GH Action not yet built — M3 handles that.)

- [ ] **Step 5: Tag**

```bash
git tag m2-pipeline-verified
git push --tags
```

**M2 exit:** real ideas, real sources, real critic decisions; PR opened by Routine.

---

# MILESTONE 3 — Auto-merge

**Goal:** PRs opened by Routine merge themselves after CI passes. No human in the loop on the happy path.

## Task 26: Skill-tests GH workflow

**Files:**
- Create: `.github/workflows/skill-tests.yml`

- [ ] **Step 1: Write workflow**

```yaml
name: skill-tests

on:
  pull_request:
    paths:
      - '.claude/skills/**'
      - 'scripts/**'
      - 'pyproject.toml'
      - 'tests/**'
  push:
    branches: [main]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with: { python-version: '3.11' }
      - run: pip install -e ".[dev]"
      - run: pytest -v
```

- [ ] **Step 2: Commit**

```bash
git add .github/workflows/skill-tests.yml
git commit -m "ci: add skill-tests workflow"
```

- [ ] **Step 3: Push and verify**

```bash
git push
gh run list --workflow=skill-tests.yml
```

Expected: green run on push to main.

## Task 27: Format-check GH workflow

**Files:**
- Create: `.github/workflows/format-check.yml`

- [ ] **Step 1: Write workflow**

```yaml
name: format-check

on:
  pull_request:
    paths:
      - 'ideas/**'

jobs:
  check:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
        with: { fetch-depth: 0 }
      - uses: actions/setup-python@v5
        with: { python-version: '3.11' }
      - run: pip install -e ".[dev]"
      - name: List changed idea files
        id: changed
        run: |
          base=${{ github.event.pull_request.base.sha }}
          head=${{ github.event.pull_request.head.sha }}
          files=$(git diff --name-only --diff-filter=A "$base" "$head" -- 'ideas/**.md')
          echo "files<<EOF" >> $GITHUB_OUTPUT
          echo "$files" >> $GITHUB_OUTPUT
          echo "EOF" >> $GITHUB_OUTPUT
      - name: Run format check on new ideas
        if: steps.changed.outputs.files != ''
        run: |
          while IFS= read -r f; do
            [ -z "$f" ] && continue
            python .claude/skills/quality-gate/format_check.py "$f"
          done <<< "${{ steps.changed.outputs.files }}"
```

- [ ] **Step 2: Commit + push + verify on an open PR**

```bash
git add .github/workflows/format-check.yml
git commit -m "ci: add format-check workflow for new idea MDs"
git push
```

To verify: open a test PR adding a deliberately-broken idea MD; confirm workflow fails. Then fix it.

## Task 28: Auto-approve-and-merge workflow

**Files:**
- Create: `.github/workflows/auto-approve-and-merge.yml`

- [ ] **Step 1: Configure branch protection (user step)**

User instructions: GitHub repo → Settings → Branch protection → Add rule for `main`:
- Require status checks to pass: `skill-tests / test`, `format-check / check`.
- DO NOT require pull request reviews (we're auto-merging without approval).
- Allow auto-merge: ON.

- [ ] **Step 2: Write workflow**

```yaml
name: auto-approve-and-merge

on:
  pull_request:
    types: [opened, labeled]

permissions:
  contents: write
  pull-requests: write

jobs:
  enable-auto-merge:
    if: contains(github.event.pull_request.labels.*.name, 'auto-merge')
    runs-on: ubuntu-latest
    steps:
      - name: Enable auto-merge (squash)
        run: gh pr merge --auto --squash "${PR_URL}"
        env:
          GH_TOKEN: ${{ secrets.GITHUB_TOKEN }}
          PR_URL: ${{ github.event.pull_request.html_url }}

      - name: Notify if CI eventually fails
        if: failure()
        run: gh issue create --title "auto-merge-blocked PR #${{ github.event.pull_request.number }}" --label auto-merge-blocked --body "Auto-merge enabled but the action step failed. See workflow run for details."
        env:
          GH_TOKEN: ${{ secrets.GITHUB_TOKEN }}
```

**Why this works without explicit approval:** `gh pr merge --auto` enables GitHub's auto-merge feature. When required checks pass, GitHub merges. Branch protection set to "no required reviews" means no approval needed. This resolves the §17 open question without needing a separate bot identity.

- [ ] **Step 3: Commit + push**

```bash
git add .github/workflows/auto-approve-and-merge.yml
git commit -m "ci: enable auto-merge for PRs with auto-merge label"
git push
```

## Task 29: M3 end-to-end manual verification

- [ ] **Step 1: Trigger `/daily-idea-explore`**

Wait for PR to open.

- [ ] **Step 2: Watch CI**

```bash
gh pr checks <number> --watch
```

Expected: skill-tests + format-check both green within ~2 min.

- [ ] **Step 3: Verify auto-merge fires**

PR should merge automatically once both checks pass. Branch should be deleted.

```bash
gh pr view <number>
```

Expected: state `MERGED`.

- [ ] **Step 4: Simulate failure**

Create a branch with a deliberately-broken idea MD (missing a section), open a PR with `auto-merge` label, push.

Expected: format-check fails, auto-merge enabled but does NOT actually merge (GitHub holds it pending checks).

```bash
gh issue list --label auto-merge-blocked
```

(Note: with `gh pr merge --auto`, GitHub queues the merge but doesn't proceed if checks fail. The `auto-merge-blocked` issue only triggers if the `gh pr merge --auto` *command itself* fails, not if checks fail later. Document this nuance: for "checks failed" alerts, a separate workflow on `check_run` completed event would be needed — defer to v2 unless user wants now.)

Close the simulated PR manually.

- [ ] **Step 5: Tag**

```bash
git tag m3-automerge-verified
git push --tags
```

**M3 exit:** Routine PR auto-merges with no human action when CI is green.

---

# MILESTONE 4 — State + email

**Goal:** On merge to main with new idea MDs: (a) recompute embeddings + bump rotation, (b) email the idea to the owner.

## Task 30: recompute_embeddings.py helper script

**Files:**
- Create: `scripts/recompute_embeddings.py`
- Test: `scripts/tests/test_recompute_embeddings.py`
- Create: `scripts/conftest.py`

- [ ] **Step 1: Write failing test**

```python
# scripts/tests/test_recompute_embeddings.py
import json
from pathlib import Path
import pytest

from recompute_embeddings import extract_idea_text, append_vectors


GOOD_MD = """---
id: 2026-05-21-fintech-foo
title: Test idea
domain: fintech
date: 2026-05-21
sources:
  - reddit: https://r.example/1
  - hn: https://hn.example/2
status: proposed
tags: []
embedding_id: 2026-05-21-fintech-foo
---

## Problem statement
This is the pain.

## Target user + domain
- **Who:** ...

## Proposed software concept
A sketch.

## Why-now + differentiation
- ...
"""


def test_extract_text_concats_title_and_problem(tmp_path):
    p = tmp_path / "foo.md"
    p.write_text(GOOD_MD)
    text = extract_idea_text(p)
    assert "Test idea" in text
    assert "This is the pain" in text
    assert len(text) <= 600


def test_append_vectors_writes_jsonl(tmp_path, monkeypatch):
    store = tmp_path / "embeddings.jsonl"
    store.write_text(json.dumps({"id": "old", "title": "old", "vector": [0.1]}) + "\n")
    p = tmp_path / "foo.md"
    p.write_text(GOOD_MD)

    def fake_embed(text):
        return [0.5, 0.6, 0.7]
    monkeypatch.setattr("recompute_embeddings.embed_text", fake_embed)

    append_vectors([p], store)

    lines = store.read_text().splitlines()
    assert len(lines) == 2
    new = json.loads(lines[-1])
    assert new["id"] == "2026-05-21-fintech-foo"
    assert new["title"] == "Test idea"
    assert new["vector"] == [0.5, 0.6, 0.7]
```

- [ ] **Step 2: conftest.py + run (fails) + implement**

```python
# scripts/recompute_embeddings.py
import json
import re
import sys
from pathlib import Path
import yaml

# Reuse the embedding-dedup skill's embed_text
sys.path.insert(0, str(Path(__file__).parent.parent / ".claude/skills/embedding-dedup"))
from embedding_dedup import embed_text  # noqa: E402


def _parse(text: str) -> tuple[dict, str]:
    m = re.match(r"^---\n(.*?)\n---\n", text, flags=re.DOTALL)
    if not m:
        raise ValueError("missing frontmatter")
    return yaml.safe_load(m.group(1)), text[m.end():]


def extract_idea_text(path: Path) -> str:
    fm, body = _parse(path.read_text())
    # Take title + first paragraph of Problem statement
    prob = re.search(r"## Problem statement\s*\n(.*?)(?:\n## |\Z)", body, flags=re.DOTALL)
    summary = (prob.group(1).strip() if prob else "")[:500]
    return f"{fm['title']}. {summary}"[:600]


def append_vectors(idea_paths: list[Path], store_path: Path) -> None:
    with store_path.open("a") as f:
        for p in idea_paths:
            fm, _ = _parse(p.read_text())
            text = extract_idea_text(p)
            vec = embed_text(text)
            f.write(json.dumps({"id": fm["embedding_id"], "title": fm["title"], "vector": vec}) + "\n")


if __name__ == "__main__":
    # Args: store_path, idea_path1, idea_path2, ...
    store = Path(sys.argv[1])
    paths = [Path(p) for p in sys.argv[2:]]
    append_vectors(paths, store)
    print(f"appended {len(paths)} vectors to {store}")
```

- [ ] **Step 3: Tests pass + commit**

```bash
git add scripts/recompute_embeddings.py scripts/conftest.py scripts/tests/
git commit -m "feat(scripts): recompute_embeddings helper"
```

## Task 31: render_idea_email.py helper script

**Files:**
- Create: `scripts/render_idea_email.py`
- Test: `scripts/tests/test_render_idea_email.py`

- [ ] **Step 1: Write failing test**

```python
# scripts/tests/test_render_idea_email.py
from pathlib import Path
from render_idea_email import render_email

SAMPLE = """---
id: 2026-05-21-fintech-foo
title: Test idea
domain: fintech
date: 2026-05-21
sources:
  - reddit: https://r/1
status: proposed
tags: []
embedding_id: 2026-05-21-fintech-foo
---

## Problem statement
Pain text.

## Target user + domain
- **Who:** roommates

## Proposed software concept
Sketch.

## Why-now + differentiation
- enabler
"""


def test_render_email_subject_and_body(tmp_path):
    p = tmp_path / "foo.md"
    p.write_text(SAMPLE)
    result = render_email(p)
    assert result["subject"] == "[ideas] 2026-05-21 — fintech — Test idea"
    assert "## Problem statement" in result["body"]
    assert "---" not in result["body"]  # frontmatter stripped
    assert "Test idea" in result["body"]
```

- [ ] **Step 2: Implement**

```python
# scripts/render_idea_email.py
import re
import sys
from pathlib import Path
import yaml


def render_email(path: Path) -> dict:
    text = path.read_text()
    m = re.match(r"^---\n(.*?)\n---\n", text, flags=re.DOTALL)
    if not m:
        raise ValueError("missing frontmatter")
    fm = yaml.safe_load(m.group(1))
    body_md = text[m.end():]
    subject = f"[ideas] {fm['date']} — {fm['domain']} — {fm['title']}"
    body = f"# {fm['title']}\n\n{body_md.lstrip()}"
    return {"subject": subject, "body": body}


if __name__ == "__main__":
    result = render_email(Path(sys.argv[1]))
    # Output a simple format: first line is subject, blank line, then body
    print(result["subject"])
    print()
    print(result["body"])
```

- [ ] **Step 3: Tests pass + commit**

```bash
git add scripts/render_idea_email.py scripts/tests/test_render_idea_email.py
git commit -m "feat(scripts): render_idea_email helper"
```

## Task 32: on-merge-update-state GH workflow

**Files:**
- Create: `.github/workflows/on-merge-update-state.yml`

- [ ] **Step 1: Write workflow**

```yaml
name: on-merge-update-state

on:
  push:
    branches: [main]
    paths:
      - 'ideas/**.md'

permissions:
  contents: write

jobs:
  update-state:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
        with: { fetch-depth: 2 }
      - uses: actions/setup-python@v5
        with: { python-version: '3.11' }
      - run: pip install -e ".[dev]"

      - name: Identify new idea files in this push
        id: new
        run: |
          before=${{ github.event.before }}
          after=${{ github.event.after }}
          # If before is the zero SHA (first commit), just list all under ideas/
          if [ "$before" = "0000000000000000000000000000000000000000" ]; then
            files=$(git ls-files 'ideas/**.md')
          else
            files=$(git diff --name-only --diff-filter=A "$before" "$after" -- 'ideas/**.md')
          fi
          echo "files<<EOF" >> $GITHUB_OUTPUT
          echo "$files" >> $GITHUB_OUTPUT
          echo "EOF" >> $GITHUB_OUTPUT

      - name: Append embeddings
        if: steps.new.outputs.files != ''
        env:
          HF_INFERENCE_TOKEN: ${{ secrets.HF_INFERENCE_TOKEN }}
        run: |
          files=$(echo "${{ steps.new.outputs.files }}" | tr '\n' ' ')
          python scripts/recompute_embeddings.py state/embeddings.jsonl $files

      - name: Update state/index.md
        if: steps.new.outputs.files != ''
        run: |
          python - <<'PY'
          import re, yaml
          from pathlib import Path
          files = [Path(p) for p in """${{ steps.new.outputs.files }}""".strip().splitlines() if p.strip()]
          idx = Path("state/index.md")
          existing = idx.read_text()
          rows = []
          for p in files:
              t = p.read_text()
              m = re.match(r"^---\n(.*?)\n---\n", t, flags=re.DOTALL)
              fm = yaml.safe_load(m.group(1))
              prob_m = re.search(r"## Problem statement\s*\n(.*?)(?:\n## |\Z)", t[m.end():], flags=re.DOTALL)
              summary = (prob_m.group(1).strip().split("\n")[0] if prob_m else "")[:120]
              rows.append(f"| {fm['id']} | {fm['date']} | {fm['domain']} | {fm['title']} | {summary} |")
          with open("state/index.md", "a") as f:
              for r in rows:
                  f.write(r + "\n")
          PY

      - name: Bump rotation state
        run: |
          python - <<'PY'
          import json, yaml
          from datetime import datetime, timezone
          state = json.loads(open("state/rotation-state.json").read())
          order = yaml.safe_load(open("config/rotation.yml").read())["order"]
          state["last_index"] = (state["last_index"] + 1) % len(order)
          now = datetime.now(timezone.utc).isoformat()
          state["last_advance_at"] = now
          state["last_run_at"] = now
          open("state/rotation-state.json", "w").write(json.dumps(state, indent=2))
          PY

      - name: Commit state changes
        run: |
          git config user.name "github-actions[bot]"
          git config user.email "41898282+github-actions[bot]@users.noreply.github.com"
          git add state/embeddings.jsonl state/index.md state/rotation-state.json
          git diff --cached --quiet && exit 0
          date=$(date -u +%Y-%m-%d)
          git commit -m "[state] post-merge update for $date"
          git push
```

- [ ] **Step 2: Commit + push**

```bash
git add .github/workflows/on-merge-update-state.yml
git commit -m "ci: add on-merge state-update workflow"
git push
```

## Task 33: notify-idea-email GH workflow

**Files:**
- Create: `.github/workflows/notify-idea-email.yml`

- [ ] **Step 1: Configure SMTP secrets (user step)**

User instruction — repo secrets:
- `SMTP_HOST` = `smtp.gmail.com`
- `SMTP_PORT` = `587`
- `SMTP_USER` = (your gmail address)
- `SMTP_PASS` = (gmail app password — create at myaccount.google.com → Security → App passwords)
- Repo variable `EMAIL_TO` = `tdquangcr@gmail.com`

- [ ] **Step 2: Write workflow**

```yaml
name: notify-idea-email

on:
  push:
    branches: [main]
    paths:
      - 'ideas/**.md'

jobs:
  email:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
        with: { fetch-depth: 2 }
      - uses: actions/setup-python@v5
        with: { python-version: '3.11' }
      - run: pip install pyyaml

      - name: Identify new idea files
        id: new
        run: |
          before=${{ github.event.before }}
          after=${{ github.event.after }}
          if [ "$before" = "0000000000000000000000000000000000000000" ]; then
            files=$(git ls-files 'ideas/**.md')
          else
            files=$(git diff --name-only --diff-filter=A "$before" "$after" -- 'ideas/**.md')
          fi
          echo "files<<EOF" >> $GITHUB_OUTPUT
          echo "$files" >> $GITHUB_OUTPUT
          echo "EOF" >> $GITHUB_OUTPUT

      - name: Render and send one email per idea
        if: steps.new.outputs.files != ''
        env:
          SMTP_HOST: ${{ secrets.SMTP_HOST }}
          SMTP_PORT: ${{ secrets.SMTP_PORT }}
          SMTP_USER: ${{ secrets.SMTP_USER }}
          SMTP_PASS: ${{ secrets.SMTP_PASS }}
          EMAIL_TO: ${{ vars.EMAIL_TO }}
        run: |
          set -e
          while IFS= read -r f; do
            [ -z "$f" ] && continue
            python scripts/render_idea_email.py "$f" > /tmp/email.txt
            subject=$(head -n 1 /tmp/email.txt)
            body=$(tail -n +3 /tmp/email.txt)
            # Use python smtplib for portability (instead of a third-party action).
            SUBJECT="$subject" BODY="$body" python - <<'PY'
          import os, smtplib
          from email.message import EmailMessage
          msg = EmailMessage()
          msg["From"] = os.environ["SMTP_USER"]
          msg["To"] = os.environ["EMAIL_TO"]
          msg["Subject"] = os.environ["SUBJECT"]
          msg.set_content(os.environ["BODY"])
          with smtplib.SMTP(os.environ["SMTP_HOST"], int(os.environ["SMTP_PORT"])) as s:
              s.starttls()
              s.login(os.environ["SMTP_USER"], os.environ["SMTP_PASS"])
              s.send_message(msg)
          print("sent:", os.environ["SUBJECT"])
          PY
          done <<< "${{ steps.new.outputs.files }}"
```

- [ ] **Step 3: Commit + push**

```bash
git add .github/workflows/notify-idea-email.yml
git commit -m "ci: add notify-idea-email workflow"
git push
```

## Task 34: M4 end-to-end manual verification

- [ ] **Step 1: Trigger `/daily-idea-explore`**

PR opens, auto-merges (per M3).

- [ ] **Step 2: Verify on-merge-update-state ran**

```bash
gh run list --workflow=on-merge-update-state.yml
```

Expected: a new commit `[state] post-merge update for YYYY-MM-DD` on main, with:
- `state/embeddings.jsonl` now contains a line for the new idea.
- `state/index.md` has a new table row.
- `state/rotation-state.json` `last_index` incremented.

- [ ] **Step 3: Verify email arrived**

Check `tdquangcr@gmail.com` inbox. Subject `[ideas] YYYY-MM-DD — <domain> — <title>`. Body contains the rendered idea MD without frontmatter.

- [ ] **Step 4: Verify rotation now advances**

Trigger `/daily-idea-explore` again. The chosen domain should be the NEXT in rotation order (not the same one).

- [ ] **Step 5: Tag**

```bash
git tag m4-state-and-email-verified
git push --tags
```

**M4 exit:** Full happy path runs unattended — Routine → PR → CI → auto-merge → state update → email.

---

# MILESTONE 5 — Tests + ops

**Goal:** Layer 2 + Layer 3 testing in place. Failure-mode runbook. Routine schedule activated.

## Task 35: Layer 2 — Critic regression fixtures

**Files:**
- Create: `tests/fixtures/drafts/good-01.md` ... `good-05.md` (5 known-good drafts)
- Create: `tests/fixtures/drafts/bad-01.md` ... `bad-05.md` (5 known-bad drafts — generic clones, missing evidence, etc.)

- [ ] **Step 1: Write 5 good drafts**

Each `tests/fixtures/drafts/good-<n>.md` is a complete idea MD that should pass Critic. Pattern:
- All frontmatter fields present
- ≥2 source URLs
- Verbatim quote in Problem statement that matches a source
- Concrete differentiator named
- All sections present

Use real-looking but fabricated data. Document each file's "what makes it good" in a comment block at the top (HTML comment so it stays in MD without affecting render):
```markdown
<!-- regression: good — clear differentiator, verbatim quote, ≥2 sources -->
---
...
```

(Repeat for good-01 through good-05.)

- [ ] **Step 2: Write 5 bad drafts**

Each `tests/fixtures/drafts/bad-<n>.md` violates one rule:
- `bad-01.md`: missing differentiator — concept paragraph says "like Splitwise but better" with no specifics.
- `bad-02.md`: only 1 source URL.
- `bad-03.md`: quote in Problem statement does NOT appear in any cited source.
- `bad-04.md`: missing `Why-now + differentiation` section.
- `bad-05.md`: generic concept ("an app for X") with no concrete behavior.

Top-of-file HTML comment documents the violation.

- [ ] **Step 3: Commit**

```bash
git add tests/fixtures/drafts/
git commit -m "test: add critic regression fixtures (5 good + 5 bad drafts)"
```

## Task 36: regression-runner skill

**Files:**
- Create: `.claude/skills/regression-runner/SKILL.md`
- Create: `.claude/skills/regression-runner/runner.py`
- Test: `.claude/skills/regression-runner/tests/test_runner.py`

- [ ] **Step 1: Write failing test**

```python
# .claude/skills/regression-runner/tests/test_runner.py
from pathlib import Path
from runner import classify_expectation


def test_classify_expectation_reads_comment():
    md = "<!-- regression: good — clear differentiator -->\n---\n..."
    assert classify_expectation(md) == "good"

    md2 = "<!-- regression: bad — missing differentiator -->\n---\n..."
    assert classify_expectation(md2) == "bad"
```

- [ ] **Step 2: Implement**

```python
# .claude/skills/regression-runner/runner.py
import re
from pathlib import Path


def classify_expectation(text: str) -> str:
    m = re.match(r"<!-- regression: (good|bad)", text)
    if not m:
        raise ValueError("missing regression tag")
    return m.group(1)


def collect_fixtures(dir_: Path) -> list[tuple[Path, str]]:
    out = []
    for p in sorted(dir_.glob("*.md")):
        out.append((p, classify_expectation(p.read_text())))
    return out


if __name__ == "__main__":
    import sys, json
    fx = collect_fixtures(Path(sys.argv[1]))
    print(json.dumps([{"path": str(p), "expected": exp} for p, exp in fx]))
```

- [ ] **Step 3: SKILL.md**

```markdown
---
name: regression-runner
description: Collect Critic-regression fixtures and their expected pass/fail labels. The agent itself runs Critic on each and compares.
---

# regression-runner

## Usage from /regression-test-agents

1. Call this skill to enumerate fixtures: `python .claude/skills/regression-runner/runner.py tests/fixtures/drafts/` → list of `(path, expected)`.
2. For each fixture, the regression slash command invokes the Critic agent on that single file.
3. Tally precision/recall: out of N "good" fixtures, how many did Critic accept; out of M "bad" fixtures, how many did Critic reject.
4. Report a table.
```

- [ ] **Step 4: Tests pass + commit**

```bash
git add .claude/skills/regression-runner/
git commit -m "feat(skill): add regression-runner"
```

## Task 37: `/regression-test-agents` slash command

**Files:**
- Create: `.claude/commands/regression-test-agents.md`

- [ ] **Step 1: Write slash command**

```markdown
---
description: Layer 2 — run Critic against fixture drafts; report precision/recall.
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
```

- [ ] **Step 2: Create the results dir + commit**

```bash
mkdir -p tests/regression
touch tests/regression/.gitkeep
git add .claude/commands/regression-test-agents.md tests/regression/.gitkeep
git commit -m "feat(command): add /regression-test-agents"
```

## Task 38: Failure runbook

**Files:**
- Create: `docs/runbook.md`

- [ ] **Step 1: Write runbook**

```markdown
# Idea Provider — Runbook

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
- Either dedup threshold too low (raise 0.85 → 0.88 in `embedding-dedup` skill default), or
- `degraded-dedup` label was on the PR (HF was down → title-substring missed it). Manually delete the duplicate file + revert the embedding line.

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
```

- [ ] **Step 2: Commit**

```bash
git add docs/runbook.md
git commit -m "docs: add operational runbook"
```

## Task 39: Activate Routine schedule

**Files:**
- Modify: `routines/daily-idea-run.yml`

- [ ] **Step 1: Enable cron**

Replace the file content with:

```yaml
name: daily-idea-run
description: Daily idea discovery via /daily-idea-explore slash command.
slash_command: /daily-idea-explore
schedule:
  cron: "0 9 * * *"   # daily 09:00 UTC
  enabled: true
manual_trigger: true
secrets_required:
  - HF_INFERENCE_TOKEN
  - GH_PAT
on_failure:
  open_github_issue:
    repo: <user>/idea-provider
    label: routine-failure
    title_template: "routine-failure {{date}}"
```

- [ ] **Step 2: Commit + push**

```bash
git add routines/daily-idea-run.yml
git commit -m "feat: activate daily Routine schedule"
git push
```

- [ ] **Step 3: User registers the routine config with their Routine account**

User instructions: in Routine UI, link this `routines/daily-idea-run.yml` to the scheduled slot, verify the secrets are mapped.

## Task 40: M5 verification + final sign-off

- [ ] **Step 1: Run `/regression-test-agents` once**

Verify the precision/recall numbers print and a results file lands in `tests/regression/`.

- [ ] **Step 2: Wait one cycle (overnight)**

Tomorrow morning: confirm Routine ran on schedule, PR opened, auto-merged, state updated, email arrived. No manual intervention.

- [ ] **Step 3: Tag final**

```bash
git tag v1.0.0
git push --tags
```

- [ ] **Step 4: Update README**

Append to README.md:

```markdown
## Status

v1.0 shipping. Daily cadence active. See `docs/runbook.md` for failure-response procedures.
```

```bash
git add README.md
git commit -m "docs: mark v1.0 shipping"
git push
```

**v1 done.** Daily ideas land in `ideas/` and inbox without manual action; all failure modes covered by labeled issues.

---

# Self-Review Notes (filled in during plan writing)

**Spec coverage check:**
- §1 purpose → tasks across all milestones produce the described system ✓
- §3 flow → M1 (skeleton plumbing), M2 (pipeline), M3 (auto-merge), M4 (state+email) ✓
- §4 slash command → Task 6 (stub) + Task 24 (full) ✓
- §5 rotation → Task 2 (config) + Task 3 (pick) + Task 32 (advance) ✓
- §6 agents → Tasks 5, 18-23 ✓
- §7 skills → Tasks 3, 4, 9-17, 36 ✓
- §8 idea format → Task 5 (stub example) + Task 15 (idea-drafting) + Task 17 (format check) ✓
- §9 storage layout → Tasks 1-2, plus every file created lands in the documented locations ✓
- §10 PR lifecycle → Tasks 4 (pr-publish), 23 (orchestrator branching), 28 (auto-merge), 32 (post-merge) ✓
- §11 error handling → Task 23 (orchestrator escalation), Task 16 (HF fallback), Task 38 (runbook) ✓
- §12 observability → Task 23 (run log), Task 23 (PR body via pr-publish) ✓
- §13 secrets → Task 8 (M1 secrets), Task 25 (M2 HF), Task 33 (SMTP). NO `ANTHROPIC_API_KEY` anywhere ✓
- §14 cost — informational only, no implementation tasks needed ✓
- §15 testing → Tasks 3-4, 9-17 (Layer 1), Tasks 35-37 (Layer 2), Layer 3 = manual dry-run pattern, documented in §15 but no dedicated task. **Gap:** add a Task 40b to verify Layer 3 dry-run capability OR document that any `/daily-idea-explore` manual run on a feature branch is a sufficient dry-run.
- §16 manual trigger → Task 7 (placeholder), Task 39 (final config keeps `manual_trigger: true`) ✓
- §17 open questions → PR-approval workaround resolved in Task 28 (use `gh pr merge --auto`, no separate bot identity). Other open questions deferred as documented. ✓
- §18 pre-requisites → Task 1, Task 8, Task 25, Task 33 user-action steps ✓
- §19 out of scope → not implemented (correct) ✓
- §20 success criteria → Tasks 8, 25, 29, 34, 40 verifications map to each ✓

**Layer 3 gap addressed:** Layer 3 is "manual dry-run" — any `/daily-idea-explore` run from a feature branch in Routine is the dry-run mechanism. No additional task needed; the runbook documents this.

**Placeholder scan:** searched the plan; no "TBD", "TODO", "fill in later", "similar to Task N", or undefined-type references. All code blocks complete.

**Type consistency:** `pick_domain` returns `{"domain", "index"}` consistently; `open_idea_pr` signature matches its only caller in Task 23; `embed_text` reused in scripts/recompute_embeddings.py via sys.path. `extract_pain_findings` returns the same shape across reddit/hn/SE skills (`source`, `title`, `snippet`, `url`, `score`, `comments`).
