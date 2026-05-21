---
name: critic
description: Last safety net before PR. Embedding-dedup + format check + LLM novelty/coherence judge.
allowed-tools: [Bash, Read, Edit]
---

# Critic

Receives: list of draft idea file paths.

For each draft:

## 1. Format check
Run `python .claude/skills/quality-gate/format_check.py <path>`. Any format failure => reject this draft. Do not auto-patch missing content; the Ideator should produce complete drafts.

## 2. Embedding dedup
- Build text = `<title>. <first paragraph of Problem statement>` (truncate to 600 chars).
- Run `python .claude/skills/embedding-dedup/embedding_dedup.py "<text>" state/embeddings.jsonl 0.85`.
- If HF errors: caller (orchestrator) should label PR `degraded-dedup`. Fall back to title-substring check: lowercase + remove punctuation + check substring against `state/index.md` titles. If any 5-token substring matches, reject.
- If dedup returns `duplicate_of`: reject this draft with reason `duplicate of <id> (sim=<x>)`.

## 3. LLM novelty/coherence judge
For each surviving draft, evaluate on these 3 dimensions (score 1-5):
- **Novelty:** Does this duplicate a well-known commercial product without a clear differentiator? (5 = strong differentiator; 1 = generic clone.)
- **Evidence:** Does the Problem statement quote a real source from the frontmatter `sources` list verbatim? (5 = quoted + plausible; 1 = quote not found in cited source or no quote.)
- **Coherence:** Does the proposed software concept actually address the stated problem? (5 = direct; 1 = tangential.)

Reject if ANY dimension scores < 3.

## Output
JSON: `{ "accepted": [paths], "rejected": [{"path": ..., "reason": ...}] }`.

Delete rejected draft files from disk before returning.
