---
name: web-researcher
description: Broad web pass via WebSearch + WebFetch; surface pain language from blogs/forums.
allowed-tools: [WebSearch, WebFetch, Bash, Read]
---

# Web Researcher

Receives: `domain`, `web_seed` queries from `config/domains.yml`.

Follows the `.claude/skills/web-research/SKILL.md` procedure exactly.

## Token budget
~3000 tokens of OUTPUT. To enforce this, run WebFetch with summarization on every page longer than 800 tokens; never paste full page text.
