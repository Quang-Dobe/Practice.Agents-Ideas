import json
from pathlib import Path
from unittest.mock import patch
import pytest

from reddit_search import fetch_top, extract_pain_findings


FIXTURE = Path(__file__).parent.parent.parent.parent.parent / "tests/fixtures/reddit-personalfinance.json"


def test_fetch_top_calls_correct_url(monkeypatch):
    captured = {}
    class FakeResp:
        status_code = 200
        def json(self): return json.loads(FIXTURE.read_text(encoding="utf-8"))
        def raise_for_status(self): pass
    def fake_get(url, headers=None, timeout=None):
        captured["url"] = url
        captured["headers"] = headers
        return FakeResp()
    import requests
    monkeypatch.setattr(requests, "get", fake_get)

    fetch_top("personalfinance", window="week", limit=25)

    assert "reddit.com/r/personalfinance/top.json" in captured["url"]
    assert "t=week" in captured["url"]
    assert "limit=25" in captured["url"]
    assert captured["headers"]["User-Agent"].startswith("idea-provider/")


def test_extract_pain_findings_filters_low_signal():
    raw = json.loads(FIXTURE.read_text(encoding="utf-8"))
    findings = extract_pain_findings(raw, min_ups=50)
    assert len(findings) == 1
    assert findings[0]["title"] == "Splitwise is a nightmare for roommates"
    assert findings[0]["url"].endswith("/r/personalfinance/comments/abc123/splitwise/")
    assert findings[0]["score"] == 412
    assert "Splitwise" in findings[0]["snippet"]
