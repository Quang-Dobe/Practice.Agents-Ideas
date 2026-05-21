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
