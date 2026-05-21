import pytest
from trend_scan import score_source, pick_top_sources


def test_score_source_sums_scores():
    findings = [
        {"score": 400}, {"score": 200}, {"score": 100},
    ]
    assert score_source(findings) == 700


def test_score_source_zero_for_empty():
    assert score_source([]) == 0


def test_pick_top_sources_returns_top_two():
    scored = {"reddit": 1000, "hn": 800, "stackexchange": 50, "web": 10}
    assert pick_top_sources(scored, n=2) == ["reddit", "hn"]


def test_pick_top_sources_drops_zero():
    scored = {"reddit": 100, "hn": 0, "stackexchange": 0}
    assert pick_top_sources(scored, n=2) == ["reddit"]
