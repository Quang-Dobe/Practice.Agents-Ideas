import subprocess
from pathlib import Path


def _run(args: list[str]) -> str:
    result = subprocess.run(args, capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError(f"command failed: {' '.join(args)}\n{result.stderr}")
    return result.stdout.strip()


def open_idea_pr(
    date: str,
    domain: str,
    idea_files: list[Path],
    run_log: Path,
    title_count: int,
) -> str:
    branch = f"routine/ideas/{date}"
    _run(["git", "checkout", "-b", branch])

    add_args = ["git", "add"] + [str(p) for p in idea_files] + [str(run_log)]
    _run(add_args)
    _run(["git", "commit", "-m", f"feat(ideas): {date} - {domain} ({title_count} ideas)"])
    _run(["git", "push", "-u", "origin", branch])

    pr_title = f"[ideas] {date} - {domain} ({title_count} ideas)"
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
    lines = [f"## Run summary - {date} - {domain}", ""]
    lines.append(f"**Ideas:** {len(idea_files)}")
    for f in idea_files:
        lines.append(f"- `{f}`")
    lines.append("")
    lines.append("## Run log")
    lines.append("```")
    lines.append(run_log.read_text(encoding="utf-8") if run_log.exists() else "(missing)")
    lines.append("```")
    return "\n".join(lines)
