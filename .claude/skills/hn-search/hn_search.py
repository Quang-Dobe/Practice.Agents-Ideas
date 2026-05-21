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
    if len(sys.argv) != 2:
        print("usage: hn_search.py <query>", file=sys.stderr)
        sys.exit(2)
    print(json.dumps(search_extract(sys.argv[1]), indent=2))
