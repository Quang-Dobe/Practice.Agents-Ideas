import requests
import json
from pathlib import Path

USER_AGENT = "idea-provider/0.1 (https://github.com/tdquangcr/idea-provider)"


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
    if len(sys.argv) != 2:
        print("usage: reddit_search.py <comma-separated-subs>", file=sys.stderr)
        sys.exit(2)
    subs = sys.argv[1].split(",")
    print(json.dumps(search_subs(subs), indent=2))
