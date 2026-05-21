from format_check import check_idea_md


GOOD_MD = """---
id: 2026-05-21-fintech-foo
title: Test idea
domain: fintech
date: 2026-05-21
sources:
  - reddit: https://reddit.com/r/personalfinance/comments/abc/foo
  - hn: https://news.ycombinator.com/item?id=42
status: proposed
tags: [test]
embedding_id: 2026-05-21-fintech-foo
---

## Problem statement
> "verbatim quote" - r/personalfinance
description.

## Target user + domain
- **Who:** roommates
- **Domain:** fintech
- **Segment hint:** small

## Proposed software concept
Sketch.

## Why-now + differentiation
- enabler
- gap
- differentiator
"""


def test_good_md_passes():
    result = check_idea_md(GOOD_MD)
    assert result["ok"] is True
    assert result["errors"] == []


def test_missing_section_fails():
    bad = GOOD_MD.replace("## Why-now + differentiation", "## Random")
    result = check_idea_md(bad)
    assert result["ok"] is False
    assert any("Why-now" in e for e in result["errors"])


def test_too_few_sources_fails():
    bad = GOOD_MD.replace(
        "  - reddit: https://reddit.com/r/personalfinance/comments/abc/foo\n  - hn: https://news.ycombinator.com/item?id=42\n",
        "  - reddit: https://reddit.com/r/personalfinance/comments/abc/foo\n",
    )
    result = check_idea_md(bad)
    assert result["ok"] is False
    assert any("source" in e.lower() for e in result["errors"])


def test_missing_frontmatter_field_fails():
    bad = GOOD_MD.replace("title: Test idea\n", "")
    result = check_idea_md(bad)
    assert result["ok"] is False
    assert any("title" in e for e in result["errors"])
