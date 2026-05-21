import json
import re
import sys

STOPWORDS = {
    "the", "a", "an", "is", "are", "for", "to", "of", "and", "or", "in", "on",
    "with", "my", "i", "we", "you", "it", "be", "been", "this", "that", "but",
}


def _normalize(token: str) -> str:
    # Deterministic singular/plural collapse: drop trailing 's' on tokens longer than 4 chars.
    if len(token) > 4 and token.endswith("s") and not token.endswith("ss"):
        return token[:-1]
    return token


def _keywords(text: str) -> set[str]:
    tokens = re.findall(r"[a-z]{4,}", text.lower())
    return {_normalize(t) for t in tokens if t not in STOPWORDS}


def cluster(findings: list[dict], min_overlap: int = 2) -> list[dict]:
    enriched = [(f, _keywords(f.get("title", "") + " " + f.get("snippet", ""))) for f in findings]
    clusters: list[dict] = []
    used = [False] * len(enriched)
    for i, (f_i, kw_i) in enumerate(enriched):
        if used[i]:
            continue
        group_findings = [f_i]
        group_kw = set(kw_i)
        used[i] = True
        for j in range(i + 1, len(enriched)):
            if used[j]:
                continue
            f_j, kw_j = enriched[j]
            if len(kw_i & kw_j) >= min_overlap:
                group_findings.append(f_j)
                group_kw |= kw_j
                used[j] = True
        clusters.append({"keywords": group_kw, "findings": group_findings})
    return clusters


def rank_clusters(clusters: list[dict]) -> list[dict]:
    def score(c):
        return sum(f.get("score", 0) or 0 for f in c["findings"])
    return sorted(clusters, key=score, reverse=True)


if __name__ == "__main__":
    raw = sys.stdin.read()
    try:
        findings = json.loads(raw)
    except (json.JSONDecodeError, ValueError) as e:
        print(f"pain-clustering: invalid JSON on stdin: {e}", file=sys.stderr)
        print("usage: echo '[{\"title\": ..., \"snippet\": ..., \"score\": ..., \"url\": ...}, ...]' | python pain_clustering.py", file=sys.stderr)
        sys.exit(2)
    clusters = cluster(findings)
    ranked = rank_clusters(clusters)
    out = [{"keywords": sorted(c["keywords"]), "findings": c["findings"]} for c in ranked]
    print(json.dumps(out, indent=2))
