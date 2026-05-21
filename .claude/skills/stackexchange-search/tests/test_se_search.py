import json
from pathlib import Path
from se_search import search_site, extract_pain_findings

FIXTURE = Path(__file__).parent.parent.parent.parent.parent / "tests/fixtures/stackexchange-money.json"


def test_search_site_builds_url(monkeypatch):
    captured = {}
    class FakeResp:
        def json(self): return json.loads(FIXTURE.read_text(encoding="utf-8"))
        def raise_for_status(self): pass
    def fake_get(url, params=None, timeout=None):
        captured["url"] = url; captured["params"] = params
        return FakeResp()
    import requests
    monkeypatch.setattr(requests, "get", fake_get)

    search_site("money.stackexchange.com")

    assert "api.stackexchange.com/2.3/questions" in captured["url"]
    assert captured["params"]["site"] == "money.stackexchange.com"
    assert captured["params"]["sort"] == "votes"


def test_extract_filters_low_score():
    raw = json.loads(FIXTURE.read_text(encoding="utf-8"))
    findings = extract_pain_findings(raw, min_score=20)
    assert len(findings) == 1
    assert findings[0]["title"].startswith("How to track")
