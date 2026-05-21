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
    return check_idea_md(path.read_text(encoding="utf-8"))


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
