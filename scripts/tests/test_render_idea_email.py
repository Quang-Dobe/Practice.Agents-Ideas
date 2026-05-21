from pathlib import Path
from render_idea_email import render_email

SAMPLE = """---
id: 2026-05-21-fintech-foo
title: Test idea
domain: fintech
date: 2026-05-21
sources:
  - reddit: https://r/1
status: proposed
tags: []
embedding_id: 2026-05-21-fintech-foo
---

## Problem statement
Pain text.

## Target user + domain
- **Who:** roommates

## Proposed software concept
Sketch.

## Why-now + differentiation
- enabler
"""


def test_render_email_subject_and_body(tmp_path):
    p = tmp_path / "foo.md"
    p.write_text(SAMPLE, encoding="utf-8")
    result = render_email(p)
    assert result["subject"] == "[ideas] 2026-05-21 - fintech - Test idea"
    assert "## Problem statement" in result["body"]
    assert "---" not in result["body"]  # frontmatter stripped
    assert "Test idea" in result["body"]
