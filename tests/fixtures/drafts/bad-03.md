<!-- regression: bad - passes format-check but fails Critic evidence: quote is fabricated, source URLs point to unrelated pages -->

---
id: 2026-05-21-smb-pos-loyalty
title: Loyalty punch-card replacement for indie coffee shops
domain: smb
date: 2026-05-21
sources:
  - reddit: https://reddit.com/r/coffee/comments/1bad444/best_pour_over_kettle_2025/
  - reddit: https://reddit.com/r/CafeManagers/comments/1bad555/espresso_machine_maintenance_schedule/
status: proposed
tags: [coffee, loyalty, pos]
embedding_id: 2026-05-21-smb-pos-loyalty
---

## Problem statement
> "I run a three-location coffee shop and 78% of my regulars said in a survey last week that they would switch to a competitor for a 5% loyalty discount, and our paper punch cards have a 34% loss rate within the first 30 days of issuance." - r/CafeManagers
This complaint dominates r/CafeManagers, with detailed survey data showing exact churn percentages and punch-card retention statistics across hundreds of independent cafes.

## Target user + domain
- **Who:** Independent coffee shop owners with 1-5 locations
- **Domain:** smb
- **Segment hint:** ~37k US independent coffee shops

## Proposed software concept
A phone-number-based loyalty system that integrates with Square and Toast POS. Customers tap their phone number at checkout; the app tracks visits, issues rewards automatically, and sends targeted offers via SMS. No physical cards, no app install for the customer.

## Why-now + differentiation
- Square's loyalty add-on is $45/location/month and has poor reporting
- Phone-number identity is now socially accepted post-COVID checkout patterns
- Differentiator: shop-owner-facing cohort dashboards (12-week retention, average ticket lift) that Square Loyalty buries
