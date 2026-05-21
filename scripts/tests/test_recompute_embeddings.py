import json
from pathlib import Path
import pytest

from recompute_embeddings import extract_idea_text, append_vectors


GOOD_MD = """---
id: 2026-05-21-fintech-foo
title: Test idea
domain: fintech
date: 2026-05-21
sources:
  - reddit: https://r.example/1
  - hn: https://hn.example/2
status: proposed
tags: []
embedding_id: 2026-05-21-fintech-foo
---

## Problem statement
This is the pain.

## Target user + domain
- **Who:** ...

## Proposed software concept
A sketch.

## Why-now + differentiation
- ...
"""


def test_extract_text_concats_title_and_problem(tmp_path):
    p = tmp_path / "foo.md"
    p.write_text(GOOD_MD)
    text = extract_idea_text(p)
    assert "Test idea" in text
    assert "This is the pain" in text
    assert len(text) <= 600


def test_append_vectors_writes_jsonl(tmp_path, monkeypatch):
    store = tmp_path / "embeddings.jsonl"
    store.write_text(json.dumps({"id": "old", "title": "old", "vector": [0.1]}) + "\n")
    p = tmp_path / "foo.md"
    p.write_text(GOOD_MD)

    def fake_embed(text):
        return [0.5, 0.6, 0.7]
    monkeypatch.setattr("recompute_embeddings.embed_text", fake_embed)

    append_vectors([p], store)

    lines = store.read_text().splitlines()
    assert len(lines) == 2
    new = json.loads(lines[-1])
    assert new["id"] == "2026-05-21-fintech-foo"
    assert new["title"] == "Test idea"
    assert new["vector"] == [0.5, 0.6, 0.7]
