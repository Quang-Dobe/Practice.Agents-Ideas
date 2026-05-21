import re
import sys
import json
from pathlib import Path


def classify_expectation(text: str) -> str:
    m = re.match(r"<!-- regression: (good|bad)", text)
    if not m:
        raise ValueError("missing regression tag")
    return m.group(1)


def collect_fixtures(dir_: Path) -> list[tuple[Path, str]]:
    out = []
    for p in sorted(dir_.glob("*.md")):
        out.append((p, classify_expectation(p.read_text(encoding="utf-8"))))
    return out


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("usage: runner.py <fixtures-dir>", file=sys.stderr)
        sys.exit(2)
    fx = collect_fixtures(Path(sys.argv[1]))
    print(json.dumps([{"path": str(p), "expected": exp} for p, exp in fx]))
