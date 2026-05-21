<!-- regression: bad - fails format-check: only 1 source URL in frontmatter (need >=2) -->

---
id: 2026-05-21-legal-nda-redline
title: NDA auto-redline for solo founders
domain: legal
date: 2026-05-21
sources:
  - reddit: https://reddit.com/r/startups/comments/1bad333/every_nda_is_different_and_i_have_no_lawyer/
status: proposed
tags: [legal, ndas, startups]
embedding_id: 2026-05-21-legal-nda-redline
---

## Problem statement
> "Every potential customer sends me a different NDA and I have no idea which clauses to push back on. Paying a lawyer $400 per NDA isn't viable at pre-revenue." - r/startups
Pre-revenue founders sign 5-15 NDAs in a typical sales cycle. Intensity is moderate — most NDAs are harmless, but the occasional non-compete or IP-assignment clause buried inside can be company-ending.

## Target user + domain
- **Who:** Pre-seed and seed-stage solo founders without in-house counsel
- **Domain:** legal
- **Segment hint:** ~50k active US founders at pre-seed/seed

## Proposed software concept
Upload an inbound NDA; the tool flags clauses that deviate from a community-curated "standard mutual NDA" baseline and proposes specific redlines with explanations the founder can paste into the negotiation reply. Risk tiers (red/yellow/green) are tuned to the founder's stage and counterparty size.

## Why-now + differentiation
- Clause-level LLM classification on legal text crossed the usability threshold with longer-context models in 2025
- Ironclad and LinkSquares target enterprise legal teams; nothing reasonable exists at the solo-founder price point
- Differentiator: opinionated baseline + paste-ready redline language, not just "this clause is unusual"
