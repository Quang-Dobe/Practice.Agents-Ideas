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
    fm, body = _parse(path.read_text(encoding="utf-8"))
    prob = re.search(r"## Problem statement\s*\n(.*?)(?:\n## |\Z)", body, flags=re.DOTALL)
    summary = (prob.group(1).strip() if prob else "")[:500]
    return f"{fm['title']}. {summary}"[:600]


def append_vectors(idea_paths: list[Path], store_path: Path) -> None:
    with store_path.open("a", encoding="utf-8") as f:
        for p in idea_paths:
            fm, _ = _parse(p.read_text(encoding="utf-8"))
            text = extract_idea_text(p)
            vec = embed_text(text)
            f.write(json.dumps({"id": fm["embedding_id"], "title": fm["title"], "vector": vec}) + "\n")


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("usage: recompute_embeddings.py <store-path> <idea-path1> [<idea-path2> ...]", file=sys.stderr)
        sys.exit(2)
    store = Path(sys.argv[1])
    paths = [Path(p) for p in sys.argv[2:]]
    append_vectors(paths, store)
    print(f"appended {len(paths)} vectors to {store}")
