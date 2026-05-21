<!-- regression: good - legal idea with concrete cross-jurisdiction date-math differentiator vs Clio, quoted r/LawFirm evidence -->

---
id: 2026-05-21-legal-deadline-jurisdiction-math
title: Solo-lawyer deadline tracker with cross-jurisdiction date math
domain: legal
date: 2026-05-21
sources:
  - reddit: https://reddit.com/r/LawFirm/comments/1leg456/missed_a_filing_because_holiday_in_one_state/
  - reddit: https://reddit.com/r/Lawyertalk/comments/1leg789/clio_calendar_doesnt_know_about_court_closures/
status: proposed
tags: [legal-ops, deadlines, solo-practice]
embedding_id: 2026-05-21-legal-deadline-jurisdiction-math
---

## Problem statement
> "I almost missed a federal response deadline because the 30-day count landed on a state holiday in NJ but not in NY, and Clio just gave me one date." - r/LawFirm
Solo and small-firm lawyers handling matters across state lines hit this monthly. Intensity is severe — a missed deadline is malpractice exposure, and existing tools force manual cross-checking of each jurisdiction's court calendar.

## Target user + domain
- **Who:** Solo and 2-5 attorney firms with multi-state practices (immigration, federal litigation, IP)
- **Domain:** legal
- **Segment hint:** ~45k US solo attorneys with cross-jurisdiction caseloads

## Proposed software concept
A deadline engine that takes a trigger event (service date, order date, filing date) plus a rule citation (e.g., FRCP 12(a), CPLR 3211) and outputs every downstream deadline with the correct jurisdiction's court-holiday calendar and weekend-rollover rules applied. Each deadline carries the rule source and the date-math trace so the lawyer can defend the calculation. Updates push when a court announces an emergency closure.

## Why-now + differentiation
- Court-closure data from PACER and most state AOCs is now available via scraped feeds and the LIT (Legal Innovation & Technology) public dataset, making automated multi-jurisdiction calendars feasible
- Clio and PracticePanther treat deadlines as single dates with manual offsets — neither encodes the procedural rule or the jurisdiction holiday calendar, so the user is the date-math engine
- Differentiator: every deadline ships with a citable trace ("FRCP 6(a)(1)(C) extends because 2026-07-04 falls on Saturday in federal calendar"), so audit and malpractice defense are built in
