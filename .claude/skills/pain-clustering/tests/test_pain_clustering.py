from pain_clustering import cluster, rank_clusters


def test_cluster_groups_by_overlapping_keywords():
    findings = [
        {"title": "Splitwise is a nightmare for roommates", "snippet": "reconciling Venmo monthly", "score": 400, "url": "u1"},
        {"title": "Roommate bills tracking", "snippet": "Splitwise doesn't auto-settle", "score": 250, "url": "u2"},
        {"title": "Tax filing automation gap", "snippet": "1099 filings are tedious", "score": 600, "url": "u3"},
    ]
    clusters = cluster(findings, min_overlap=2)
    titles = [{f["title"] for f in c["findings"]} for c in clusters]
    assert {"Splitwise is a nightmare for roommates", "Roommate bills tracking"} in titles
    assert {"Tax filing automation gap"} in titles


def test_rank_clusters_by_aggregate_score():
    clusters = [
        {"keywords": {"tax"}, "findings": [{"score": 600}]},
        {"keywords": {"splitwise"}, "findings": [{"score": 400}, {"score": 250}]},
    ]
    ranked = rank_clusters(clusters)
    assert ranked[0]["keywords"] == {"splitwise"}  # 650 > 600
