import json
import sys


def score_source(findings: list[dict]) -> int:
    return sum(f.get("score", 0) or 0 for f in findings)


def pick_top_sources(scored: dict[str, int], n: int = 2) -> list[str]:
    nonzero = [(k, v) for k, v in scored.items() if v > 0]
    nonzero.sort(key=lambda kv: kv[1], reverse=True)
    return [k for k, _ in nonzero[:n]]


if __name__ == "__main__":
    raw = sys.stdin.read()
    try:
        payload = json.loads(raw)
    except (json.JSONDecodeError, ValueError) as e:
        print(f"trend-scan: invalid JSON on stdin: {e}", file=sys.stderr)
        print("usage: echo '{\"reddit\": [...], \"hn\": [...]}' | python trend_scan.py", file=sys.stderr)
        sys.exit(2)
    scored = {src: score_source(findings) for src, findings in payload.items()}
    print(json.dumps({"scored": scored, "top": pick_top_sources(scored, n=2)}))
