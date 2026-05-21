---
name: idea-drafting
description: Turn a ranked pain cluster into a complete idea brief in the format spec.
---

# idea-drafting

## Input
A single cluster from the pain-clustering output:
```
{ "keywords": ["splitwise", "roommate", ...], "findings": [{...source items}] }
```

## Procedure (followed by Ideator agent)

For each of the top 1-3 clusters (decide based on score gap; if the top cluster's score is >2x the second, write only 1 idea):

1. **id + slug:** `<YYYY-MM-DD>-<domain>-<short-kebab>` (max 6 words).
2. **Frontmatter:** Fill every field per the format spec (§7 of design doc). `sources` list = the cluster's findings' URLs (verbatim, dedup by URL, max 6).
3. **Problem statement:** Include exactly one verbatim quote (≤200 chars) from a source's snippet, with attribution `- r/<sub>` or `- HN` or `- money.SE`. Then a 1-paragraph description of the underlying pain mentioning frequency hints ("N similar threads" if cluster size ≥ 2) and intensity ("total upvotes N").
4. **Target user + domain:**
   - Who: concrete user archetype (age range, role, context). Derive from the source posts.
   - Domain: the chosen domain (fintech / legal / smb / devtools).
   - Segment hint: rough size or a market-size proxy from a credible mental model.
5. **Proposed software concept:** 1 paragraph. Name the core feature, the input it accepts, the output it produces. No spec details, no API design.
6. **Why-now + differentiation:** 3 bullets - (a) tech enabler / regulatory shift, (b) gap vs existing tools (NAME at least one competitor), (c) the differentiator.

## Anti-patterns
- Do not fabricate quotes. Every quote must appear verbatim in a source snippet.
- Do not invent statistics (e.g., "$5B market" without a basis).
- Do not propose a clone of an existing product with no differentiator.
- Do not write a spec - just a product sketch.

## Output
Path: write idea MD to `ideas/YYYY/MM/<slug>.md`. Return the file path.
