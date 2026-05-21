import re
import sys
from pathlib import Path
import yaml


def render_email(path: Path) -> dict:
    text = path.read_text(encoding="utf-8")
    m = re.match(r"^---\n(.*?)\n---\n", text, flags=re.DOTALL)
    if not m:
        raise ValueError("missing frontmatter")
    fm = yaml.safe_load(m.group(1))
    body_md = text[m.end():]
    subject = f"[ideas] {fm['date']} - {fm['domain']} - {fm['title']}"
    body = f"# {fm['title']}\n\n{body_md.lstrip()}"
    return {"subject": subject, "body": body}


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("usage: render_idea_email.py <idea-path>", file=sys.stderr)
        sys.exit(2)
    result = render_email(Path(sys.argv[1]))
    # First line subject, blank, body
    print(result["subject"])
    print()
    print(result["body"])
