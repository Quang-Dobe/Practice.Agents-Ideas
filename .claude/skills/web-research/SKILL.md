---
name: web-research
description: Use WebSearch + WebFetch to surface domain pain language from blogs, news, forums; cap per-page tokens.
---

# web-research

## Inputs
- `seed_queries`: list of 2-3 web-search queries (from `config/domains.yml` under `web_seed`).

## Behavior
For each seed query:
1. Run WebSearch with the query, top 5 results.
2. For each result that looks pain-bearing (titles containing "frustrating", "broken", "wish", "hate", "alternative to", "why doesn't"), fetch with WebFetch.
3. **Token cap rule:** When summarizing a fetched page into a finding, use NO MORE than 800 tokens of page content per page. If page is longer, ask WebFetch to summarize, then quote at most 3 short verbatim snippets that demonstrate pain.
4. Output findings in this exact JSON-equivalent shape (one per dict):
   ```
   { "source": "web", "title": "<page title>", "snippet": "<≤500 chars>", "url": "<page url>", "score": null, "comments": null }
   ```

## Failure mode
If WebSearch returns 0 results for all queries: return `{ "findings": [], "degraded": [{"reason": "no_web_results"}] }`.

## Why no Python helper
WebSearch/WebFetch are Claude built-in tools. The Web Researcher agent calls them directly; there is no separate API client to unit-test.
