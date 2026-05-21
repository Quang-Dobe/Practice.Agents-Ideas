import json
from pathlib import Path
import pytest

from hn_search import search, extract_pain_findings

FIXTURE = Path(__file__).parent.parent.parent.parent.parent / "tests/fixtures/hn-fintech.json"


def test_search_builds_algolia_url(monkeypatch):
    captured = {}
    class FakeResp:
        status_code = 200
        def json(self): return json.loads(FIXTURE.read_text(encoding="utf-8"))
        def raise_for_status(self): pass
    def fake_get(url, params=None, timeout=None):
        captured["url"] = url; captured["params"] = params
        return FakeResp()
    import requests
    monkeypatch.setattr(requests, "get", fake_get)

    search("fintech OR banking")

    assert "hn.algolia.com/api/v1/search" in captured["url"]
    assert captured["params"]["query"] == "fintech OR banking"
    assert captured["params"]["tags"] == "story"


def test_extract_filters_low_points():
    raw = json.loads(FIXTURE.read_text(encoding="utf-8"))
    findings = extract_pain_findings(raw, min_points=50)
    assert len(findings) == 1
    assert findings[0]["title"].startswith("Ask HN")
    assert findings[0]["url"] == "https://news.ycombinator.com/item?id=12345"
