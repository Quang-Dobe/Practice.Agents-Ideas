---
name: quality-gate
description: Format and structure checks for an idea MD; rule-based pass/fail.
---

# quality-gate

## Inputs
- `text` (string) OR `path` (Path) of an idea MD.

## Rules
- Frontmatter present, parses as YAML.
- Required fields: id, title, domain, date, sources, status, tags, embedding_id.
- >=2 source URLs in `sources`.
- Required sections present (Problem statement, Target user + domain, Proposed software concept, Why-now + differentiation).

## Behavior
Returns `{ "ok": bool, "errors": [str] }`.

CLI usage (exit 1 on failure):
```bash
python .claude/skills/quality-gate/format_check.py ideas/2026/05/some-idea.md
```

This CLI form is what `format-check.yml` (M3) invokes.

## Notes on LLM-judge
The LLM-based judge (novelty, coherence) lives in the Critic agent prompt, not this skill. Critic uses this skill for the rule layer, then applies its own LLM check.

## Tests
`pytest .claude/skills/quality-gate/tests/`
