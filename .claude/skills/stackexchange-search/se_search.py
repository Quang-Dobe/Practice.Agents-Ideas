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
            "filter": "withbody",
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
    if len(sys.argv) != 2:
        print("usage: se_search.py <comma-separated-sites>", file=sys.stderr)
        sys.exit(2)
    sites = sys.argv[1].split(",")
    print(json.dumps(search_sites(sites), indent=2))
